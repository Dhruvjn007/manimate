"""Text-to-speech with key rotation and an on-disk cache.

Usage (generate all narration for a video, then fill in durations):
    python -m common.tts videos/<topic_slug>

Three providers, picked per video with "tts_provider" in script.json
(default: DEFAULT_PROVIDER). Use one provider for a whole video so the voice
stays consistent.

    local       Kokoro-82M on this machine's CPU. No keys, no quota.
    gemini      .env: gemini_api_key1, gemini_api_key2, ...
    cloudflare  .env: cloudflare_account_id1 + cloudflare_api_token1, ... (pairs)

Keys are never printed or logged.
"""
import base64
import hashlib
import json
import logging
import re
import sys
import time
import wave
from pathlib import Path

import httpx
from dotenv import dotenv_values

# httpx logs request URLs at INFO (Manim turns that on). Cloudflare URLs contain
# the account id, so keep these quiet.
for _name in ("httpx", "httpcore"):
    logging.getLogger(_name).setLevel(logging.WARNING)

ROOT = Path(__file__).resolve().parent.parent

DEFAULT_PROVIDER = "local"  # Kokoro on CPU: fastest overall, no keys/quota/network; voice: Local.voice

SAMPLE_RATE = 24000  # all providers return 24 kHz mono 16-bit
MAX_ROUNDS = 6       # full passes over all keys before giving up
TIMEOUT_S = 120      # per request


def numbered(env, prefix):
    """{N: value} for .env entries named <prefix>N (case-insensitive)."""
    pattern = re.compile(rf"^{prefix}(\d+)$", re.IGNORECASE)
    out = {}
    for name, value in env.items():
        m = pattern.match(name.strip())
        if m and value and value.strip():
            out[int(m.group(1))] = value.strip()
    return out


class QuotaExhausted(Exception):
    """This key can't be used again in this run (daily quota used up, or rejected)."""

    def __init__(self, resets):
        super().__init__(resets)
        self.resets = resets  # human-readable reason


class RateLimited(Exception):
    """Temporary: try the next key."""


# ---------- providers ----------

class Gemini:
    name = "gemini"
    model = "gemini-3.8-flash-tts"
    voice = "Charon"  # "Informative"
    style = "calm, warm and conversational, like explaining something to a smart friend"

    def __init__(self, env):
        from google import genai
        keys = [k for _, k in sorted(numbered(env, "gemini_api_key").items())]
        if not keys:
            raise RuntimeError("No gemini_api_key<N> entries found in .env")
        self.secrets = keys
        self.clients = [genai.Client(api_key=k, http_options={
            "timeout": TIMEOUT_S * 1000,
            # Stop the SDK from silently retrying 429s (it sleeps for the server's
            # Retry-After, which can be hours). We want the error right away so
            # we can switch keys. 599 never happens, so nothing is retried.
            "retry_options": {"attempts": 1, "http_status_codes": [599]},
        }) for k in keys]

    def cache_key(self, text):
        return f"{self.voice}\n{self.style}\n{text}"

    def request(self, i, text):
        try:
            interaction = self.clients[i].interactions.create(
                model=self.model,
                input=[{
                    "type": "user_input",
                    "content": [{
                        "type": "text",
                        "text": text,
                        "annotations": [{"type": "speech_metadata", "style": self.style}],
                    }],
                }],
                response_format={"type": "audio"},
                generation_config={"speech_config": [{"voice": self.voice}]},
            )
        except Exception as err:
            msg = str(err)
            if "per day" in msg:
                m = re.search(r"retry in ([0-9hms]+)", msg)
                raise QuotaExhausted(f"daily quota used up, resets in {m.group(1)}" if m else "daily quota used up") from None
            code = getattr(err, "code", None) or getattr(err, "status_code", None)
            if code == 429 or "429" in msg or "RESOURCE_EXHAUSTED" in msg \
                    or (isinstance(code, int) and code >= 500) or "timeout" in type(err).__name__.lower():
                raise RateLimited(type(err).__name__) from None
            raise
        return base64.b64decode(interaction.output_audio.data)


class Cloudflare:
    name = "cloudflare"
    model = "@cf/deepgram/aura-2-en"
    voice = "orion"  # calm, approachable male voice

    def __init__(self, env):
        ids, tokens = numbered(env, "cloudflare_account_id"), numbered(env, "cloudflare_api_token")
        pairs = [(ids[n], tokens[n]) for n in sorted(ids) if n in tokens]
        if not pairs:
            raise RuntimeError("No cloudflare_account_id<N> / cloudflare_api_token<N> pairs in .env")
        self.secrets = [s for pair in pairs for s in pair]
        self.pairs = pairs
        self.clients = pairs  # one "client" per account
        self.http = httpx.Client(timeout=TIMEOUT_S)

    def cache_key(self, text):
        return f"cloudflare:{self.model}:{self.voice}\n{text}"

    def request(self, i, text):
        account, token = self.pairs[i]
        url = f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{self.model}"
        body = {"text": text, "speaker": self.voice, "encoding": "linear16",
                "container": "wav", "sample_rate": SAMPLE_RATE}
        try:
            r = self.http.post(url, headers={"Authorization": f"Bearer {token}"}, json=body)
        except httpx.TimeoutException:
            raise RateLimited("timeout") from None
        if r.status_code == 200 and r.content[:4] == b"RIFF":
            return r.content
        msg = r.text[:500]
        if r.status_code in (401, 403):
            raise QuotaExhausted("account id / token rejected (check it has Workers AI permission)")
        if "daily free allocation" in msg or "4006" in msg:
            raise QuotaExhausted("daily free allocation used up, resets at 00:00 UTC")
        if r.status_code == 429 or r.status_code >= 500:
            raise RateLimited(f"HTTP {r.status_code}")
        raise RuntimeError(f"HTTP {r.status_code}: {msg}")


class Local:
    """Kokoro-82M (Apache 2.0) running on CPU. Voices: am_michael, am_fenrir,
    am_puck, bm_george, af_heart, ... (prefix a = American, b = British)."""
    name = "local"
    model = "kokoro-82M"
    voice = "am_michael"
    speed = 1.0
    threads = 16  # shared machine: don't grab all 80 cores

    def __init__(self, env):
        self.secrets = []
        self.clients = [None]  # one "key": this machine
        self.pipeline = None

    def cache_key(self, text):
        return f"local:{self.model}:{self.voice}:{self.speed}\n{text}"

    def _load(self):
        import os
        os.environ.setdefault("HF_HOME", str(ROOT / ".cache" / "huggingface"))
        import numpy  # noqa: F401 -- must load before torch, or torch pulls in the
        import torch  # system's old libstdc++ and numpy's C extension fails to import
        torch.set_num_threads(self.threads)
        from kokoro import KPipeline
        self.pipeline = KPipeline(lang_code=self.voice[0], repo_id="hexgrad/Kokoro-82M", device="cpu")

    def request(self, i, text):
        import numpy as np
        if self.pipeline is None:
            self._load()
        chunks = [audio.numpy() if hasattr(audio, "numpy") else np.asarray(audio)
                  for _, _, audio in self.pipeline(text, voice=self.voice, speed=self.speed)]
        if not chunks:
            raise RuntimeError("Kokoro returned no audio")
        pcm = np.concatenate(chunks)
        pcm = pcm * (0.7 / max(np.abs(pcm).max(), 1e-6))  # peak at -3 dB: voices differ by ~5 dB
        return (pcm * 32767).astype("<i2").tobytes()  # headerless 16-bit PCM


PROVIDERS = {"local": Local, "gemini": Gemini, "cloudflare": Cloudflare}


# ---------- rotation ----------

class KeyRing:
    """Round-robin over a provider's keys: every call uses the next key."""

    def __init__(self, provider):
        self.p = provider
        self.i = 0
        self.exhausted = {}  # key index -> when its daily quota resets

    def __len__(self):
        return len(self.p.clients)

    def next(self):
        """Next key that hasn't hit its daily quota (None if all have)."""
        for _ in range(len(self)):
            idx = self.i
            self.i = (self.i + 1) % len(self)
            if idx not in self.exhausted:
                return idx
        return None

    def scrub(self, message):
        """Remove any key text from a message before showing it."""
        for s in self.p.secrets:
            message = message.replace(s, "***")
        return message


_rings = {}


def ring(provider_name):
    if provider_name not in _rings:
        if provider_name not in PROVIDERS:
            raise RuntimeError(f"Unknown tts_provider '{provider_name}'. Use one of: {', '.join(PROVIDERS)}")
        _rings[provider_name] = KeyRing(PROVIDERS[provider_name](dotenv_values(ROOT / ".env")))
    return _rings[provider_name]


# ---------- synthesis ----------

def _write_audio(data, path):
    """Save as a clean 16-bit mono WAV. Streamed WAVs (Cloudflare) carry a bogus
    length in their header, so we always keep just the samples and rewrite it."""
    rate = SAMPLE_RATE
    if data[:4] == b"RIFF":
        rate = int.from_bytes(data[24:28], "little")
        start = data.index(b"data") + 8
        data = data[start:]
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(data[: len(data) // 2 * 2])


def synthesize(text, out_dir, provider=DEFAULT_PROVIDER):
    """Return path to a WAV of `text`. Reuses the cached file if it exists."""
    keys = ring(provider)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(keys.p.cache_key(text).encode()).hexdigest()[:16]
    path = out_dir / f"{digest}.wav"
    if path.exists():
        return path

    label = keys.p.name
    for round_ in range(MAX_ROUNDS):
        for _ in range(len(keys)):
            idx = keys.next()
            if idx is None:
                why = "; ".join(f"#{i + 1}: {t}" for i, t in sorted(keys.exhausted.items()))
                raise RuntimeError(
                    f"No usable {label} keys left ({why}). Re-run later (finished "
                    f"segments are cached), or add more keys to .env."
                )
            try:
                _write_audio(keys.p.request(idx, text), path)
                return path
            except QuotaExhausted as q:
                keys.exhausted[idx] = q.resets
                print(f"  {label} key #{idx + 1}: {q.resets}; skipping it")
            except RateLimited as r:
                print(f"  {label} key #{idx + 1}: {r}, trying next key")
            except Exception as err:
                raise RuntimeError(f"{label} TTS failed: {keys.scrub(str(err))}") from None
        wait = min(2 ** (round_ + 2), 90)
        print(f"  all {len(keys)} {label} keys busy; waiting {wait}s (round {round_ + 1}/{MAX_ROUNDS})")
        time.sleep(wait)
    raise RuntimeError(
        f"All {len(keys)} {label} keys stayed rate-limited after {MAX_ROUNDS} rounds. "
        f"Try again later or add more keys to .env."
    )


def wav_duration(path):
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


# ---------- per-video driver ----------

def build_audio(video_dir):
    """Generate audio for every segment in script.json and record durations."""
    video_dir = Path(video_dir)
    script_path = video_dir / "script.json"
    script = json.loads(script_path.read_text())
    provider = script.get("tts_provider", DEFAULT_PROVIDER)
    print(f"Provider: {provider}")
    for seg in script["segments"]:
        # optional "speak": what the voice says (pronunciation fixes); subtitles use "text"
        path = synthesize(seg.get("speak", seg["text"]), video_dir / "audio", provider)
        seg["audio_path"] = str(path.relative_to(video_dir))
        seg["duration"] = round(wav_duration(path), 3)
        print(f"  {seg['id']:<14} {seg['duration']:6.2f}s  {seg['audio_path']}")
        script_path.write_text(json.dumps(script, indent=2) + "\n")  # save progress
    total = sum(s["duration"] for s in script["segments"])
    print(f"Narration total: {total:.1f}s")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python -m common.tts videos/<topic_slug>")
    build_audio(sys.argv[1])

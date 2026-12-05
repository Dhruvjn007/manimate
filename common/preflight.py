"""Check everything a video needs BEFORE doing any work.

    python -m common.preflight                    # tools + all providers' keys
    python -m common.preflight videos/<slug>      # also: that video's provider + quota estimate

Uses only free calls (no TTS quota is spent). Exit code 1 = stop, don't start the
video. Daily-quota exhaustion can't be checked for free; it shows up on the first
TTS call, which is why audio is always generated before any scene code is written.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import httpx
from dotenv import dotenv_values

from common import tts

ROOT = tts.ROOT
BIN = Path(sys.executable).parent
GEMINI_FREE_PER_KEY_PER_DAY = 10  # gemini-3.8-flash-tts free tier (seen 2026-10)

problems, warnings = [], []


def ok(msg):
    print(f"  OK    {msg}")


def bad(msg):
    print(f"  FAIL  {msg}")
    problems.append(msg)


def warn(msg):
    print(f"  WARN  {msg}")
    warnings.append(msg)


def check_tools():
    print("Tools")
    try:
        import manim
        ok(f"manim {manim.__version__}")
    except Exception as err:
        bad(f"manim import failed: {err}")
    for tool in ("ffmpeg", "ffprobe"):
        path = BIN / tool
        ok(tool) if path.exists() or shutil.which(tool) else bad(f"{tool} not found")
    fc = BIN / "fc-list"
    fonts = subprocess.run([str(fc) if fc.exists() else "fc-list", ":", "family"],
                           capture_output=True, text=True).stdout
    from common.theme import FONT
    ok(f"font '{FONT}'") if FONT in fonts else bad(f"font '{FONT}' not installed")


def check_gemini(env):
    keys = tts.numbered(env, "gemini_api_key")
    working = 0
    for n, key in sorted(keys.items()):
        try:
            r = httpx.get(f"https://generativelanguage.googleapis.com/v1beta/models/{tts.Gemini.model}",
                          headers={"x-goog-api-key": key}, timeout=20)
            status = r.status_code
        except httpx.HTTPError as err:
            status = type(err).__name__
        if status == 200:
            working += 1
            ok(f"gemini key #{n}")
        else:
            warn(f"gemini key #{n} rejected ({status})")
    return working, len(keys)


def check_cloudflare(env):
    ids, tokens = tts.numbered(env, "cloudflare_account_id"), tts.numbered(env, "cloudflare_api_token")
    working = 0
    for n in sorted(set(ids) | set(tokens)):
        if n not in ids or n not in tokens:
            warn(f"cloudflare pair #{n} incomplete (needs both account id and token)")
            continue
        try:
            r = httpx.get(f"https://api.cloudflare.com/client/v4/accounts/{ids[n]}/ai/models/search",
                          params={"search": tts.Cloudflare.model.split("/")[-1], "per_page": 1},
                          headers={"Authorization": f"Bearer {tokens[n]}"}, timeout=20)
            status = r.status_code
        except httpx.HTTPError as err:
            status = type(err).__name__
        if status == 200:
            working += 1
            ok(f"cloudflare pair #{n}")
        else:
            warn(f"cloudflare pair #{n} rejected ({status}): wrong account id, or token lacks Workers AI permission")
    return working, len(ids)


def check_local(env):
    try:
        import numpy  # noqa: F401 -- before torch (see tts.Local._load)
        import torch  # noqa: F401
        import kokoro  # noqa: F401
        import espeakng_loader  # noqa: F401
    except Exception as err:
        warn(f"local TTS (Kokoro) not importable: {err}")
        return 0, 1
    cached = any((ROOT / ".cache" / "huggingface").glob("hub/models--hexgrad--Kokoro-82M"))
    ok("local Kokoro" + ("" if cached else " (model downloads on first use, ~330 MB)"))
    return 1, 1


def main():
    video_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    check_tools()

    print("TTS providers")
    env_path = ROOT / ".env"
    if not env_path.exists():
        warn(".env missing: only the local provider can work (it needs no keys)")
    env = dotenv_values(env_path) if env_path.exists() else {}
    working = {}
    for name, check in (("local", check_local), ("gemini", check_gemini), ("cloudflare", check_cloudflare)):
        good, total = check(env)
        working[name] = good
        if total == 0:
            print(f"  --    no {name} keys configured")

    provider = tts.DEFAULT_PROVIDER
    if video_dir:
        script_path = video_dir / "script.json"
        if script_path.exists():
            script = json.loads(script_path.read_text())
            provider = script.get("tts_provider", tts.DEFAULT_PROVIDER)
            print(f"Video '{script.get('title', video_dir.name)}' -> provider: {provider}")
            missing = [s for s in script["segments"] if not s.get("duration")]
            if provider == "gemini" and missing:
                budget = working["gemini"] * GEMINI_FREE_PER_KEY_PER_DAY
                msg = (f"{len(missing)} segments need audio; gemini free tier allows at most "
                       f"~{budget}/day across working keys (less if already used today)")
                warn(msg) if len(missing) > budget else ok(msg)
            elif missing:
                ok(f"{len(missing)} segments need audio")

    if working.get(provider, 0) == 0:
        what = "Kokoro install" if provider == "local" else "keys"
        bad(f"no working {provider} {what} -- TTS is impossible, so the whole video is blocked")
    return finish()


def finish():
    print()
    if problems:
        print("STOP: fix these before starting:")
        for p in problems:
            print(f"  - {p}")
        sys.exit(1)
    print("Preflight passed" + (f" with {len(warnings)} warning(s) -- tell the user about them." if warnings else "."))


if __name__ == "__main__":
    main()

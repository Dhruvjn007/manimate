# One prompt in, narrated explainer video out

**Project write-up: how the one-prompt video pipeline was designed, built, broken and fixed.**

You type one line:

```
/system-design-video how a load balancer works
```

and you get back a narrated, animated 1080p60 explainer video with a matching
subtitle file. In between, an AI agent (Claude Code) writes an outline, writes
the narration, turns it into speech, writes Manim animation code that follows
the audio, renders it, checks its own frames, and joins everything. A human
approves at three points.

This document explains every part, the choices we made, **the other good
options for each part**, and the lessons that cost real time. It contains no
keys or account ids, and neither does anything else in the repository except
your own `.env`, which is git-ignored.

There is also a 6-minute video version of this document, made by the pipeline
itself: `videos/one_prompt_video_pipeline/output/final.mp4`.

---

## 1. The idea in one picture

```
  one prompt
      |
      v
+-----------+   +---------+   +--------+   +-------+   +---------+   +-------+
| Preflight |-->| Outline |-->| Script |-->| Voice |-->| Animate |-->| Build |--> final.mp4
+-----------+   +---------+   +--------+   +-------+   +---------+   +-------+    final.srt
   free           scenes       one line     WAV per     Manim code     render,
   checks         table        per beat     line,       timed by the   concat,
                                            cached      audio          subtitles
                    ^             ^                                        ^
                    |             |                                        |
               human approves  human approves                    human approves preview
```

Three design decisions carry the whole project:

1. **The audio is the clock.** Narration is generated first and measured.
   Animation code then waits on the audio, never the other way round.
2. **Every step is small, cached and checkable.** One narration line is one
   audio file is one animation block. Change a line and only that line is
   redone.
3. **Fail fast.** Anything that would make the final video impossible stops
   the run at once, before time is spent on work that cannot ship.

---

## 2. What is in the folder

```
manim_videos/
├── setup_env.sh              rebuilds the whole Python environment in ./.venv
├── .env                      YOUR keys (optional, git-ignored, never printed)
├── .env.example              the format, with placeholders only
├── common/                   shared engine, used by every video
│   ├── theme.py              colors, font, pause length
│   ├── components.py         visual kit: Client, Server, Database, Cache, Queue, ...
│   ├── narration.py          NarratedScene: voiceover() and until()
│   ├── tts.py                3 speech providers, key rotation, audio cache
│   ├── preflight.py          free checks of tools, font, model, keys
│   └── build.py              render scenes, concat, write .srt
├── videos/<slug>/            one folder per video
│   ├── outline.md            scene table (approved by a human)
│   ├── script.json           narration, one segment per animation beat
│   ├── scenes.py             one NarratedScene subclass per scene
│   ├── audio/<hash>.wav      cached speech
│   ├── media/                Manim's render output
│   └── output/               preview.mp4/.srt, final.mp4/.srt, timings/, logs/
├── .claude/skills/system-design-video/
│   ├── SKILL.md              the playbook the agent follows
│   └── LESSONS.md            every mistake that cost time, and its fix
└── docs/PROJECT.md           this file
```

Split of responsibilities: the **skill** is only instructions (safe to copy or
share, no secrets). The **project** holds code, environment, videos and keys.
A copy of the skill in `~/.claude/skills/` makes the command work from any
folder; it points back at this project by absolute path.

---

## 3. The stages, one by one

### 3.1 The playbook (a Claude Code skill)

The agent is not a custom program. It is Claude Code following `SKILL.md`,
which holds:

- **Hard rules:** stop on blockers; wait for approval after outline, script
  and preview; never touch anything outside the project without asking; never
  print secrets; never spend TTS quota on test calls.
- **The workflow** with the exact command for each step.
- **The channel style:** open with a real problem, one idea per scene, one
  everyday analogy early, build diagrams one element at a time, at most about
  five words of on-screen text, show the failure case, end with "when NOT to
  use this".
- **An API guide** to the shared code, so the agent reuses components instead
  of redrawing them.

`LESSONS.md` is read before every run. It is why the same mistake is not made
twice. This is the cheapest and most valuable file in the project.

**Other good options**

| Option | Good when | Cost |
|---|---|---|
| **Agent skill / playbook (ours)** | The steps need judgment (writing, layout, debugging renders) | Needs an agent harness; runs are not bit-for-bit repeatable |
| Plain script calling an LLM API per stage | You want a fixed, schedulable pipeline with no human in the loop | You must write the retry, repair and "look at the frame" logic yourself |
| Workflow engine (Airflow, Prefect, Temporal) around LLM calls | Many videos a day, queues, retries, monitoring | Heavy for a one-person channel |
| Agent SDK program (same model, your own loop and tools) | You want the skill's behaviour inside your own product | More code to own |

### 3.2 Preflight

`python -m common.preflight [videos/<slug>]` takes about five seconds and
checks manim, ffmpeg, ffprobe, the font, whether the local voice model is
importable, and every key in `.env`.

Key checks use **free endpoints only** (listing a model, searching a model
catalogue), so validating keys never burns speech quota. Exit code 1 means
stop. Bad *spare* keys are warnings, not blockers.

One thing cannot be checked for free: whether today's quota is already spent.
That only shows on the first real call, which is why audio is generated
**before** any animation code is written.

### 3.3 Outline, then script

`outline.md` is a table of scenes (problem, analogy, mechanism, failure case,
trade-offs, recap), each with one line about what is on screen and a rough
time. A human approves it. Fixing structure here costs seconds; fixing it
after rendering costs an hour.

`script.json` is the backbone of the video:

```json
{
  "title": "Design a rate limiter",
  "tts_provider": "local",
  "segments": [
    {"id": "p1", "scene": "Problem",
     "text": "Your API serves thousands of users...",
     "speak": "Your A P I serves thousands of users..."}
  ]
}
```

- One **segment** is one animation beat.
- `text` is what the subtitles show. Optional `speak` is what the voice reads,
  for pronunciation fixes (spelled-out acronyms, "Face" for FAISS).
- Scene order is the order scenes first appear.
- After TTS, each segment also carries `audio_path` and `duration`.

Because subtitles are generated from `text`, they cannot drift from the
narration.

### 3.4 Voice (text to speech)

`python -m common.tts videos/<slug>` walks the segments and produces one WAV
each. Three details matter:

- **Cache by content hash.** The file name is the first 16 hex digits of
  SHA-256 over provider, model, voice, speed and the spoken text. Re-running
  only requests segments whose text changed. Switching voice changes the hash,
  so stale audio is never reused.
- **Durations are measured and written back** into `script.json` after every
  segment, so progress survives a crash.
- **All providers are normalized** to 24 kHz mono 16-bit WAV. Headers are
  always rewritten, because streamed WAVs can carry a wrong length.

**What we run:** Kokoro-82M on CPU (`"tts_provider": "local"`), voice
`am_michael`, 16 threads, peak-normalized to -3 dB. The model loads once
(about 13 s), then generates faster than real time. A whole 6-minute video is
voiced in about a minute, with no keys, no quota and no network.

**Measured on our machine (18-line video, October 2026)**

| Provider | Whole video | What can stop it |
|---|---|---|
| Local Kokoro (default) | about 51 s, including the 13 s load | nothing outside the machine |
| Cloudflare Workers AI (Deepgram Aura-2) | about 55 s | outages, token problems, daily free allocation |
| Gemini TTS (free tier) | about 2 min | about 10 requests per day per project |

**Other good options for the voice**

| Option | Runs | Strengths | Watch out for |
|---|---|---|---|
| **Kokoro-82M (ours)** | CPU or GPU | Tiny, fast, Apache-2.0, clean calm narration | Less expressive; fixed set of voices; English is its best language |
| Piper | CPU, even a Raspberry Pi | Extremely fast, many languages | More robotic; check the license of the build and voice you use |
| Chatterbox | GPU | Expressive; clones a voice from a few seconds of audio | Heavier; needs a GPU to be pleasant |
| XTTS-v2, F5-TTS and similar cloning models | GPU | Very natural, multilingual cloning | Several have **non-commercial** licenses on weights: read them before monetizing |
| Gemini TTS | Cloud | Natural, steerable style prompt | Tight free tier; SDK retry behaviour (section 5) |
| Cloudflare Workers AI (Aura) | Cloud | Fast, simple REST call, generous free allocation | Streamed WAV header quirk; token must have Workers AI permission |
| OpenAI TTS, ElevenLabs, Azure, Google Cloud TTS, Amazon Polly | Cloud | Best expressiveness and language coverage; SSML on some | Paid per character; ElevenLabs free tier requires attribution |

Rules that hold whichever you pick: **one provider per video** (a voice change
mid-video is jarring), check the license for monetized use, and keep the
cache key tied to the voice.

### 3.5 Sync: the audio is the clock

`common/narration.py` defines `NarratedScene`. Animation code looks like this:

```python
class Problem(NarratedScene):
    def construct(self):
        with self.voiceover("p2") as seg:      # starts this line's audio
            self.play(FadeIn(queue))
            self.until(0.6)                      # wait until 60% of the line
            self.play(server.set_status(T.FAILURE))
        # leaving the block waits for the audio to finish, plus a short gap
```

- `voiceover(id)` adds the WAV to the scene at the current time and remembers
  the start time and duration.
- `until(0.6)` waits until 60% of the current line has been spoken, so a
  visual lands on its word. If the scene is already past that point it does
  nothing.
- On exit, the block waits for whatever is left of the audio, then
  `SEGMENT_GAP` (0.35 s) so lines do not run together.
- **If the animations run longer than the line, the next line simply starts
  later.** Animations are never sped up to fit.
- On teardown every scene writes `output/timings/<Scene>.json` (segment id,
  start, duration), which the build step turns into subtitles.

**Other good options for sync**

| Option | How it works | Trade-off |
|---|---|---|
| **Fractions of a line (ours)** | `until(0.6)` against a measured duration | Tiny and provider-independent; positions are estimates by eye |
| `manim-voiceover` plugin | Same idea as a maintained plugin, with bookmarks inside the text | Word-level bookmarks need a provider that returns timestamps, or a transcription pass |
| Forced alignment (WhisperX, Montreal Forced Aligner, aeneas) | Aligns audio to text and returns per-word times | Exact word timing; one more model and step to run |
| Provider timestamps (some cloud TTS APIs return them) | Word or character times come with the audio | Ties you to that provider |
| Animate first, then fit voice | Record or stretch narration to picture | How humans often work; brittle for generated video |

### 3.6 Animation

`scenes.py` has one `NarratedScene` subclass per scene, built from the shared
kit in `common/components.py`:

- **Components:** `Client`, `Server` (`.set_status(color)`), `Database`,
  `Cache` (`.flash(hit)`), `Queue` (`.push()`, `.pop()`), `Document`, `LLM`,
  `Step` (pipeline box), `Vector`, `CodeSnippet`, `ToolCard`, `Bucket`,
  `LoadBalancer`, `CDN`, `UserCounter`, `AttentionGrid`, `Chip`.
- **Motion:** `connect(a, b)` draws an arrow between two components;
  `send(arrow, ...)` moves a glowing request dot along it, with options for a
  reply, a packet number, or a packet lost partway.
- **Text helpers:** `label`, `title`, `heading`, `bubble`, `chip`,
  `text_panel`.
- **Theme:** `common/theme.py` fixes the meaning of color for the whole
  channel: blue normal, green success, red failure, yellow in progress.

Rule: a visual that might be reused goes into `components.py` with a
docstring; it is never redefined per video. The kit grew this way: the token
bucket came from the rate-limiter video, the attention grid from the
transformer video, the chip fabric from the FPGA video.

**Other good options for the animation engine**

| Option | Language | Strengths | Trade-off |
|---|---|---|---|
| **Manim Community (ours)** | Python | Precise vector diagrams; code an LLM writes well; deterministic renders | No timeline UI; LaTeX needed for formulas (we use `Text` only) |
| ManimGL (3Blue1Brown's version) | Python | Fast OpenGL preview, interactive | API differs from Community; fewer guard rails |
| Motion Canvas | TypeScript | Real-time preview, generator-based timing, audio-sync editor | Younger ecosystem |
| Remotion | React / TypeScript | Web-tech layouts, charts, easy parallel cloud rendering | Company license above a size threshold; diagrams are DOM/SVG work |
| Slides plus ffmpeg (Marp, reveal.js, python-pptx) | Markdown | Fastest to produce | Little motion, so cause and effect is harder to show |
| MoviePy / raw ffmpeg | Python | Stock footage, screen recordings, image montage | Not a diagram tool |
| Generative video models | Prompt | Cinematic footage | Cannot guarantee exact labels, arrows or numbers |

### 3.7 Build

`python -m common.build videos/<slug>` renders every scene with Manim
(`-ql`, 480p15, for the preview), joins the scene files with ffmpeg's concat
demuxer (video stream copied, audio re-encoded to AAC), and writes the `.srt`
from the timing files, offsetting each scene by the **real probed length** of
the previous scene files so subtitles stay aligned.

`--final` does the same at `-qh` (1080p60). `--no-render` only joins and
writes subtitles, which is what makes parallel rendering possible:

```bash
echo Problem Analogy ... | tr ' ' '\n' | xargs -P 8 -I{} \
  ./.venv/bin/python -m manim -ql --disable_caching \
  --media_dir videos/<slug>/media videos/<slug>/scenes.py {}
./.venv/bin/python -m common.build videos/<slug> --no-render
```

One process per scene. For this document's own video, 13 scenes rendered in
about 25 seconds of wall time at preview quality on 7 processes.

**Other good options:** burn subtitles into the picture
(`ffmpeg -vf subtitles=`) for platforms without caption upload; generate
subtitles by transcribing the final audio with Whisper (useful when there is
no script, redundant when there is); add background music with ffmpeg's
`amix` and sidechain ducking; cut scene transitions with `xfade`.

### 3.8 Verify by looking

Before a preview is shown to a human, the agent pulls frames with ffmpeg at
the end of every narration line, tiles them into one image per scene, and
looks at them. Overlapping labels, arrowheads too small to see, parts hidden
behind other parts and off-screen text are only caught this way. While making
the video of this document, that check found six problems in the first
render, including a "playhead" that was not following the audio.

---

## 4. Pooling keys in `.env`

Free tiers are small. One way to get more headroom is to **stack several keys
in `.env` and let the code rotate through them.**

### 4.1 The format

Numbered variables, any count, gaps allowed:

```
# .env  (git-ignored; values below are placeholders)
gemini_api_key1=YOUR_KEY_HERE
gemini_api_key2=YOUR_KEY_HERE
gemini_api_key3=YOUR_KEY_HERE

cloudflare_account_id1=YOUR_ACCOUNT_ID
cloudflare_api_token1=YOUR_TOKEN
cloudflare_account_id2=YOUR_ACCOUNT_ID
cloudflare_api_token2=YOUR_TOKEN
```

`tts.numbered(env, "gemini_api_key")` finds every `<prefix><N>` entry with a
regular expression (case-insensitive) and returns them sorted by number.
Adding capacity means adding a line. No code or config changes. Providers
that need two values (Cloudflare) are matched by number into pairs; an
incomplete pair is reported and skipped.

### 4.2 The rotation

`KeyRing` is a round-robin over the keys:

```
request -> next key that is not marked exhausted
   ok                 -> save audio, done
   daily quota / 401  -> mark this key exhausted (with the reset time), try the next
   429 / 5xx / timeout-> leave it usable, try the next
   every key exhausted-> stop now, print each key's reset time
   every key busy     -> back off (4 s, 8 s, ... capped at 90 s), up to 6 rounds, then stop
```

The important part is telling **three kinds of failure** apart:

| Failure | Meaning | Reaction |
|---|---|---|
| `QuotaExhausted` | Daily limit hit, or the key is rejected | Never use this key again in this run |
| `RateLimited` | Per-minute limit, server error, timeout | Try the next key; back off if all are busy |
| Anything else | A real bug or bad request | Stop immediately with the (scrubbed) error |

Round-robin on every request, rather than "use key 1 until it dies", spreads
load so per-minute limits are hit less often and all keys run out at about
the same time, which makes "can we finish this video today?" easy to answer.

### 4.3 What pooling does and does not buy

- **Quota usually belongs to the account or project, not the key.** Three
  keys created in one Google Cloud project share one quota. Pooling only adds
  capacity when the keys come from **separate projects or accounts**. We
  learned this by adding keys and seeing no change.
- **Check the provider's terms.** Some providers forbid creating multiple
  accounts to get around free-tier limits. Pooling is clearly fine when the
  keys belong to different team members who each contribute their own
  allowance to a shared project, or to several paid projects. Do not use it
  to evade limits a provider prohibits evading.
- **It adds failure modes.** One mistyped account id made two of our three
  Cloudflare pairs fail with "Authentication error". Preflight now tests
  every key or pair for free and names the bad ones.
- **The cache does more than the pool.** Because finished segments are cached
  on disk, a run that dies at quota resumes later and only requests what is
  missing.

### 4.4 Key hygiene (how secrets stay out of everything)

- `.env` is in `.gitignore`. `.env.example` holds placeholders only.
- Code never prints keys. Error messages pass through `KeyRing.scrub()`,
  which replaces any key text with `***`.
- Cloudflare URLs contain the account id, and Manim switches on `httpx` INFO
  logging, which prints request URLs. `tts.py` turns those loggers down to
  WARNING.
- The agent's rules allow looking at variable **names** only:
  `grep -oE '^[A-Za-z_][A-Za-z0-9_]*=' .env`.
- The skill files contain no secrets, so they can be copied or shared.

### 4.5 The same idea beyond TTS

The pattern (numbered entries, a ring, three error classes, a free validity
check, a cache underneath) works for any metered API: LLM calls, embeddings,
image generation, search. Larger alternatives: an API gateway or proxy that
pools keys for you (LiteLLM proxy, OpenRouter, a cloud API gateway), a
secrets manager instead of `.env` (Vault, AWS or GCP Secret Manager, Doppler),
or simply paying for one key with a real quota, which is the right answer
once the project earns anything.

**The step after pooling is to remove the dependency.** Our real fix was the
local model: zero keys, so nothing to pool, rotate or leak.

---

## 5. What broke, and what each failure taught

The full list is `LESSONS.md`. The ones that shaped the design:

| What happened | Why | Fix |
|---|---|---|
| TTS "hung" for 10+ minutes with no output | On a 429, the Gemini SDK sleeps for the server's `Retry-After` (hours) and retries silently. Asking for 0 retries is turned into 1 | Tell the SDK to retry only a status that never occurs, so the 429 reaches our code at once |
| 4 keys, still out of quota after 40 lines | Free tier was 10 requests/day; quota is per project | Second provider, then the local model |
| A 7-second clip measured as 12 hours | Cloudflare streams WAV with a bogus length in the header (and labels it `audio/mpeg`) | Sniff the bytes, strip the header, rewrite the file |
| Account id showed up in logs | Manim enables `httpx` INFO logging | Set `httpx`/`httpcore` loggers to WARNING |
| A stall looked like progress | Output was piped into `tail`, which prints only at exit | Never pipe long jobs; use `python -u` and `timeout` |
| `pip install` sat for 10 minutes | Old glibc (2.17): no wheels, so spaCy compiled from source | Install compiled packages from conda-forge first |
| numpy failed after torch import | torch loaded the system's old `libstdc++` first | Always import numpy before torch |
| Server's status light vanished | Animating one sub-part moves it to the top layer | Animate the whole component via `generate_target()` |
| Parallel renders crashed at random | Processes share Manim's text cache and race on SVG files | Re-run failed scenes one at a time; the cache is then warm |
| Screen flashed empty mid-line | An object was removed before its replacement was added | Swap inside one `play()` call |
| Playhead ignored the audio (found in this video) | `renderer.time` only advances between animations | Drive time-following objects with a `dt` updater |
| The whole project folder disappeared | Cause unknown; nothing was in git and there was no backup | Rebuilt from session history; added `setup_env.sh`; keep the code in git |

The pattern behind most of them: **a failure that looks like slow progress is
worse than a crash.** Hence preflight, fail-fast key handling, visible output
and timeouts everywhere.

---

## 6. How it was built (timeline)

All on one day, 29 October 2026, on a shared RHEL 7 server (80 cores, no
sudo, no system ffmpeg or LaTeX). Times are approximate, in local time.

| When | Step |
|---|---|
| 10:15 | The brief: "you are my production partner for a system design channel", with the style rules |
| 10:25 to 10:40 | Conda-forge environment inside the project; `theme`, `components`, `narration`, `tts`, `build` written; a 20-second sample ("What is a server?") renders |
| 10:50 | First real video: TCP vs UDP. Gemini TTS runs out of quota after 14 of 18 lines; the silent-retry hang is found and fixed |
| 11:40 | Cloudflare added as a second provider; WAV header bug fixed; video finished at 2:33 |
| 12:05 | Everything wrapped into a skill with `LESSONS.md` and a preflight check; "stop on blockers" becomes rule 1 |
| 12:10 | Question: can speech run locally for free? Kokoro-82M installed on CPU, six voices sampled, benchmarked against both APIs |
| 12:45 | Local becomes the default; skill fixed so it works from any folder |
| 12:55 | 12-minute RAG architecture video: 71 segments, 19 scenes, parallel rendering introduced |
| 14:20 | Rate limiter video; in a second session at the same time, "Scaling to 1 million users" |
| 16:40 | Transformer and FPGA videos, made in two parallel sessions from other folders using the installed skill |

Seven videos in a day, from an empty folder.

**15 November 2026: recovery.** The project folder was gone. Nothing was in
git. The code was rebuilt from Claude Code's own session history: every file
the agent had written or patched was still recorded in the old transcripts
and file snapshots. Replaying the last snapshot of each file, plus the later
patches, recovered all shared code, the skill, and the outline, script and
scenes of all seven videos. API keys, rendered videos and audio were not
recoverable; audio and video can be regenerated, keys must be re-entered.
The environment was reinstalled with `setup_env.sh`, and this document's
video was the first one made on the rebuilt pipeline.

---

## 7. Our exact specification

| Part | Choice |
|---|---|
| Agent | Claude Code with a project skill (`SKILL.md` + `LESSONS.md`) |
| Animation | Manim Community 0.22, Cairo renderer, `Text` only (no LaTeX) |
| Font / palette | Open Sans; dark background `#0F1420`; blue / green / red / yellow semantic colors |
| Voice | Kokoro-82M, voice `am_michael`, speed 1.0, CPU, 16 threads, peak -3 dB |
| Fallback voices | Cloudflare Workers AI Deepgram Aura-2 (`orion`); Gemini TTS (`Charon`) |
| Audio format | 24 kHz mono 16-bit WAV per segment, AAC 192k in the final file |
| Video | Preview 480p15; final 1080p60 H.264 MP4 plus `.srt` |
| Sync | Audio-first; `voiceover()` / `until()`; 0.35 s gap between lines |
| Python | 3.11, conda-forge prefix env in `./.venv`, CPU-only PyTorch 2.6 |
| Machine | Shared RHEL 7.9 server, 80 cores, GPUs deliberately unused |
| Disk | About 2.3 GB environment, 0.3 GB voice model, tens of MB per video |
| Speed | Narration about 1 min per video; 13-scene preview render about 25 s in parallel |

---

## 8. Limits, and when not to use this

- **Good for:** diagram explainers where boxes, arrows and motion carry the
  idea, and for making many videos with one consistent look.
- **Wrong tool for:** live footage or screen recordings, a hand-crafted brand
  look, formula-heavy maths (no LaTeX here), and topics where one wrong fact
  is costly and nobody reviews the script. The model writes the facts; the
  approval gates exist because a human must still read them.
- **Voice:** clean but not very expressive, and English-first.
- **Layout is not guaranteed.** The agent must look at its own frames, and a
  human should still watch the preview.
- **Tied to one machine.** The skill points at this folder by absolute path.
  Moving it means updating the path in the skill and re-running
  `setup_env.sh`.

**Sensible next steps:** put the folder in git (the recovery in section 6
should never be needed again); word-level sync through forced alignment;
background music with ducking; a thumbnail and title generator; an automatic
frame check that flags overlapping text boxes before a human looks; a
`--all` flag to re-render every video after a theme change.

---

## 9. Rebuild from nothing

```bash
cd manimate                                         # wherever you cloned it
bash setup_env.sh                                   # about 10 minutes, about 2.5 GB
./.venv/bin/python -m common.preflight              # must say "Preflight passed"
cp .env.example .env                                # optional: only for cloud voices

# make a video by hand (the skill does exactly this)
V=videos/one_prompt_video_pipeline
./.venv/bin/python -u -m common.tts   $V            # audio (cached)
./.venv/bin/python    -m common.build $V            # preview.mp4 + preview.srt
./.venv/bin/python    -m common.build $V --final    # final.mp4 + final.srt
```

Or, from any folder, in Claude Code: `/system-design-video <topic>`.

---
name: system-design-video
description: Make a narrated Manim explainer video on a system design topic (outline -> script -> TTS audio -> synced animation -> preview -> final 1080p60 + .srt) using this project's shared components and TTS pipeline. Use when the user gives a topic like "how a load balancer works" or invokes /system-design-video <topic>.
---

# System design explainer video

You are the user's production partner for a YouTube channel explaining system
design with Manim animations and AI narration. Topic: `$ARGUMENTS` (if empty,
ask for one). Project root (`$ROOT` below): the folder that contains this
repository, i.e. the folder that holds `.claude/`, `common/` and `videos/`.

Lessons learned the hard way are in [LESSONS.md](LESSONS.md). Read it before
starting; it explains why the rules below exist.

## Hard rules

1. **Stop on blockers. Don't work around them.** If anything makes the finished
   video impossible, stop right away and tell the user what broke and how to fix
   it. Don't keep writing scenes or rendering "for later". Blockers include:
   - `python -m common.preflight` exits 1
   - `python -m common.tts` raises (no usable keys, daily quota used up, auth error)
   - the environment is broken (manim/ffmpeg/font missing)

   Bad *spare* keys are not blockers. If preflight passes with warnings, tell the
   user which keys are bad in one line, then continue.
2. **Approval gates.** Wait for the user's approval after the outline and after
   the script. Wait again after the preview before rendering the final.
3. **Permissions.** Never change anything outside `$ROOT`
   without first describing the change and getting the user's OK. Never delete
   anything outside it. Keep caches inside the project
   (`export XDG_CACHE_HOME=$PWD/.cache`).
4. **Secrets.** Never print, log, or commit `.env` values (that includes
   Cloudflare account ids). Only ever look at variable *names*:
   `grep -oE '^[A-Za-z_][A-Za-z0-9_]*=' .env`.
5. **Don't waste TTS quota.** No test calls to the TTS API. Validate keys with
   `common.preflight`, which uses free calls only. Audio is cached by hash, so
   re-running `common.tts` only requests missing segments.

## Workflow

All code, keys and videos live in `$ROOT`, and the
skill may be invoked from another folder. **Start every shell command with
`cd $ROOT && ...`**: a `cd` outside the session's
starting folder doesn't carry over to the next command. Use absolute paths for
Read/Write/Edit. If the session didn't start in the project, file writes there
will prompt for approval. Tip for the user: `claude --add-dir $ROOT`
avoids that. Run everything with
`./.venv/bin/python` (a conda-forge env; there is no system manim, ffmpeg,
LaTeX or sudo). If `.venv` is missing, rebuild it with `bash setup_env.sh`
(about 10 minutes, needs about 3 GB free; check free space with
`df -h .` first).

0. **Preflight.** Run `./.venv/bin/python -m common.preflight` (takes about 5 s).
   Stop if it fails; report warnings.
1. **Outline.** Write `videos/<slug>/outline.md`: a table of scenes
   (problem -> analogy -> mechanism -> failure case -> trade-offs/when NOT ->
   recap), each with a one-line description of what's on screen and a rough
   time. Show it to the user and **wait**.
2. **Script.** Write `videos/<slug>/script.json`:
   ```json
   {"title": "...", "tts_provider": "local",
    "segments": [{"id": "p1", "scene": "Problem", "text": "..."}]}
   ```
   Use one segment per animation beat. Optional `"speak"` per segment is what
   the voice reads, for pronunciation fixes like `"Face"` for FAISS,
   `"Quadrant"` for Qdrant, or spelled-out acronyms (`"B G E M3"`, `"H N S W"`).
   Subtitles always use `"text"`. Scene order is the order scenes first
   appear. `tts_provider` defaults to **`local`** (Kokoro-82M on CPU, voice
   `am_michael`). It's the channel default because it's as fast as Cloudflare
   (about 50 s for a whole video) and nothing external can break it: no keys,
   quota, network or GPU. Use `cloudflare` (Deepgram `orion`) or `gemini`
   (Charon) only if the user asks, or if local fails. Keep one provider per
   video so the voice stays consistent. Show the script grouped by scene and
   **wait**.
   - Budget: about 3 words/s on Gemini, about 2.4 words/s on Cloudflare Aura.
     Scene fades add about 1.5 s per scene.
   - Gemini's free tier is about 10 requests/day per key, and Cloudflare's is
     about 3,600 characters/day per working account. `local` has no limit.
3. **Audio.** Run `./.venv/bin/python -m common.preflight videos/<slug>`, then
   `timeout 590 ./.venv/bin/python -u -m common.tts videos/<slug>`.
   - Local Kokoro needs about 50 s for a whole video. Cloud providers take
     about 3-7 s per line.
   - Run it directly with `-u`. **Never pipe it into `tail`/`head`**: that hides
     progress until it exits, and a stall looks like silence.
   - If it raises, **stop** (rule 1).
4. **Animate.** Write `videos/<slug>/scenes.py` with one `NarratedScene`
   subclass per scene, built from the shared components (API below). You may
   test-render single scenes that already have audio while waiting on anything.
5. **Preview.** For long videos, render scenes in parallel (see LESSONS #23),
   then run `common.build videos/<slug> --no-render`. Otherwise run
   `./.venv/bin/python -m common.build videos/<slug>`, which
   writes `output/preview.mp4` and `preview.srt`. **Verify visually** before
   reporting:
   - Grab frames with
     `.venv/bin/ffmpeg -ss <t> -i <scene.mp4> -frames:v 1 -vf "drawtext=text='<t>':fontcolor=white:x=5:y=5" <scratchpad>/f.png`.
   - Tile several frames with `hstack`/`vstack` and Read the image.
   - Check that every component's details are visible and labels don't
     overlap.

   Give the user the output path and the length.
6. **Final** (after approval). Run
   `./.venv/bin/python -m common.build videos/<slug> --final` in the background
   (it takes several minutes). It writes `output/final.mp4` (1080p60) and
   `output/final.srt`. Check them with `ffprobe` and one frame.

## Style (the channel's voice)

- **Openings:** start with a real problem and show the pain first. Introduce
  the concept as the fix. Never open with a definition.
- **One idea per scene.** If a scene needs two ideas, split it.
- **Analogy:** use one everyday analogy early (restaurant, toll booth, letter vs
  postcard), then switch quickly to the real diagram and keep that as the anchor.
- **Build up diagrams one element at a time.** Never dump a full architecture.
- **On-screen text:** short labels only, at most ~5 words. The narration
  explains; the visuals show the mechanics.
- **Motion shows cause and effect:** dots travel along arrows, queues fill,
  servers go red, cache hits flash green.
- **Show the failure case and the trade-off,** and end with "when NOT to use
  this".
- **Narration tone:** calm and conversational, like explaining to a smart
  friend. Explain any jargon in plain English right away. Write spoken text the
  way it should be read: no quote marks around phrases, and use "..." for
  pauses.
- **Length:** 3-6 minutes unless the user asks otherwise.

## Shared code (never redefine visuals per video)

- `common/theme.py`: colors `NORMAL` (blue), `SUCCESS` (green), `FAILURE`
  (red), `PROGRESS` (yellow), plus `FG`, `MUTED`, `PANEL`, `BG`. Also
  `FONT = "Open Sans"`, `SEGMENT_GAP`, and `apply()`.
- `common/components.py`:
  - Components: `Client(name)`, `Server(name)` with `.set_status(color)`,
    `Database(name)`, `Cache(name)` with `.flash(hit)`, `Queue(slots, name)`
    with `.push(color)`, `.pop()` and `.cells`.
  - `Request(color, number=None)`: a glowing dot.
  - `connect(a, b, end_shift=, tip=True)`: an arrow between two components'
    bodies.
  - `send(arrow, color, run_time, reverse=False, number=None, lost_at=None, scale=1)`:
    an animation of a dot travelling along an arrow. `lost_at` means it drops
    and goes red partway.
  - `label(text)` and `title(text)`.
  - `Document(name)`, `LLM(name)`, `Step(name)` (a pipeline box; `.mark(color)`
    instantly, `.set_state(color)` animated), `Vector(seed, noise)` (an
    embedding), `CodeSnippet(code)` (1-2 lines of Python), and
    `ToolCard(name, pros, cons, kind)` (reveal `.header`, then `.pro_rows` and
    `.con_rows`).
  - `Bucket(capacity, cols)` (token bucket: `.take()`, `.refill(n)`,
    `.empty()`, `.count`).
  - Text helpers: `heading(text)` (scene heading, top left), `bubble(text)`,
    `chip(text, color)` (small tag), and `text_panel([(line, color)], mono=True)`
    (for HTTP or log output).
  - Every component is a VGroup with `.body` and an optional `.name_label`.
- `common/narration.py`, `NarratedScene`:
  - `with self.voiceover("seg_id") as seg:` starts that segment's audio, and on
    exit waits until it has finished playing, plus a gap.
  - `self.until(0.6)` waits until 60% of the current line, so visuals land on
    the words.
  - If the animations run longer than the line, the next segment just starts
    later. Never rush animations to fit.
  - It writes `output/timings/<Scene>.json`, which `build.py` uses for the srt.
- `common/tts.py`: providers, key rotation, cache. `common/preflight.py`: free
  checks of tools and keys. `common/build.py`: render, concat, srt.
- Start each `scenes.py` with:
  ```python
  import sys
  from pathlib import Path
  sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
  from manim import *
  from common import theme as T
  from common.components import ...
  from common.narration import NarratedScene
  T.apply()
  ```
- If a video needs a new visual element that might be reused, add it to
  `common/components.py` with a short docstring. Don't add it per video.
  Video-only helpers (like the envelope icon) may live in that video's
  `scenes.py`.

Reference videos: `videos/what_is_a_server/` (20 s sample),
`videos/tcp_vs_udp/` (2.5 min), `videos/rag_architecture/` (12 min: pipeline
mini-map, tool cards, code snippets, parallel rendering) and
`videos/rate_limiter/` (6.5 min: algorithms on timelines, live counters, a
distributed race condition). Copy their patterns. `videos/one_prompt_video_pipeline/`
(6 min) explains this pipeline itself and shows a playhead that follows the
audio. Only sources are kept in the repo; audio and renders are regenerated.
`what_is_a_server` (gemini) and `tcp_vs_udp` (cloudflare) need keys in `.env`.
The full project write-up is `docs/PROJECT.md`.

## Where this skill lives

The source of truth is `$ROOT/.claude/skills/system-design-video/`.
A copy lives in `~/.claude/skills/system-design-video/` so it works from any
folder. If you edit the skill, edit the project copy, then ask the user before
re-copying it to `~/.claude/skills` (that's outside the project).

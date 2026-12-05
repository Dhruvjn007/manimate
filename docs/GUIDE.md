# Manimate: the complete guide

This guide explains how the project works from end to end, so you can use it, change it, or build your own version. For a quick start, read the [README](../README.md). For the design history (what was tried, what broke, and why), read [PROJECT.md](PROJECT.md).

Contents

1. [The big idea](#1-the-big-idea)
2. [The pipeline, stage by stage](#2-the-pipeline-stage-by-stage)
3. [The files of one video](#3-the-files-of-one-video)
4. [Keeping animation in sync with the voice](#4-keeping-animation-in-sync-with-the-voice)
5. [The shared visual kit](#5-the-shared-visual-kit)
6. [Landscape videos vs vertical Reels](#6-landscape-videos-vs-vertical-reels)
7. [Voices (TTS)](#7-voices-tts)
8. [Rendering and subtitles](#8-rendering-and-subtitles)
9. [The AI agent: skill, rules and lessons](#9-the-ai-agent-skill-rules-and-lessons)
10. [Making a whole playlist](#10-making-a-whole-playlist)
11. [Data-driven videos (DSA)](#11-data-driven-videos-dsa)
12. [Writing your own video by hand: a worked example](#12-writing-your-own-video-by-hand-a-worked-example)
13. [Performance tips](#13-performance-tips)
14. [Troubleshooting](#14-troubleshooting)
15. [Extending the project](#15-extending-the-project)

---

## 1. The big idea

Making an animated explainer by hand takes hours: you write a script, record a voiceover, animate it in an editor, and then fiddle with the timing until the visuals match the words.

This project breaks that work into steps that a machine can do and check:

- **Narration is data.** The script is a JSON list of short lines, and each line is one animation beat.
- **Audio comes first.** Every line is turned into speech *before* any animation is written, so the exact length of each line is known.
- **The animation follows the audio.** Scenes are Python code (Manim). They say "start this line, and when 60% of it has been spoken, show the database". The code reads the real audio lengths, so the timing is always right.
- **The visuals come from one shared kit**, so every video looks consistent and new videos are quick to write.
- **An AI agent drives the whole thing** from a single prompt by following a written playbook (a Claude Code *skill*). It also checks its own rendered frames.

Because every step is a plain file and a command, you can run any step by hand, rerun just one scene, or swap out any part (the voice, the look, the agent).

---

## 2. The pipeline, stage by stage

```
prompt ─► 0 Preflight ─► 1 Outline ─► 2 Script ─► 3 Audio ─► 4 Scenes ─► 5 Preview ─► 6 Final
```

| # | Stage | Command / file | What happens |
|---|---|---|---|
| 0 | Preflight | `python -m common.preflight [videos/<slug>]` | Free checks: Manim, ffmpeg, font, voice model, and any API keys. Exit code 1 means stop. |
| 1 | Outline | `videos/<slug>/outline.md` | A table of scenes: problem → analogy → mechanism → failure case → trade-offs → recap. |
| 2 | Script | `videos/<slug>/script.json` | The narration, one segment per beat. Each segment is tagged with the scene it belongs to. |
| 3 | Audio | `python -u -m common.tts videos/<slug>` | Makes one WAV per segment, cached by a hash of the text and voice. Writes `audio_path` and `duration` back into the script. |
| 4 | Scenes | `videos/<slug>/scenes.py` | One Manim class per scene. Each `voiceover()` block plays one segment's audio. |
| 5 | Preview | `python -m common.build videos/<slug> [--jobs N]` | Renders 480p, joins the scenes, writes `output/preview.mp4` and `.srt`. |
| 6 | Final | `python -m common.build videos/<slug> --final [--jobs N]` | Renders 1080p, giving `output/final.mp4` and `final.srt`. |

Always run commands from the repo root with `./.venv/bin/python`.

**Why audio before animation?** Speech length can't be predicted precisely. If the animation were written first, every line would need re-timing later. Making the audio first means the animation code can wait on real numbers.

---

## 3. The files of one video

```
videos/<slug>/
├── outline.md        human-readable plan (not used by code)
├── script.json       narration + (after TTS) audio paths and durations
├── scenes.py         Manim scenes
├── audio/            generated WAVs, named by hash        (git-ignored)
├── media/            Manim's partial renders              (git-ignored)
└── output/           preview/final mp4 + srt, timings/    (git-ignored)
```

### `script.json`

```json
{
  "title": "Build a URL shortener, part 3: deploy",
  "tts_provider": "local",
  "format": "reel",
  "segments": [
    {"id": "h1", "scene": "Hook",
     "text": "Our shortener works on a laptop. In this final part, we ship it."},
    {"id": "d1", "scene": "Docker",
     "text": "First, package it. A small Dockerfile...",
     "speak": "First, package it. A small Docker file..."}
  ]
}
```

| Field | Meaning |
|---|---|
| `title` | Video title |
| `tts_provider` | `local` (default), `gemini` or `cloudflare`. Use one provider per video so the voice stays the same. |
| `format` | Optional. `"reel"` makes a 9:16 video with burned-in captions. |
| `segments[].id` | The id that `scenes.py` uses: `with self.voiceover("d1"):` |
| `segments[].scene` | The scene class this line belongs to. The order scenes first appear here is the order of the video. |
| `segments[].text` | What the subtitles show |
| `segments[].speak` | Optional. What the voice actually reads, for pronunciation fixes such as "Docker file", "Face" for FAISS, or "H N S W". |
| `audio_path`, `duration` | Filled in by `common.tts`. Don't write these yourself. |

---

## 4. Keeping animation in sync with the voice

`common/narration.py` defines `NarratedScene`, the base class of every scene:

```python
class Docker(Reel):                       # Reel is a NarratedScene for 9:16
    def construct(self):
        h = heading("Package it")
        df = CodeBlock("FROM node:20-slim\n...", language="dockerfile", filename="Dockerfile")
        with self.voiceover("d1"):        # starts segment d1's audio at this moment
            self.play(Write(h), FadeIn(df), run_time=0.7)
            self.until(0.6)               # wait until 60% of the line has been spoken
            self.play(Create(df.mark(3)))  # highlight line 4 just as the voice says it
        # leaving the block waits for the rest of the line, plus a short gap
```

The rules:

- `voiceover(id)` adds the segment's WAV to the scene's soundtrack at the current time.
- `until(f)` waits until fraction `f` of the current line has played. If that point has already passed, it does nothing.
- When the block ends, the scene waits for whatever is left of the line, plus `SEGMENT_GAP`.
- If the animations run *longer* than the line, the next line simply starts later. Animations are never sped up to fit.
- Each scene writes `output/timings/<Scene>.json` with the start time of each line. The build step uses these files to place the subtitles exactly.

---

## 5. The shared visual kit

Never redefine visuals inside a video. If something could be reused, add it to `common/`.

| Module | Contents |
|---|---|
| `theme.py` | Colors with a meaning: `NORMAL` (blue), `SUCCESS` (green), `FAILURE` (red), `PROGRESS` (yellow), plus `FG`, `MUTED`, `PANEL`, `BG`. Font is Open Sans. `apply(vertical=)` sets the frame. |
| `components.py` | `Client`, `Server` (`.set_status`), `Database`, `Cache` (`.flash(hit)`), `Queue` (`.push/.pop`), `LoadBalancer`, `CDN`, `Request` (a glowing dot), `connect(a, b)`, `send(arrow, …)` (a dot travels along an arrow, and `lost_at=` drops it), `Step` (a pipeline box), `Document`, `LLM`, `Vector`, `CodeSnippet`, `CodeBlock` (syntax-highlighted panel with a filename and `.mark(lines)`), `ToolCard`, `Bucket` (token bucket), plus `heading`, `label`, `chip`, `bubble` and `text_panel` |
| `reel.py` | `Reel` (vertical scene with `.clear()` and `.outro()`), `person`, `crowd`, `fan`, `varrow`, `Meter` (an animated bar), `Lifelines` (sequence diagrams), `Table`, `big_text`, `tag`, `mono_tag`, `strike` |
| `dsa.py` | `ArrayRow`, `Pointer`, `HashMapPanel`, the DSA `CodeBlock`, complexity chips, intro and follow-up cards |
| `ml.py` | `MLReel` (its outro ends with a question for the comments), `plot_axes`, `scatter`, `blobs`, `NeuralNet`, `grid_world`, `tree_icon` |

**Style rules the kit is built around:** open with a real problem and never with a definition; one idea per scene; one everyday analogy, then the real diagram; build diagrams one element at a time; on-screen text of at most about 5 words; motion that shows cause and effect; always show the failure case and when *not* to use the idea.

---

## 6. Landscape videos vs vertical Reels

| | Landscape (default) | Reel |
|---|---|---|
| Set by | `T.apply()` | `T.apply(vertical=True)` and `"format": "reel"` in `script.json` |
| Base class | `NarratedScene` | `Reel` (or `MLReel`) |
| Preview | 854x480 @ 15 fps | 480x854 @ 15 fps |
| Final | 1920x1080 @ 60 fps | 1080x1920 @ 30 fps |
| Subtitles | `.srt` file | `.srt` file **and** captions burned in, a few words at a time |
| Typical length | 3–12 min | about 2 min |

**Reel layout.** The frame is 8 x 14.22 units. Keep diagrams on the "stage", which runs from x -3.6 to 3.6 and y -1.9 to 5.1. `heading()` sits at the top, around y 4.8. Burned-in captions go below y -2, so nothing important may sit there.

---

## 7. Voices (TTS)

`common/tts.py` has three providers:

| Provider | Voice | Keys | Notes |
|---|---|---|---|
| `local` (default) | Kokoro-82M `am_michael` | none | Runs on CPU, about 1 min per video, no quota, works offline once the model is downloaded |
| `gemini` | Charon | `gemini_api_key1…N` | Very natural, but the free tier allows about 10 requests a day per key |
| `cloudflare` | Deepgram Aura `orion` | `cloudflare_account_id1` + `cloudflare_api_token1`, … | Fast; the free tier allows about 3,600 characters a day |

- **Cache:** each WAV is named by a hash of provider, voice and text. Running TTS again only makes lines that are missing, so you can edit one line and only that line is regenerated.
- **Key rotation:** list as many numbered keys as you like in `.env`. When one runs out of quota, the next is used. Only use separate keys where the provider's terms allow it.
- **Never pipe TTS into `head` or `tail`.** That hides its progress, and a stall then looks like silence. Run it with `-u`.

---

## 8. Rendering and subtitles

`common/build.py`:

1. Finds the scene order from `script.json`.
2. Renders each scene with Manim (`-ql` for the preview, `-qh` for the final). `--jobs N` renders N scenes at once.
3. Joins the scene videos with ffmpeg.
4. Builds subtitle cues from `output/timings/*.json` and writes the `.srt`.
5. For Reels, it splits each line into chunks of about 22 characters, writes an `.ass` file, and burns the captions into the MP4.

`--no-render` skips step 2. Use it when you rendered some scenes yourself, for example only the scenes you changed.

---

## 9. The AI agent: skill, rules and lessons

The one-prompt workflow is a [Claude Code skill](https://docs.claude.com/en/docs/claude-code/skills): plain Markdown instructions in `.claude/skills/system-design-video/`.

- **`SKILL.md`** is the playbook: the stages above, the style rules, the API of the visual kit, and these hard rules:
  1. **Stop on blockers.** If preflight fails or TTS raises an error, stop and report it. Don't work around it.
  2. **Approval gates** after the outline, the script and the preview. The user can turn them off.
  3. **Stay in the project folder.** Ask before changing anything outside it.
  4. **Never print or commit secrets.**
  5. **Don't waste TTS quota.** Make no test calls, and rely on the cache.
- **`LESSONS.md`** lists every mistake that cost real time, with its fix. Examples: parallel renders racing on Manim's text cache; scene classes named after Manim classes; overlapping labels that only a frame check catches. The agent reads it before every video. When you hit a new problem, add a lesson there.

**Self-checking.** After the preview, the agent pulls frames from every scene (`preview_check.sh` makes a contact sheet of the last frame of each scene) and looks at them for text that overlaps, is cut off or can't be read before it asks for approval.

You can use another agent or LLM: give it `SKILL.md` and `LESSONS.md` as instructions, along with a shell.

---

## 10. Making a whole playlist

1. Ask the agent for a series. For example: "Make a 20-video playlist on databases, vertical Reels, about 2 minutes each."
2. It writes a plan file (like `videos/bdp_series_plan.md`) with numbers, slugs and titles, plus the topics each video covers.
3. Each video is made as usual in `videos/<prefix>NN_<slug>/`.
4. It is published into a playlist folder:

   ```bash
   OUT="databases playlist" bash publish_reel.sh videos/db01_what_is_a_db "01 - What is a database"
   ```

   `publish_reel.sh` renders the final in parallel, copies `NN - Title.mp4` and `.srt` into the folder, and deletes the bulky intermediate renders.

Every outro ends with a recap and "Follow for Part N+1": `self.outro(seg_id, recap_items, next_title, part)`.

---

## 11. Data-driven videos (DSA)

The 78 LeetCode videos don't contain any hand-written scene code. Their `scenes.py` is three lines:

```python
from common.dsa_auto import make_scenes
globals().update(make_scenes(__name__, __file__))
```

The whole video lives in `script.json`: a `"dsa"` header (problem number, title, difficulty, hook, follow-up) plus a list of `"do"` actions on each segment, such as `{"new": "array", ...}`, `{"hl": id, "i": 2}` or `{"move": ptr, "i": 3}`. `common/dsa_auto.py` turns these into animated arrays, linked lists, trees, graphs, stacks and charts. Its docstring lists every action. This is a good pattern for any series where the videos share one structure.

---

## 12. Writing your own video by hand: a worked example

```bash
mkdir -p videos/my_first_video
```

`videos/my_first_video/script.json`:

```json
{"title": "What a cache does", "tts_provider": "local", "format": "reel",
 "segments": [
  {"id": "a1", "scene": "Slow", "text": "Every request goes all the way to the database. That's slow."},
  {"id": "a2", "scene": "Fast", "text": "Put a cache in front, and repeat requests come back in a millisecond."}
 ]}
```

`videos/my_first_video/scenes.py`:

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from manim import *
from common import theme as T
from common.components import Client, Database, Cache, connect, send, heading
from common.reel import Reel

T.apply(vertical=True)


class Slow(Reel):
    def construct(self):
        c = Client("you").move_to(UP * 3.5)
        db = Database("DB").move_to(UP * 0.5)
        a = connect(c, db)
        with self.voiceover("a1"):
            self.play(FadeIn(c), FadeIn(db), GrowArrow(a))
            self.play(send(a, T.PROGRESS, run_time=2.0))
        self.clear()


class Fast(Reel):
    def construct(self):
        h = heading("Add a cache")
        cache = Cache("cache").move_to(UP * 2.0)
        with self.voiceover("a2"):
            self.play(Write(h), FadeIn(cache))
            self.until(0.5)
            self.play(cache.flash(True))
```

```bash
./.venv/bin/python -u -m common.tts   videos/my_first_video
./.venv/bin/python    -m common.build videos/my_first_video          # output/preview.mp4
./.venv/bin/python    -m common.build videos/my_first_video --final  # output/final.mp4
```

---

## 13. Performance tips

- Render scenes in parallel with `--jobs N` (about one job per 4–8 cores is a good choice).
- Iterate on one scene at a time: `python -m manim -ql --media_dir videos/X/media videos/X/scenes.py SceneName`, then `common.build videos/X --no-render`.
- Don't run TTS and a heavy final render at the same time on a busy machine, because TTS can time out.
- `publish_reel.sh` deletes `media/` after publishing. Delete `videos/*/output` too if you need the disk space, since everything can be regenerated.

## 14. Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `Preflight failed` | Read the line marked ✗. It is usually a missing font or model, or a bad key. |
| `No audio for 'x1'` | Run `common.tts` first, or the segment id in `scenes.py` doesn't match the one in `script.json`. |
| Empty-SVG or text errors during parallel render | Manim's text-cache race: run `find videos/X/media/texts -size 0 -delete` and re-run that scene |
| `SurroundingRectangle has no attribute 'capabilities'` (or similar) | A scene class shadows a Manim name (`Create`, `Code`, `Table`, `Queue`). Rename the scene class and its `"scene"` in `script.json`. |
| Words cut off or overlapping | Use `scale_to_fit_width(T.STAGE_W)`, a smaller `size=`, or split the scene in two |
| Animation and voice drift apart | Use `self.until(f)` instead of fixed `wait()` calls |
| Voice mispronounces a word | Add a `"speak"` field to that segment |

## 15. Extending the project

- **New visual:** add a class to `common/components.py` (or `reel.py`) with a short docstring, and list it in `SKILL.md` so the agent knows about it.
- **New voice provider:** add a class to `common/tts.py` with `synthesize(text) -> bytes` and register it in `ring()`.
- **New look:** change `common/theme.py` only. Every video picks up the change on its next render.
- **New series type:** follow the `dsa_auto.py` pattern. Write one generic scene engine, then each video is just JSON.

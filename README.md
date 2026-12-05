# Manimate

**One prompt in, a narrated and animated explainer video out.**

You type one line into [Claude Code](https://claude.com/claude-code):

```
/system-design-video how a load balancer works
```

and you get back a [Manim](https://www.manim.community/) animated video. It has a natural voiceover, the animations are timed to the words, subtitles are included, and it renders at 1080p. It can make normal 16:9 YouTube videos or vertical 9:16 Reels/Shorts with burned-in captions.

The voice runs **locally** (Kokoro-82M on CPU), so the default setup needs **no API keys, no GPU and no paid service**. Cloud voices (Gemini, Cloudflare) are optional.

More than 240 videos have been made with this repo: system design, backend development, DSA/LeetCode and AI/ML playlists. The source of every one of them is in [`videos/`](videos/).

---

## How it works (30-second version)

```
 your prompt
     │
     ▼
 Preflight ─► Outline ─► Script ─► Voice ─► Animate ─► Preview ─► Final
 (free         (scene     (one line  (WAV per  (Manim     (480p,     (1080p MP4
  checks)       table)     per beat)  line,     code timed low-res,    + .srt,
                                      cached)   by audio)  checked)   captions)
```

1. An AI agent (Claude Code, following the playbook in [`.claude/skills/system-design-video/SKILL.md`](.claude/skills/system-design-video/SKILL.md)) writes a scene outline and a narration script.
2. `common/tts.py` turns each narration line into speech and caches it by hash.
3. The agent writes Manim scenes using a shared visual kit (`common/components.py`): servers, databases, caches, queues, requests that travel along arrows, code blocks and more. Each scene waits on the real audio length, so the visuals land on the words.
4. `common/build.py` renders every scene, joins them, and writes subtitles. Reels also get captions burned into the video.

The full explanation is in **[docs/GUIDE.md](docs/GUIDE.md)**. The original design write-up, with the alternatives considered and the bugs hit along the way, is in [docs/PROJECT.md](docs/PROJECT.md).

---

## Setup

### Requirements

| | |
|---|---|
| OS | Linux or macOS. On Windows, use WSL2 (Ubuntu). |
| Conda | [Miniforge](https://github.com/conda-forge/miniforge) (or any conda/mamba). It supplies Manim, ffmpeg, cairo and pango prebuilt, so you don't need sudo. |
| Disk | About 3 GB for the environment, plus space for renders |
| CPU | Any modern CPU. More cores make parallel scene rendering faster. No GPU is needed. |
| Claude Code | Only for the one-prompt workflow. Every step can also be run by hand. |

### Install

```bash
git clone https://github.com/Dhruvjn007/manimate.git
cd manimate

bash setup_env.sh                        # builds ./.venv (about 10 min, about 2.5 GB); nothing is installed outside this folder
./.venv/bin/python -m common.preflight   # must end with "Preflight passed"
```

`setup_env.sh` creates a conda-forge environment in `./.venv` with Python 3.11, Manim, ffmpeg and spaCy. It then installs CPU-only PyTorch, the Kokoro TTS model and its English front end. Every cache stays inside the project folder.

**Optional cloud voices:** run `cp .env.example .env` and fill in your keys. `.env` is git-ignored.

### Make the slash command available

The skill is already inside the repo at `.claude/skills/system-design-video/`. Claude Code loads it automatically when you start `claude` **inside this folder**:

```bash
cd manimate
claude
```

If you want to use it from any folder, copy the skill to your user skills folder:

```bash
mkdir -p ~/.claude/skills && cp -r .claude/skills/system-design-video ~/.claude/skills/
```

Then start Claude Code with `claude --add-dir /path/to/manimate`.

---

## Get a video from a single prompt

Inside Claude Code:

```
/system-design-video how a CDN works
```

The agent will:

1. **Preflight:** check the tools, font, voice model and any keys.
2. Write `videos/<slug>/outline.md` and ask you to approve it.
3. Write `videos/<slug>/script.json` (the narration) and ask you to approve it.
4. Generate the voice, about 1 minute on CPU.
5. Write `videos/<slug>/scenes.py`, render a low-res preview, and check its own frames for overlapping or cut-off text.
6. After you approve the preview, render **`videos/<slug>/output/final.mp4`** plus **`final.srt`**.

You can skip the approval gates by saying so ("don't ask me for approval"). You can also ask for a format, for example "make it a vertical Reel, about 2 minutes", or a whole series: "make a playlist of 10 videos on databases".

The topic doesn't have to be system design. Anything that can be drawn as boxes, arrows, charts, code and data structures works.

---

## Make a video by hand (no AI needed)

Every video is three source files in `videos/<slug>/`:

| File | What it is |
|---|---|
| `outline.md` | Scene table (for humans) |
| `script.json` | The narration: one segment per animation beat |
| `scenes.py` | Manim scenes, one class per scene, that use the shared components |

```bash
V=videos/rate_limiter
./.venv/bin/python -u -m common.tts   $V                       # 1. narration audio (cached per line)
./.venv/bin/python    -m common.build $V --jobs 6              # 2. output/preview.mp4 + .srt (480p, fast)
./.venv/bin/python    -m common.build $V --final --jobs 6      # 3. output/final.mp4 + .srt (1080p)
```

For vertical Reels, use the helper scripts:

```bash
bash preview_check.sh videos/bdp01_type_a_url                                        # preview + contact sheet of every scene
OUT="my playlist" bash publish_reel.sh videos/bdp01_type_a_url "01 - Type a URL"     # final 1080x1920 into "my playlist/"
```

---

## What's in the repo

```
manimate/
├── setup_env.sh              builds ./.venv (conda-forge + pip), everything stays local
├── .env.example              key format for the optional cloud voices
├── preview_reel.sh           audio + low-res preview of a Reel
├── preview_check.sh          preview + per-scene contact sheet (for layout checks)
├── publish_reel.sh           final Reel render, copied into a playlist folder
├── common/                   the shared engine
│   ├── theme.py              colors, font, landscape/vertical frame
│   ├── components.py         visual kit: Client, Server, Database, Cache, Queue, CodeBlock, ...
│   ├── narration.py          NarratedScene: voiceover() + until() keep animation in sync with audio
│   ├── reel.py               vertical 9:16 layout helpers (Reel, Meter, tag, crowd, ...)
│   ├── dsa.py, dsa_auto.py   data-structure visuals; DSA videos written only as JSON
│   ├── ml.py                 AI/ML visuals (plots, neural nets, ...)
│   ├── tts.py                local Kokoro / Gemini / Cloudflare voices, key rotation, cache
│   ├── preflight.py          free checks before any work starts
│   └── build.py              render, concat, subtitles, burned captions
├── videos/<slug>/            one folder per video (sources only; audio and renders are regenerated)
├── .claude/skills/system-design-video/
│   ├── SKILL.md              the playbook the agent follows
│   └── LESSONS.md            every mistake that cost time, and its fix
└── docs/
    ├── GUIDE.md              complete explanation of the project
    └── PROJECT.md            original design write-up and build history
```

### Included videos

| Prefix | Series | Videos | Format |
|---|---|---|---|
| `sdp` | System design playlist | 34 | Reels |
| `bdp` | Backend development playlist (plan: `videos/bdp_series_plan.md`) | 50 | Reels |
| `dsa` | DSA / LeetCode playlist (plan: `videos/dsa_series_plan.md`) | 78 | Reels |
| `aml` | AI / ML playlist (plan: `videos/aml_series_plan.md`) | 77 | Reels |
| others | `rag_architecture`, `rate_limiter`, `scaling_to_1m_users`, `transformer_architecture`, `fpga`, `tcp_vs_udp`, `what_is_a_server`, `one_prompt_video_pipeline` | 8 | 16:9 |

Rebuild any of them with the three commands above.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Preflight fails on the font | It names the missing font (Open Sans). Install it in `~/.fonts`, then run `fc-cache -f`. |
| `pycairo` / `manimpango` build errors | Don't install Manim with pip. Use `setup_env.sh`, which takes them prebuilt from conda-forge. |
| Parallel renders crash with an empty-SVG error | Run `find videos/<slug>/media/texts -size 0 -delete` and re-run. `preview_check.sh` does this for you. |
| `'X' object has no attribute ...` in one scene | A scene class is named like a Manim class (`Code`, `Create`, `Table`, `Queue`). Rename the scene. |
| TTS stalls or times out | Run it on its own, not at the same time as a heavy render. Lines already generated are cached and won't be redone. |

More lessons are in [LESSONS.md](.claude/skills/system-design-video/LESSONS.md).

## License

[MIT](LICENSE). Use it, fork it, make videos.

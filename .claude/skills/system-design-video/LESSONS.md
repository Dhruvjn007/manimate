# Lessons learned (read before starting)

Each item cost real time in earlier sessions. The fixes are already in
`common/`; this file says why they're there, so nobody "simplifies" them away.

## TTS / API

1. **The Gemini SDK hid rate limits as hangs.** On a 429, google-genai's
   `interactions` client sleeps for the server's `Retry-After` (which can be
   hours) and then retries, so there's no exception and no output.
   `retry_options={"attempts": 0}` doesn't help: the SDK quietly turns 0 into 1.
   The fix in `tts.py` is `"retry_options": {"attempts": 1, "http_status_codes": [599]}`,
   which tells the SDK to retry only a status that never happens, so a 429
   reaches our code at once. Per-call `timeout=` did **not** stop the sleep. If
   a TTS call ever "hangs", suspect a hidden retry before a slow network; a
   `faulthandler.dump_traceback_later(20)` stack dump shows it right away.
2. **Gemini free tier: 10 TTS requests per day per key**
   (`gemini-3.8-flash-tts`). With 4 keys that's about 40 segments a day,
   roughly one video. Daily-quota errors say "per day" and "retry in 1h42m".
   `tts.py` marks the key exhausted and fails fast with the reset times.
3. **Quota is per Google Cloud project, not per key.** Extra keys from the same
   project don't add quota.
4. **Cloudflare Workers AI** (`@cf/deepgram/aura-2-en`, voice `orion`) works as
   a second provider. Its WAV comes **streamed, with a bogus length in the
   header**: one 7 s clip measured as 44,737 s. `_write_audio` always strips the
   header and rewrites the file. Cloudflare returns `Content-Type: audio/mpeg`
   even though the body is RIFF/WAV, so check the bytes, not the header.
5. **Cloudflare 401/403 "Authentication error"** means the account id doesn't
   match the token, or the token lacks Workers AI permission. (On 2026-10-29
   two of three pairs failed this way. That `.env` was lost on 2026-11-15, so
   there are no keys until the user adds new ones.) Preflight checks this
   for free via `GET /accounts/{id}/ai/models/search`.
6. **Importing Manim turns on httpx INFO logging,** which prints request URLs.
   Cloudflare URLs contain the account id. `tts.py` sets the httpx/httpcore
   loggers to WARNING. Keep that.
7. **Don't mix voices in one video.** Switching provider halfway sounds jarring.
   If a provider dies mid-video, regenerate the whole video with the other one
   (cheap, since segments are short), or stop and ask.

## Tooling / process

8. **Never pipe long commands into `tail`/`head`.** The output only appears at
   exit, so a stall and progress look the same. Use `python -u`, direct output,
   and `timeout`.
9. **Check progress by evidence:** look at the process's elapsed time
   (`ps -o etime= -p PID`) and what has been written (`script.json` gets durations
   as segments finish). A segment normally takes about 7 s.
10. **Environment** (RHEL 7.9, glibc 2.17, no sudo): the env is a conda-forge
    prefix env at `.venv/`. A plain pip venv can't build pycairo here. It was
    created with `CONDA_PKGS_DIRS=./.conda_pkgs`, `XDG_CACHE_HOME=./.cache` and
    `CONDA_REGISTER_ENVS=false`, so nothing is written outside the project
    (conda still touched `~/.conda/environments.txt`'s timestamp). There's no
    LaTeX, so use `Text`, never `MathTex`.

## Local TTS (Kokoro-82M, provider "local")

16. **Kokoro runs on CPU.** The model loads once per run (about 13 s), then
    generates faster than real time: a 5 s line takes about 1.5 s with 16
    threads. No keys and no quota, so it's the fallback that can't run out. The
    GPUs (8x V100) are shared with other users; don't use them for this.
17. **pip on glibc 2.17 builds from source when no compatible wheel exists.**
    spaCy did this, and the install sat for over 10 minutes. Install compiled
    deps from conda-forge first (`conda install -p ./.venv -c conda-forge spacy`),
    then use `pip install --prefer-binary`. Watch for "Building wheel" lines.
18. **espeak-ng isn't on conda-forge.** The pip package `espeakng-loader`
    bundles it, and misaki uses it automatically.
19. **Import numpy before torch.** Otherwise torch loads the system's old
    `/lib64/libstdc++` and numpy fails with `CXXABI_1.3.9 not found`.
    `tts.Local._load` does this.
20. **`spacy-curated-transformers` breaks with conda-forge's srsly 2.5**
    (`'_MsgpackEncoderExtensions' object is not callable`). Kokoro doesn't need
    it, so it was uninstalled. If spaCy is reinstalled, check this again.
21. **Model files go to `HF_HOME=.cache/huggingface` inside the project.** The
    user's `~/.cache/huggingface` belongs to other projects.
22. **Kokoro voices differ in loudness** by about 5 dB, so `Local.request`
    normalizes the peak to -3 dB.

## Manim

11. **Animating part of a component hides the rest.** `self.play(server.box.animate...)`
    puts `box` on the top layer, so it covers the status light and rack lines.
    Animate the whole component: `generate_target()`, modify
    `target.<part>`, then `MoveToTarget(self)`. `Server.set_status` and the
    `screen_color` helper do this. `Indicate`/`Flash` on `.body` (not one
    sub-part) is fine.
12. **Scaling a component scales its label too.** For a bigger icon, use
    `Client(None).scale(1.5)`, then add `label(...)` next to it.
13. **`Text("")` fails.** Use `VGroup()` as an empty placeholder.
14. **`--disable_caching` is passed by `build.py`.** Manim's own cache isn't
    needed (renders are fast), and it can serve stale partial movies.
15. **Verify by looking.** Several bugs (hidden server details, piled-up
    arrowheads, oversized labels) were only caught by pulling frames with
    ffmpeg and viewing them. Always do that before showing the user a preview.

## Rendering

23. **Rendering scenes in parallel works (`xargs -P 8`, one manim process per
    scene), but processes sharing one `--media_dir` race on Manim's text cache**
    (`media/texts/*.svg`). One process reads an SVG while another is still
    writing it: `ParseError: no element found` or `FileNotFoundError`. Re-run
    the failed scenes one at a time afterwards; by then the cache is warm.
    If a scene *still* fails with `ParseError: no element found`, the race left an
    empty SVG in `media/texts/`: `find <video>/media/texts -size 0 -delete`, then re-run.
24. **Don't `self.remove()` something inside a voiceover block before adding its
    replacement.** The block's closing wait renders frames, and the screen is
    briefly empty.
25. **`self.now` (renderer.time) only moves between animations.** An updater
    that reads it stands still during a `play()`. For anything that must follow
    the clock (a playhead), use a `dt` updater and add up the time yourself.
26. **Short arrows lose their tips.** `connect()` caps the tip at 12% of the
    arrow's length, so arrows under about 0.7 units look like plain lines.
    Build those with `Arrow(..., max_tip_length_to_length_ratio=0.4)`.

## Disk / recovery

27. **The home directory has a 50 GB quota** shared with the user's other
    projects. conda fails with `OSError: [Errno 122] Disk quota exceeded` when
    it's full. Check `quota -s` before installing. Freeing space outside the
    project needs the user's OK. `setup_env.sh` deletes `.conda_pkgs` after the
    install (about 1 GB of duplicates).
28. **The project folder vanished once (found 2026-11-15) and nothing was in
    git.** It was rebuilt from Claude Code's session history
    (`~/.claude/projects/*/*.jsonl` plus `~/.claude/file-history/`). The
    recovery kept sources only; `.env`, audio and renders were lost. Suggest
    `git init` and a remote to the user.
29. **Never play `FadeIn(x)` and `Indicate(x)` on the same mobject in one `play()`.**
    Indicate restores x's state from the start of the call (invisible), so x
    vanishes again. Fade it in first, then Indicate in a second `play()`.

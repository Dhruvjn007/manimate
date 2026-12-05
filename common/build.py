"""Render all scenes of a video, join them into one MP4, and write subtitles.

    python -m common.build videos/<topic_slug>            # preview  (-ql, 480p15)
    python -m common.build videos/<topic_slug> --final    # final    (-qh, 1080p60)
    python -m common.build videos/<topic_slug> --jobs 6   # render scenes in parallel

Scene order = order in which scenes first appear in script.json.
Run `python -m common.tts videos/<topic_slug>` first so audio exists.

Reels: if script.json has "format": "reel" (and scenes.py calls T.apply(vertical=True)),
the video is 9:16 (preview 480x854, final 1080x1920 @ 30 fps) and short captions
(a few words at a time) are burned into the MP4. The .srt is written as usual.
"""
import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BIN = Path(sys.executable).parent  # ffmpeg/ffprobe from the project env

# flag, and the quality folders Manim may write to (landscape, vertical)
QUALITY = {
    False: ("-ql", ("480p15", "854p15")),
    True: ("-qh", ("1080p60", "1920p30", "1920p60")),
}


def scene_order(script):
    order = []
    for seg in script["segments"]:
        if seg["scene"] not in order:
            order.append(seg["scene"])
    return order


def manim_cmd(video_dir, scenes, final):
    flag, _ = QUALITY[final]
    return [sys.executable, "-m", "manim", flag, "--disable_caching",
            "--media_dir", str(video_dir / "media"), str(video_dir / "scenes.py"), *scenes]


def render(video_dir, scenes, final, jobs=1):
    if jobs <= 1:
        cmd = manim_cmd(video_dir, scenes, final)
        print("$", " ".join(cmd))
        subprocess.run(cmd, check=True)
        return
    # One manim process per scene. Processes sharing --media_dir can race on
    # Manim's text cache (LESSONS #23), so failed scenes are retried one by one.
    log_dir = video_dir / "output" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    def one(scene):
        with open(log_dir / f"{scene}.log", "w") as log:
            return scene, subprocess.run(manim_cmd(video_dir, [scene], final), stdout=log,
                                         stderr=subprocess.STDOUT).returncode

    print(f"rendering {len(scenes)} scenes, {jobs} at a time (logs: {log_dir})")
    with ThreadPoolExecutor(jobs) as pool:
        failed = [s for s, code in pool.map(one, scenes) if code != 0]
    for scene in failed:
        print(f"retrying {scene}")
        scene, code = one(scene)
        if code != 0:
            raise SystemExit(f"scene {scene} failed, see {log_dir / (scene + '.log')}")


def scene_files(video_dir, scenes, final):
    _, folders = QUALITY[final]
    root = video_dir / "media" / "videos" / "scenes"
    files = []
    for s in scenes:
        found = [root / f / f"{s}.mp4" for f in folders if (root / f / f"{s}.mp4").exists()]
        if not found:
            raise SystemExit(f"no rendered file for scene {s} in {root}/{{{','.join(folders)}}}")
        files.append(max(found, key=lambda p: p.stat().st_mtime))
    return files


def concat(files, out_path):
    lst = out_path.with_suffix(".txt")
    lst.write_text("".join(f"file '{f.resolve()}'\n" for f in files))
    subprocess.run([str(BIN / "ffmpeg"), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", str(lst), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    str(out_path)], check=True)
    lst.unlink()


def probe_length(path):
    out = subprocess.run([str(BIN / "ffprobe"), "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def cue_list(video_dir, script, scenes, files):
    """[(start, end, text)] for every narration segment, in video time."""
    texts = {s["id"]: s["text"] for s in script["segments"]}
    cues, offset = [], 0.0
    for scene, file in zip(scenes, files):
        timing = json.loads((video_dir / "output" / "timings" / f"{scene}.json").read_text())
        for seg in timing["segments"]:
            start = offset + seg["start"]
            cues.append((start, start + seg["duration"], texts[seg["id"]]))
        offset += probe_length(file)  # real file length keeps subtitles aligned
    return cues


def write_srt(cues, out_path):
    out_path.write_text("\n".join(f"{n}\n{srt_time(a)} --> {srt_time(b)}\n{t}\n"
                                  for n, (a, b, t) in enumerate(cues, 1)))


# ---------- burned-in Reel captions ----------

CAPTION_MAX_CHARS = 22   # one line at font size 72 on a 1080 px wide frame
CAPTION_Y = 1330         # px from the top (1080x1920 canvas), below the diagram stage
PUNCT = r"[.,!?;:…]$"


def chunk_words(text, max_chars=CAPTION_MAX_CHARS):
    """Split a line into short caption chunks, breaking early at punctuation."""
    words = text.replace("...", "… ").split()
    chunks, cur = [], []
    for w in words:
        if cur and len(" ".join(cur + [w])) > max_chars:
            chunks.append(" ".join(cur))
            cur = []
        cur.append(w)
        if re.search(PUNCT, w) and len(" ".join(cur)) >= 8:
            chunks.append(" ".join(cur))
            cur = []
    if cur:
        chunks.append(" ".join(cur))
    return chunks


def ass_time(t):
    cs = int(round(t * 100))
    h, cs = divmod(cs, 360_000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02}:{s:02}.{cs:02}"


def write_ass(cues, out_path):
    """Short captions timed across each spoken line (time shared by character count,
    with a little extra for the pause after punctuation)."""
    head = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n"
        "ScaledBorderAndShadow: yes\n\n[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, "
        "Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Reel,Open Sans,72,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,"
        "-1,0,0,0,100,100,0,0,1,6,2,5,40,40,0,1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    events = []
    for start, end, text in cues:
        chunks = chunk_words(text)
        weights = [len(c) + (6 if re.search(PUNCT, c) else 0) for c in chunks]
        t, total = start, sum(weights)
        for c, w in zip(chunks, weights):
            d = (end - start) * w / total
            safe = c.replace("{", "(").replace("}", ")")
            events.append(f"Dialogue: 0,{ass_time(t)},{ass_time(t + d)},Reel,,0,0,0,,"
                          f"{{\\pos(540,{CAPTION_Y})}}{safe}")
            t += d
    out_path.write_text(head + "\n".join(events) + "\n")


def burn(src, ass, out_path, final):
    subprocess.run([str(BIN / "ffmpeg"), "-y", "-loglevel", "error", "-i", str(src),
                    "-vf", f"ass={ass}", "-c:v", "libx264",
                    "-preset", "medium" if final else "veryfast", "-crf", "18" if final else "23",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart",
                    str(out_path)], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video_dir")
    ap.add_argument("--final", action="store_true",
                    help="1080p (60 fps landscape, 30 fps reel) instead of the preview")
    ap.add_argument("--no-render", action="store_true", help="only concat + srt")
    ap.add_argument("--jobs", type=int, default=1, help="render this many scenes in parallel")
    args = ap.parse_args()

    video_dir = Path(args.video_dir).resolve()
    script = json.loads((video_dir / "script.json").read_text())
    scenes = scene_order(script)
    reel = script.get("format") == "reel"

    if not args.no_render:
        render(video_dir, scenes, args.final, args.jobs)

    files = scene_files(video_dir, scenes, args.final)
    out_dir = video_dir / "output"
    out_dir.mkdir(exist_ok=True)
    name = "final" if args.final else "preview"
    mp4 = out_dir / f"{name}.mp4"
    cues = cue_list(video_dir, script, scenes, files)
    write_srt(cues, out_dir / f"{name}.srt")
    if reel:
        raw = out_dir / f"{name}_nocaptions.mp4"
        concat(files, raw)
        ass = out_dir / f"{name}.ass"
        write_ass(cues, ass)
        burn(raw, ass, mp4, args.final)
        raw.unlink()
    else:
        concat(files, mp4)
    print(f"\nVideo:     {mp4}\nSubtitles: {out_dir / (name + '.srt')}")


if __name__ == "__main__":
    main()

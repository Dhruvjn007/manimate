#!/usr/bin/env bash
# Audio + low-res preview of one playlist video, plus a contact sheet for checking layout.
#   bash preview_reel.sh videos/sdp02_client_server [sheet.png]
# Re-render only some scenes: SCENES="Hook Outro" bash preview_reel.sh videos/...
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
export XDG_CACHE_HOME=$PWD/.cache
V=$1; SHEET=${2:-$V/output/sheet.png}
timeout 590 ./.venv/bin/python -u -m common.tts "$V" 2>&1 | grep -E "total|Error|error" || true
if [ -n "${SCENES:-}" ]; then
  mkdir -p "$V/output/logs"
  for s in $SCENES; do
    ./.venv/bin/python -m manim -ql --disable_caching --media_dir "$V/media" "$V/scenes.py" "$s" \
      > "$V/output/logs/$s.log" 2>&1 &
  done
  wait
  # parallel manim runs can race on the text cache (LESSONS #23): retry failures one by one
  for s in $SCENES; do
    if grep -q Traceback "$V/output/logs/$s.log"; then
      echo "retrying $s"
      ./.venv/bin/python -m manim -ql --disable_caching --media_dir "$V/media" "$V/scenes.py" "$s" \
        > "$V/output/logs/$s.log" 2>&1 || { echo "FAILED $s"; exit 1; }
    fi
  done
  ./.venv/bin/python -m common.build "$V" --no-render
else
  ./.venv/bin/python -m common.build "$V" --jobs "${JOBS:-6}"
fi
D=$(./.venv/bin/ffprobe -v error -show_entries format=duration -of csv=p=0 "$V/output/preview.mp4")
./.venv/bin/ffmpeg -loglevel error -y -i "$V/output/preview.mp4" \
  -vf "fps=1/4,scale=200:-1,drawtext=text='%{pts\:hms}':fontcolor=yellow:fontsize=13:x=3:y=3,tile=10x4" \
  -frames:v 1 "$SHEET"
echo "PREVIEW $D s, sheet: $SHEET"

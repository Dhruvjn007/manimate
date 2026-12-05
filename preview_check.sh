#!/usr/bin/env bash
# Preview + layout check for one Reel video.
#   bash preview_check.sh videos/bdpNN_slug [Scene ...] [SHEET_DIR=...]
#   no scenes: full preview (parallel) + auto-retry of failed scenes (clears empty text-cache SVGs)
#   scenes:    re-render only those, sequentially
# Ends with a contact sheet of each scene's last-second frame: $SHEET_DIR/sheet_<slug>.png
cd "$(dirname "$(readlink -f "$0")")"
export XDG_CACHE_HOME=$PWD/.cache
S=${SHEET_DIR:-$PWD/.cache/sheets}; mkdir -p "$S"
V=$1; shift
mkdir -p $V/output/logs
render() { ./.venv/bin/python -m manim -ql --disable_caching --media_dir $V/media $V/scenes.py $1 > $V/output/logs/$1.log 2>&1 || { echo "FAIL $1"; grep -E "Error" $V/output/logs/$1.log | tail -3; }; }
if [ $# -eq 0 ]; then
  timeout 900 bash preview_reel.sh $V $S/tmp_sheet.png 2>&1 | grep -E "PREVIEW|rror" | tail -2
  F=""; for f in $V/output/logs/*.log; do grep -q Traceback $f && F="$F $(basename $f .log)"; done
  if [ -n "$F" ]; then echo "retry:$F"; find $V/media/texts -size 0 -delete 2>/dev/null; for sc in $F; do render $sc; done; fi
else
  for sc in "$@"; do render $sc; done
fi
./.venv/bin/python -m common.build $V --no-render 2>&1 | grep -E "rror" | tail -2
D=$(./.venv/bin/ffprobe -v error -show_entries format=duration -of csv=p=0 $V/output/preview.mp4 2>/dev/null); echo "preview: $D s"
SC=$(grep -oE '^class [A-Za-z0-9_]+\(Reel\)' $V/scenes.py | sed -E 's/class ([A-Za-z0-9_]+).*/\1/' | grep -v Outro)
rm -f $S/k_*.png; i=0
for sc in $SC; do f=$(find $V/media -name "$sc.mp4" | head -1); [ -z "$f" ] && continue
  ./.venv/bin/ffmpeg -loglevel error -y -sseof -1.0 -i $f -frames:v 1 -vf "scale=360:-1,crop=360:480:0:20,drawtext=text='$sc':fontcolor=yellow:fontsize=20:x=5:y=5" $S/k_$(printf %02d $i).png; i=$((i+1)); done
./.venv/bin/ffmpeg -loglevel error -y -i $S/k_%02d.png -vf tile=${i}x1 -frames:v 1 $S/sheet_$(basename $V).png
echo "sheet: $S/sheet_$(basename $V).png"

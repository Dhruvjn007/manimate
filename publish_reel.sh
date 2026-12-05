#!/usr/bin/env bash
# Final-render one playlist video and copy it into "system design playlist/".
#   bash publish_reel.sh videos/sdp01_what_is_system_design "01 - What is system design"
#   OUT="backend dev playlist" bash publish_reel.sh videos/bdp01_type_a_url "01 - ..."  (other folder)
# Renders 1080x1920 @ 30 fps (scenes in parallel), burns captions, copies .mp4 + .srt,
# then deletes the bulky intermediate renders (sources and audio are kept).
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
export XDG_CACHE_HOME=$PWD/.cache
V=$1; NAME=$2; JOBS=${JOBS:-6}
OUT="${OUT:-system design playlist}"   # override: OUT="dsa playlist" bash publish_reel.sh ...
mkdir -p "$OUT"
./.venv/bin/python -m common.build "$V" --final --jobs "$JOBS"
cp "$V/output/final.mp4" "$OUT/$NAME.mp4"
cp "$V/output/final.srt" "$OUT/$NAME.srt"
rm -rf "$V/media"
D=$(./.venv/bin/ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT/$NAME.mp4")
echo "PUBLISHED $NAME ($D s)"

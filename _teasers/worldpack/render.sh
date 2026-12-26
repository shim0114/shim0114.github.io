#!/bin/sh
# Rebuild the village movie and the publication preview. No external video input.
set -eu
cd "$(dirname "$0")"
if [ "$#" -gt 1 ]; then
  echo "Usage: sh render.sh [alex|steve|creeper|enderman]" >&2
  exit 2
fi
export WORLDPACK_HEAD="${1-alex}"
# Validate the selection before compiling or writing any intermediate files.
python3 code/character.py
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-6}"
export OMP_WAIT_POLICY=passive
mkdir -p source
sh code/build_bg.sh
sh code/build.sh
python3 code/film.py track source/track.json
NOHEAD=1 python3 code/film.py film source/nohead.mp4 --crf 15
# Render the occlusion mask separately with the walls present.
NOHEAD=0 python3 code/film.py matte source/matte_memory.mp4
python3 code/plates.py
python3 code/loop.py
python3 code/verify_loop.py
if [ "$WORLDPACK_HEAD" = alex ]; then
  sh export.sh
else
  sh export.sh "video/worldpack_${WORLDPACK_HEAD}_loop.mp4" "video/worldpack_${WORLDPACK_HEAD}.webp"
fi

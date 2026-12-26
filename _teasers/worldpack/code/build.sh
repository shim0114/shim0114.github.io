#!/bin/sh
set -eu
cd "$(dirname "$0")"
cc=${CC:-cc}
"$cc" -O3 -ffast-math -fPIC -shared -fopenmp core4.c walls.c -lm -o walls.so ||
  "$cc" -O3 -ffast-math -fPIC -shared core4.c walls.c -lm -o walls.so

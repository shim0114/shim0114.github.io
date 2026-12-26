#!/bin/sh
# Builds the renderer (needs gcc or clang).  Run once before film.py.
cd "$(dirname "$0")" || exit 1
(cat film4.c; echo; grep -v "^int sizeof_vol" film_post.c) > film4_all.c
CC=${CC:-cc}
for F in "-O3 -march=native -ffast-math -fopenmp" "-O3 -mcpu=native -ffast-math -Xclang -fopenmp -I$(brew --prefix libomp 2>/dev/null)/include -L$(brew --prefix libomp 2>/dev/null)/lib -lomp" "-O3 -ffast-math -fopenmp" "-O3 -ffast-math"; do
  if $CC $F -shared -fPIC core4.c film4_all.c -o core4.so -lm 2>/dev/null; then echo "built with: $F"; exit 0; fi
done
echo "could not build core4.so"; exit 1

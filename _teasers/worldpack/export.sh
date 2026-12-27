#!/bin/sh
# Convert a complete 14-second Alex rendering to the website preview.
set -eu
cd "$(dirname "$0")"
in=${1:-video/worldpack_alex_loop.mp4}
out=${2:-../../assets/img/publication_preview/worldpack_alex.webp}
mkdir -p "$(dirname "$out")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
ffmpeg -hide_banner -loglevel error -threads 4 -i "$in" -an -filter_threads 2 \
  -vf "select='not(mod(n,2))*lt(n,418)+eq(n,419)',setpts=N/(15*TB),scale=960:540:flags=lanczos+accurate_rnd:in_color_matrix=bt709:out_color_matrix=bt601,format=yuv420p" \
  -r 15 -c:v libwebp_anim -lossless 0 -compression_level 5 -quality 76 -loop 0 -y "$tmp/loop.webp"
node code/seam.js "$tmp/loop.webp" "$out"
# On the site, this file comes with a small version for the list and a still picture.
case $out in
*/publication_preview/*) python3 ../previews.py "$out" ;;
esac

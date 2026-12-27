#!/bin/sh
# Convert a complete 14-second Alex rendering to the files of the website: a video in three sizes, and an animated image
# for places where a video may not start by itself.
set -eu
cd "$(dirname "$0")"
in=${1:-video/worldpack_alex_loop.mp4}
out=${2:-../../assets/img/publication_preview/worldpack_alex}
mkdir -p "$(dirname "$out")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
# The camera comes to rest at 2.4 s and sets off again at 12.4 s.
sh ../preview_video.sh "$in" "$out" 14 0 2.4,12.4
ffmpeg -hide_banner -loglevel error -threads 4 -i "$in" -an -filter_threads 2 \
  -vf "select='not(mod(n,2))*lt(n,418)+eq(n,419)',setpts=N/(15*TB),scale=960:540:flags=lanczos+accurate_rnd:in_color_matrix=bt709:out_color_matrix=bt601,format=yuv420p" \
  -r 15 -c:v libwebp_anim -lossless 0 -compression_level 5 -quality 76 -loop 0 -y "$tmp/loop.webp"
node code/seam.js "$tmp/loop.webp" "$out.webp"

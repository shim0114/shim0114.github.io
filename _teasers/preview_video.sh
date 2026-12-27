#!/bin/sh
# Make the videos of a moving teaser (preview_video in the .bib files) from a 16:9 film of at least 1920 x 1080.
#   sh _teasers/preview_video.sh IN OUT [SECONDS] [CRF+] [KEYS]
# writes OUT-300.mp4 (beside the text, where it is 150 px wide: 300 on a dense screen), OUT-1280.mp4 (on phones),
# OUT-1920.mp4 (enlarged by a click) and OUT-poster.webp (the first picture, until a video has loaded).
# A browser shrinks a video coarsely, so each place gets a size close to its own.
# SECONDS: use only the beginning. CRF+: how much harder to compress, for a scene in which everything moves.
# KEYS: moments at which the largest one can start to play at once. A still background flickers there, so name moments that hide it.
set -eu
in=$1
out=$2
seconds=${3:-3600}
harder=${4:-0}
keys=${5:-expr:gte(t,n_forced*5)}
make() {
  ffmpeg -hide_banner -loglevel error -t "$seconds" -i "$in" -an \
    -vf "scale=$1:$2:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:out_color_matrix=bt709,setsar=1,format=yuv420p" \
    -c:v libx264 -preset veryslow -profile:v high -level 4.0 -crf $(($3 + harder)) -force_key_frames "$4" -x264-params "aq-mode=3:keyint=450" \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart -y "$out-$1.mp4"
}
make 300 168 17 0
make 1280 720 24 0
make 1920 1080 25 "$keys"
ffmpeg -hide_banner -loglevel error -i "$in" -frames:v 1 \
  -vf "scale=640:360:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709,format=bgra" -c:v libwebp -quality 80 -y "$out-poster.webp"

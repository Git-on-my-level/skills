#!/bin/sh
# Usage: encode.sh mp4|gif <frames-dir> <fps> <out>
# mp4: H.264, yuv420p, CRF 18, faststart (X, LinkedIn, YouTube).
# gif: two-pass palette with diff stats; good for flat UI animation.
set -eu
kind=$1; dir=$2; fps=$3; out=$4
case "$kind" in
  mp4) ffmpeg -hide_banner -loglevel error -y -framerate "$fps" -i "$dir/f%05d.png" \
         -c:v libx264 -pix_fmt yuv420p -crf 18 -preset slow -movflags +faststart "$out" ;;
  gif) ffmpeg -hide_banner -loglevel error -y -framerate "$fps" -i "$dir/f%05d.png" \
         -vf "split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" \
         -loop 0 "$out" ;;
  *) echo "usage: encode.sh mp4|gif <frames-dir> <fps> <out>" >&2; exit 2 ;;
esac
ls -la "$out"

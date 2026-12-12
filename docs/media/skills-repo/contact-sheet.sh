#!/bin/sh
# Usage: contact-sheet.sh <keys-dir> <out.png> [columns]
# Tiles key-<t>.png frames in time order (key-9_5.png sorts after key-10.png by t).
set -eu
dir=$1; out=$2; cols=${3:-3}
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
i=0
for f in $(ls "$dir"/key-*.png | sed 's/.*key-//; s/\.png$//' | tr '_' '.' | sort -n); do
  src="$dir/key-$(printf %s "$f" | tr '.' '_').png"
  cp "$src" "$tmp/o$(printf %03d $i).png"; i=$((i + 1))
done
rows=$(( (i + cols - 1) / cols ))
ffmpeg -hide_banner -loglevel error -y -i "$tmp/o%03d.png" \
  -vf "scale=640:-1,tile=${cols}x${rows}" -frames:v 1 "$out"
echo "$out ($i frames, ${cols}x${rows})"

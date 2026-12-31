#!/bin/bash
# bash new_reel.sh <folder> [tall|wide|square|portrait]   makes an empty reel folder. Existing files are kept.
set -e
S="$(cd "$(dirname "$0")/.." && pwd)"; D="${1:?Give a folder name}"; mkdir -p "$D"/{photos,voice,img,out}
cp -R "$S/engine" "$D/"; mv "$D/engine/index.html" "$D/index.html"
case "${2:-tall}" in tall) W=1080 H=1920;; wide) W=1920 H=1080;; square) W=1080 H=1080;; portrait) W=1080 H=1350;; *) echo "Shape must be tall, wide, square or portrait"; exit 1;; esac
[ -f "$D/settings.js" ] || echo "window.SIZE={W:$W,H:$H};" > "$D/settings.js"
[ -f "$D/fonts.css" ] || : > "$D/fonts.css"
[ -f "$D/words.js" ] || echo 'window.WORDS={};' > "$D/words.js"
[ -f "$D/script.txt" ] || : > "$D/script.txt"
echo "Ready: $D"

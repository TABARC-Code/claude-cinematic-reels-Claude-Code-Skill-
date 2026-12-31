#!/bin/bash
# bash tests/e2e.sh <outdir>   draft and render a reel in all four shapes. Needs node, playwright, ffmpeg, python3 with Pillow.
set -e
R="$(cd "$(dirname "$0")/.." && pwd)/reel-maker"; O="${1:?Give an output folder}"; mkdir -p "$O"
for shape in tall wide square portrait; do
  d="$O/$shape"; rm -rf "$d"; bash "$R/scripts/new_reel.sh" "$d" $shape >/dev/null
  printf 'You open one tab and then nine more.\nEach one asks for a bit of you.\nBy noon nothing is *finished*.\nExtraordinarily, uncompromisingly, disproportionately so.\nPick one thing and put the rest away.\n' > "$d/script.txt"
  python3 "$R/scripts/draft.py" "$d" >/dev/null
  node "$R/scripts/render.mjs" "$d" info
  node "$R/scripts/render.mjs" "$d" sheet 1.8 13 5 >/dev/null
  echo "$shape ok"
done

#!/bin/bash
# bash build.sh   rebuilds reel-maker.zip from the reel-maker folder
set -e
cd "$(dirname "$0")"; rm -f reel-maker.zip
zip -qrX reel-maker.zip reel-maker -x '*/__pycache__/*' '*.DS_Store'

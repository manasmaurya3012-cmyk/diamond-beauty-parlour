#!/bin/sh
# four viewpoints, two browsers side by side -> one contact sheet
S=${SCRATCH:-/tmp/claude-0/s/123585003516/scratchpad}; cd "$(dirname "$0")"
timeout 170 node play.cjs $S/ga "${1:-z=6;z=60}" 844 390 ${3:-1.5} & timeout 170 node play.cjs $S/gb "${2:-z=205;z=34,x=0}" 844 390 ${3:-1.5} & wait
montage $S/ga0.png $S/ga1.png $S/gb0.png $S/gb1.png -tile 2x -geometry +2+2 $S/p.jpg

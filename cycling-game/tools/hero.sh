#!/bin/sh
# Rebuild the player. usage: SCRATCH=dir PY=python-with-bpy hero.sh [cloth|tex]   cloth: drape the hoodie again first (slow); tex: only repaint; nothing: mesh, hair, bake and paint (about a minute)
S=${SCRATCH:-/tmp/claude-0/s/123585003516/scratchpad}; export SCRATCH="$S"; PY=${PY:-$S/bv/bin/python}; cd "$(dirname "$0")"; set -e
[ "$1" = cloth ] && "$PY" hero_cloth.py
[ "$1" = tex ] || { "$PY" hero.py; cp "$S/hero_raw.glb" ../assets/man.glb; node gltfjson.cjs; }
"$PY" hero_tex.py; sh sizes.sh

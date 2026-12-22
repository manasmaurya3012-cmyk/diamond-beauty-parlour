#!/bin/sh
# compress geometry, then record file sizes for the loading bar
S=${SCRATCH:-/tmp/claude-0/s/123585003516/scratchpad}; cd "$(dirname "$0")/.."
node_modules/.bin/gltf-transform meshopt $S/world_raw.glb assets/world.glb --level high --quantize-position 15 --quantize-normal 8 --quantize-texcoord 14 --quantize-generic 8 2>&1 | grep -v Skipping
for k in bike hands hero; do cp $S/${k}_raw.glb assets/$k.glb; done; mv assets/hero.glb assets/man.glb
node tools/gltfjson.cjs
node -e 'const fs=require("fs"),p="assets/world.json",j=JSON.parse(fs.readFileSync(p));const w=(d,b="")=>fs.readdirSync(d,{withFileTypes:true}).forEach(e=>e.isDirectory()?w(d+"/"+e.name,b+e.name+"/"):j.sizes[b+e.name]=fs.statSync(d+"/"+e.name).size);j.sizes={};w("assets");fs.writeFileSync(p,JSON.stringify(j))'
du -sh assets; ls -la assets | awk '{print $5,$9}' | sort -n | tail -9

#!/bin/sh
# write the file sizes the loading bar needs into assets/world.json. Run after any change in assets/
cd "$(dirname "$0")/.."
node -e 'const fs=require("fs"),p="assets/world.json",j=JSON.parse(fs.readFileSync(p));const w=(d,b="")=>fs.readdirSync(d,{withFileTypes:true}).forEach(e=>e.isDirectory()?w(d+"/"+e.name,b+e.name+"/"):j.sizes[b+e.name]=fs.statSync(d+"/"+e.name).size);j.sizes={};w("assets");fs.writeFileSync(p,JSON.stringify(j))'

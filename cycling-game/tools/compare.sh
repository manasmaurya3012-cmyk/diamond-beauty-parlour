#!/bin/sh
# the three landmark photos next to the game, same lens. usage: compare.sh "tower wedge arch"   (photos: $PHOTOS/{tower,wedge,arch}.jpg)
S=${SCRATCH:-/tmp/claude-0/s/123585003516/scratchpad}; cd "$(dirname "$0")"; F='g.S.fov=46.7;document.getElementById("hud").style.opacity=.0;'
RIDE='const r=(x,y,yaw,v)=>{g.go(x,y,yaw);const b=g.bike;b.x=x;b.z=-y;b.yaw=yaw;b.idle();g.me.x=x-.9;g.me.z=-y;g.advance(.1);g.act();b.v=v;b.y=g.world.height(x,-y);b.ox=undefined;g.keys.pedal=1;g.advance(.6,20);};'
tower="${F}g.places[5][1]();g.fly.el=.02;g.fly.yaw=0;g.S.fov=52.7"; wedge="${F}${RIDE}r(0,366,0,7)"; arch="${F}${RIDE}r(1.8,-112,0,7)"
for k in ${1:-tower wedge arch}; do eval "c=\$$k"; timeout 80 node see.cjs $S/c_$k "$c" 1216 672 1 & done; wait
for k in ${1:-tower wedge arch}; do montage ${PHOTOS:-$S/photos}/$k.jpg $S/c_${k}0.png -tile 2x -geometry 960x+2+2 $S/cmp_$k.jpg; done

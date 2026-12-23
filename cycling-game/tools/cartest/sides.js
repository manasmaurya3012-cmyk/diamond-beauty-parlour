const out=[]; const go=()=>{let n=0,mx=0,far=0;while(g.mode==='mount'&&n<900){const x=g.me.x,z=g.me.z;g.step(1/30);n++;const d=Math.hypot(g.me.x-x,g.me.z-z);mx=Math.max(mx,d*30)}return [g.mode,+(n/30).toFixed(1),+mx.toFixed(1)]};
const from=(l,f)=>{const s=Math.sin(C.yaw),k=Math.cos(C.yaw);g.go(C.x-k*l-s*f,-(C.z+s*l-k*f),C.yaw+1);g.bike.x+=9;g.bike.z+=14;for(let i=0;i<8;i++)g.step(1/30)};

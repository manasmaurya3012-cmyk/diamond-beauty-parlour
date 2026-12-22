// Play-test: phone-sized landscape screen, real touch input, screenshots. usage: node play.cjs outPrefix "z=..,x=..,v=..,w=..;..." [w h scale]
const { chromium } = require('playwright');
(async () => {
  const [, , out, spots, W = 844, H = 390, K = 2] = process.argv; const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await (await b.newContext({ viewport: { width: +W, height: +H }, deviceScaleFactor: +K, hasTouch: true, isMobile: true })).newPage(); p.setDefaultTimeout(150000);
  p.on('console', (m) => { if (['error', 'warning'].includes(m.type()) && !/GPU stall|fallback/.test(m.text())) console.log(m.type(), m.text().slice(0, 700)); }); p.on('pageerror', (e) => console.log('PAGEERR', e.message));
  const t0 = Date.now(); await p.goto(`http://127.0.0.1:8123/index.html?dev&scale=${K}`); await p.waitForFunction(() => window.game?.bike && document.getElementById('start').hidden || document.getElementById('err').textContent, null, { polling: 300 }); const err = await p.textContent('#err'); console.log('loaded', Date.now() - t0, 'ms', err);
  if (!err) { let i = 0; for (const s of spots.split(';')) { const o = Object.fromEntries(s.split(',').map((x) => x.split('=')).map(([k, v]) => [k, +v]));
    const st = await p.evaluate((o) => { const g = window.game, k = g.bike; k.z = -(o.z || 0); k.x = o.x ?? .7; k.v = o.v ?? 5.8; k.yaw = o.yaw || 0; k.ox = undefined; k.y = g.world.height(k.x, k.z); g.keys.pedal = o.v === 0 || o.b ? 0 : 1; g.keys.brake = o.b ? 1 : 0; g.keys.right = o.r ? 1 : 0; g.keys.wheelie = o.w ? 1 : 0; document.getElementById('hud').hidden = !!o.clean; g.keys.left = o.l ? 1 : 0; for (const q in o) if (q in g.S) g.S[q] = o[q]; g.apply(); const z = k.z; g.advance(o.t ?? (o.w ? 1.2 : .5), 20); g.keys.wheelie = g.keys.left = g.keys.right = g.keys.brake = 0; return { tris: g.stats.tris, calls: g.stats.calls, z: k.z.toFixed(1), v: k.v.toFixed(1) }; }, o);
    await p.screenshot({ path: `${out}${i++}.png` }); console.log(JSON.stringify(st)); } }
  await b.close();
})();

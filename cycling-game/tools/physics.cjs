// Soak test of the motion code: a careless robot rides around while every frame is checked for overlaps; then handling figures. usage: node physics.cjs [simulated seconds] [seed]
const { chromium } = require('playwright'); const [, , SEC = 600, SEED = 1] = process.argv;
(async () => { const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); const p = await (await b.newContext({ viewport: { width: 420, height: 200 } })).newPage(); p.setDefaultTimeout(120000); p.on('pageerror', (e) => console.log('PAGEERR', e.message)); p.on('console', (m) => m.type() === 'error' && console.log(m.text().slice(0, 300)));
  await p.goto('http://127.0.0.1:8123/index.html?dev&scale=.3'); await p.waitForFunction(() => window.game?.crowd && document.getElementById('start').hidden || document.getElementById('err').textContent, null, { polling: 300 }); console.log(await p.textContent('#err'));
  const r = await p.evaluate(([SEC, SEED]) => {
    const g = window.game, k = g.bike, W = g.world, K = g.keys, dt = 1 / 30, out = {}; const clear = () => { for (const q in K) K[q] = 0; }; let r = SEED * 7919 + 1; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647;
    const run = (sec, f) => { for (let i = 0; i < sec / dt; i++) { g.step(dt); if (f?.(i * dt)) return i * dt; } return null; };
    const at = (x, z, yaw, v = 0) => { clear(); k.reset(); Object.assign(k, { x, z, yaw, v }); k.ox = undefined; };
    // ---- figures on the open road
    const people = W.bodies.filter((q) => q.kind === 'person'); people.forEach((q) => { q.ghost = true; });
    at(0, -20, 0); K.pedal = 1; out.zeroTo5 = run(20, () => k.v > 5); out.top = (run(12), k.v.toFixed(2)); let z = k.z; K.pedal = 0; K.brake = 1; run(6, () => k.v <= 0); out.brakeDist = (z - k.z).toFixed(1); z = k.z; run(3); out.reverse = `${(k.z - z).toFixed(2)} m back in 3 s, v ${k.v.toFixed(2)}`; K.brake = 0; run(2); out.afterRelease = k.v.toFixed(2);
    at(0, -152, 0, 3); K.pedal = 1; K.left = 1; const h0 = k.yaw; let mn = 9, mx = -9; const tt = run(9, () => { mn = Math.min(mn, k.x); mx = Math.max(mx, k.x); return k.yaw - h0 > Math.PI; }); out.uturn = `${tt?.toFixed(1)} s, width ${(mx - mn).toFixed(1)} m`;
    at(0, -20, 0, 5.5); K.pedal = 1; K.right = 1; run(.5); K.right = 0; let ln = 0; run(3, () => { ln = Math.min(ln, k.ln); }); out.tap = `yaw ${k.yaw.toFixed(3)} x ${k.x.toFixed(2)} lean ${ln.toFixed(2)}`;
    at(0, -20, 0, 4); K.pedal = 1; K.wheelie = 1; const up = run(3, () => k.w > .3); let lo = 9, hi = 0; run(4, () => { lo = Math.min(lo, k.w); hi = Math.max(hi, k.w); }); K.wheelie = 0; const dn = run(3, () => k.w === 0); out.wheelie = `up ${up?.toFixed(2)} s, holds ${lo.toFixed(2)}-${hi.toFixed(2)}, down ${dn?.toFixed(2)} s`;
    // ---- head on into a parked car, wall, tree, person
    const car = W.cars[25]; at(car.x, car.z + 14, 0); K.pedal = 1; let worst = 9; run(8, () => { worst = Math.min(worst, k.z - car.z); }); out.car = `front stops ${(worst - car.hz - 1.27).toFixed(2)} m from the car`;
    at(4.9, -38, -Math.PI / 2, 5); K.pedal = 1; run(5); out.wall = `x ${k.x.toFixed(2)}`;
    people.forEach((q) => { q.ghost = false; });
    // ---- soak
    const bad = {}, note = (n, d) => { bad[n] = Math.max(bad[n] || 0, +d.toFixed(3)); (bad.count ||= {})[n] = (bad.count[n] || 0) + 1; }; let px = 0, pz = 0, far = 0, stuck = 0; at(.7, 0, 0); px = k.x; pz = k.z; let next = 0, dist = 0, hits = {};
    const t0 = performance.now();
    for (let i = 0; i < SEC / dt; i++) {
      if (i * dt > next) { next = i * dt + .4 + rnd() * 2; clear(); K.pedal = rnd() < .75 ? 1 : 0; K.brake = !K.pedal && rnd() < .7 ? 1 : 0; const a = rnd(); K.left = a < .33 ? 1 : 0; K.right = a > .67 ? 1 : 0; K.wheelie = rnd() < .15 ? 1 : 0; if (rnd() < .08) { do at(rnd() * 13 - 6.5, -rnd() * 290, rnd() * 6.28); while (!W.free(k, k.shape)); } if (rnd() < .02) k.x = k.ox ?? k.x; px = k.x; pz = k.z; }
      const d = rnd() < .1 ? .05 : dt; g.step(d); const s = Math.sin(k.yaw), c = Math.cos(k.yaw); dist += Math.hypot(k.x - px, k.z - pz); const jump = Math.hypot(k.x - px, k.z - pz) - Math.abs(k.v) * d; if (jump > .35) note('jump', jump); px = k.x; pz = k.z;
      for (const [f, side, rad] of k.shape) { const h = W.hit(k.x - s * f, k.z - c * f, rad, k); if (h) { hits[h.s.kind] = 1; if (h.g < -.02) note('bike in ' + h.s.kind, -h.g); } }
      if (Math.abs(k.x) > 14 || k.z > 22 || k.z < -327) note('outside', 1); if (!isFinite(k.x + k.z + k.yaw + k.v)) note('nan', 1);
      if (i % 5 === 0) for (const q of people) { const h = W.hit(q.x, q.z, .25, q, (o) => o !== k); if (h && h.g < -.07) { note('person in ' + h.s.kind, -h.g); if (-h.g > .1) (out.where ||= []).length < 12 && out.where.push([h.s.kind, q.x.toFixed(2), q.z.toFixed(1), h.g.toFixed(2), q.still, q.d.toFixed(0), q.pair, q.side, h.s.side, h.s.pair, h.s === q.mate].join(' ')); } }
    }
    out.soak = `${SEC} s, ${dist.toFixed(0)} m ridden, ${((performance.now() - t0) / (SEC / dt)).toFixed(2)} ms a step`; out.bad = bad; clear(); return out;
  }, [+SEC, +SEED]); console.log(JSON.stringify(r, null, 1)); await b.close(); })();

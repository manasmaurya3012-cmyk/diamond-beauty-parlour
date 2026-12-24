// Ways over the big map: walks down the pier, a dock, the beach, into a sea wall and into the rail of a bridge. usage: node world.cjs
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await (await b.newContext({ viewport: { width: 320, height: 180 } })).newPage(); p.setDefaultTimeout(110000); p.on('pageerror', (e) => console.log('PAGEERR', e.message, e.stack.split('\n').slice(1, 3).join(' ')));
  await p.goto('http://127.0.0.1:8123/index.html?dev&scale=.3'); await p.waitForFunction(() => document.getElementById('start').hidden || document.getElementById('err').textContent, null, { polling: 300 });
  const R = await p.evaluate(() => { const g = window.game, k = g.keys, out = {}; g.S.cars = 0; g.S.people = 0;
    const walk = (x, y, yaw, sec) => { g.go(x, y, yaw); g.me.cy = yaw; g.stick.y = -1; let low = 9; for (let i = 0; i < sec * 30; i++) { g.step(1 / 30); low = Math.min(low, g.me.y); } g.stick.y = 0; return { x: +g.me.x.toFixed(1), y: +(-g.me.z).toFixed(1), h: +g.me.y.toFixed(2), low: +low.toFixed(2) }; };
    const E = Math.PI / 2; out.pier = walk(-1120, 700, E, 12); out.dock = walk(-268, -1845, E, 10); out.beach = walk(-1112, 800, E, 25); out.wall = walk(-598, -20, E, 12); out.bridgeRail = walk(400, -398, Math.PI, 4); out.port = walk(398, -1350, E, 8); out.light = walk(150, -1500, 0, 8); return out; });
  for (const n in R) console.log(n, JSON.stringify(R[n])); await b.close(); })();

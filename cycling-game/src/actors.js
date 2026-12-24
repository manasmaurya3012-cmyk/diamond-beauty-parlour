// People who do more than walk past: fighters, police officers and everybody in a story. A few full figures with their own body, health and will.
// They start as somebody from the crowd (see People.take, Crowd.take), so whoever you bump into is whoever answers.
import { ashore } from './land.js';
import * as THREE from 'three';
import { bake } from './materials.js';
import { makeSkinned, gait } from './peds.js';
import { Build } from './build.js';
import { ease, wrap } from './physics.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, R = Math.random, hump = (x) => Math.sin(Math.PI * clamp(x)), ONE = [[0, 0, .25]];
const HUE = [0xffffff, 0xc9d0dc, 0xe0c9b4], NAMES = ['L', 'R'];
// directions of upper arm and forearm (or thigh and shin) in the space of the chest (or hips): x to the figure's left, y up, z ahead. Written for the left side, mirrored for the right
const POSE = {
  guard: { armL: [[.30, -.80, .55], [-.30, .80, .55]], armR: [[.35, -.85, .35], [-.35, .85, .40]], pitch: .10, head: -.06, sink: .05 },
  block: { armL: [[.20, -.35, .85], [-.35, .90, .25]], armR: [[.20, -.40, .80], [-.35, .92, .20]], pitch: .22, head: .22, sink: .10 },
  hold: { armL: [[.10, -.35, .92], [-.12, .10, .98]], armR: [[.10, -.40, .90], [-.12, .15, .98]], pitch: .16, head: 0, sink: .04 },
  up: { armL: [[.85, .15, .10], [.05, 1, .10]], armR: [[.85, .15, .10], [.05, 1, .10]], pitch: 0, head: 0, sink: 0 },
  phone: { armR: [[.35, -.80, .40], [-.45, .85, .05]], pitch: .02, head: .1, sink: 0 }, wave: { armR: [[.75, .55, .1], [.05, 1, .15]], pitch: 0, head: -.05, sink: 0 }, point: { armR: [[.05, -.05, 1], [0, 0, 1]], pitch: .03, head: 0, sink: 0 },
  sit: { armL: [[.12, -.92, .30], [-.10, -.25, .95]], armR: [[.12, -.92, .30], [-.10, -.25, .95]], legL: [[.10, -.12, 1], [.02, -1, .02]], legR: [[.10, -.12, 1], [.02, -1, .02]], pitch: .04, head: 0, sink: 0 }, hurt: { armL: [[.25, -.90, .20], [-.65, .10, .55]], armR: [[.25, -.90, .20], [-.65, .15, .55]], pitch: .42, head: .25, sink: .08 },
};
let QA = new THREE.Quaternion(), QB = new THREE.Quaternion(), E = new THREE.Euler(), T1 = V();
export class Actors {
  constructor(scene, nodes, texs, world, blob, kit) {
    Object.assign(this, { scene, nodes, texs, world, blob, kit }); this.list = []; this.free = nodes.map(() => []); this.freeCop = []; this.trail = []; this.hits = [];
    this.mats = texs.map((t) => HUE.map((c) => bake(new THREE.MeshStandardMaterial({ map: t, color: c, roughness: .82, alphaTest: .45, side: THREE.DoubleSide }), 'dyn', { sky: false, tint: false, key: 'ped' })));
    // the officers' cloth is dyed dark blue in the shader, faces and hands keep their colour
    this.copMat = bake(new THREE.MeshStandardMaterial({ map: texs[0], roughness: .8, alphaTest: .45, side: THREE.DoubleSide }), 'dyn', { sky: false, tint: false, key: 'cop', albedo: 'diffuseColor.rgb = mix(vec3(.026, .036, .080) + diffuseColor.rgb*vec3(.10, .12, .22), diffuseColor.rgb, smoothstep(.004, .05, diffuseColor.r - diffuseColor.b));' });
  }
  rig(k, cop) {
    const pool = cop ? this.freeCop : this.free[k]; if (pool.length) return pool.pop(); const node = this.nodes[k], { mesh, bones: b } = makeSkinned(node, cop ? this.copMat : this.mats[k][0]); mesh.receiveShadow = false; mesh.castShadow = true; mesh.rotation.order = 'YXZ'; mesh.layers.enable(1); this.scene.add(mesh);
    const j = node.userData.joints, sub = (a, c) => V(...j[a]).sub(V(...j[c])).normalize(), rest = {}; for (const s of NAMES) { rest['uarm' + s] = sub('farm' + s, 'uarm' + s); rest['thigh' + s] = sub('shin' + s, 'thigh' + s); rest['shin' + s] = sub('foot' + s, 'shin' + s); rest['farm' + s] = this.fore(mesh.geometry, node.userData.rig.findIndex((r) => r[0] === 'farm' + s), V(...j['farm' + s])); }
    if (cop) { this.gear(b, j); mesh.traverse((o) => o.layers.enable(1)); } return { mesh, b, rest, k, cop };
  }
  // where the forearm points: from the elbow to the middle of everything that hangs on it, hands included
  fore(g, bone, at) { const p = g.attributes.position, J = g.attributes.skinIndex, W = g.attributes.skinWeight, c = V(); let n = 0; for (let i = 0; i < p.count; i++) for (let q = 0; q < 4; q++) if (J.getComponent(i, q) === bone && W.getComponent(i, q) > .6) { c.x += p.getX(i); c.y += p.getY(i); c.z += p.getZ(i); n++; } return n ? c.divideScalar(n).sub(at).normalize() : V(0, -1, 0); }
  gear(b, j) {
    const navy = [.020, .028, .065], cap = new Build(), h = j.head; cap.push(0, .175, .012, 0, -.06, 0, [.92, 1, 1.10]); cap.col([.010, .012, .020], .5).lathe([[.106, -.02], [.108, .022]], 18); cap.col(navy, .85).lathe([[.107, .020], [.135, .060], [.130, .078], [.09, .092], [.001, .096]], 18); cap.col([.008, .008, .010], .22); const P = [0, 1].map((o) => { const a = []; for (let i = 0; i <= 8; i++) { const q = (i / 8 - .5) * 2.1; a.push([Math.sin(q) * (.106 + o * .004), -.012 - o * .022, Math.cos(q) * (.104 + o * .060 * Math.cos(q * .75))]); } return a; }); cap.loft(P, { closed: false }).loft(P, { closed: false, flip: 1 }); cap.col([.62, .44, .12], .3, 1).push(0, .042, .122, 0, .3, 0, [1, 1, .4]).ball(0, 0, 0, .017, 8).pop(); cap.pop(); b.head.add(cap.mesh(this.kit));
    const belt = new Build(); belt.push(0, .065, -.012, 0, 0, 0, [1.0, 1, .80]).col([.010, .010, .012], .45).lathe([[.176, -.022], [.180, 0], [.176, .024]], 20).pop(); belt.col([.55, .56, .58], .3, 1).box(-.022, .047, .126, .022, .083, .134); belt.col([.012, .012, .014], .5).box(.150, -.03, -.05, .185, .08, .02, .01).box(-.185, -.05, -.02, -.150, .085, .05, .01).box(.07, .02, -.158, .13, .09, -.135, .008); b.hips.add(belt.mesh(this.kit));
    const c = j.chest, bd = new Build(); bd.col([.72, .52, .16], .3, 1).push(.085, 1.285 - c[1], .118 - c[2], .45, 0, 0, [1, 1.25, .35]).ball(0, 0, 0, .022, 8).pop(); b.chest.add(bd.mesh(this.kit)); void h;
  }
  // o: { k, x, z, y, yaw, hue, sc, role, hp, st }
  add(o) {
    if (!(o.y < -3)) { const [x, y] = ashore('person', o.x, -o.z); if (x !== o.x || y !== -o.z) o = { ...o, x, z: -y, y: undefined }; }
    const cop = o.role === 'cop', r = this.rig(cop ? 0 : o.k, cop); if (!cop) r.mesh.material = this.mats[o.k][o.hue < .33 ? 0 : o.hue < .66 ? 1 : 2]; const a = { kind: 'person', actor: true, r: .25, rig: r, b: r.b, mesh: r.mesh, x: o.x, z: o.z, y: o.y ?? this.world.height(o.x, o.z), yaw: o.yaw || 0, hue: o.hue || 0, sc: o.sc || 1, role: o.role || 'civ', hp: o.hp || 50, max: o.hp || 50, st: o.st || 'stand', t: 0, ph: R() * 6, id: R() * 50, v: 0, vx: 0, vz: 0, kx: 0, kz: 0, tilt: 0, w: 0, cool: 1 + R(), act: null, flash: 0, show: 0, pace: o.pace || 1, dmg: o.dmg || 7, home: [o.x, o.z], seen: 0 };
    r.mesh.scale.setScalar(a.sc); r.mesh.visible = true; a.shove = (m, v, c) => this.nudge(a, m, v, c); this.world.add(a); this.list.push(a); this.blendIn(a); return a;
  }
  drop(a) { if (a.gone) return; a.gone = true; a.toolOff?.(); this.world.remove(a); a.mesh.visible = false; (a.rig.cop ? this.freeCop : this.free[a.rig.k]).push(a.rig); this.list.splice(this.list.indexOf(a), 1); }
  clear() { for (const a of this.list.slice()) this.drop(a); }
  nudge(a, m, v, c) { if (m.type === 'car' || m.K || m.cad !== undefined || m.kind2) { if (v > 4.5) { this.knock(a, -c.nx, -c.nz, v, 'car'); this.onRam?.(a, v); return; } } a.kx -= c.nx * Math.min(1.6, .4 + v * .4); a.kz -= c.nz * Math.min(1.6, .4 + v * .4); }
  // a blow lands. (dx, dz): the way it pushes. returns what became of it
  hurt(a, d, dx, dz, by) {
    if (a.st === 'down' || a.st === 'rise') return 'down'; a.show = 6; if (a.guard > .6 && by !== 'kick') { a.kx += dx * .8; a.kz += dz * .8; a.hp -= d * .15; a.act = null; a.cool = Math.min(a.cool, .35); return 'block'; }
    a.hp -= d; a.flash = 1; a.kx += dx * (by === 'kick' ? 3.4 : 1.5); a.kz += dz * (by === 'kick' ? 3.4 : 1.5); a.hit = .36; a.hs = R() < .5 ? -1 : 1; a.act = null; a.cool = .45 + R() * .5; a.yaw = Math.atan2(-dx, -dz); if (a.hp <= 0) { this.knock(a, dx, dz, 2.6, by); return 'out'; } return 'hit';
  }
  knock(a, dx, dz, v, by) { if (a.st === 'down') return; const l = Math.hypot(dx, dz) || 1; a.st = 'down'; a.t = 0; a.act = null; a.guard = 0; a.yaw = Math.atan2(-dx, -dz); a.kx = dx / l * Math.min(7, v * .8); a.kz = dz / l * Math.min(7, v * .8); a.vy = Math.min(4, v * .35); a.lift = .01; if (by === 'car') a.hp = Math.min(a.hp, a.max * .35); a.long = by === 'car' ? 5 : a.role === 'cop' ? 9 : 11; a.show = 3; }
  // walls between two points? People and small cars do not hide anybody
  sees(ax, az, bx, bz, y, max = 1e9) { const dx = bx - ax, dz = bz - az, l = Math.hypot(dx, dz); if (l > max) return false; if (l < .5) return true; const q = this.world.qy, W = this.world; W.qy = y; let d = .3, ok = true; while (d < l) { const g = W.room(ax + dx / l * d, az + dz / l * d, 6, null, BLIND); if (g < .02) { ok = false; break; } d += Math.max(.35, g); } W.qy = q; return ok; }
  // where to walk to reach (x, z): straight if the way is free, else along the player's own footsteps
  way(a, tx, tz) { if ((a.look = (a.look || 0) - 1) > 0 && a.goal) return a.goal; a.look = 8 + (R() * 6 | 0); if (this.sees(a.x, a.z, tx, tz, a.y + .3, 60)) return (a.goal = [tx, tz, true]); for (let i = this.trail.length - 1; i >= 0; i--) { const q = this.trail[i]; if (Math.abs(q[2] - a.y) < 2.4 && this.sees(a.x, a.z, q[0], q[1], a.y + .3, 50)) return (a.goal = [q[0], q[1], false]); } return (a.goal = [tx, tz, false]); }
  crumb(x, z, y) { const T = this.trail, l = T[T.length - 1]; if (!l || Math.hypot(l[0] - x, l[1] - z) > 2.2) { T.push([x, z, y]); if (T.length > 70) T.shift(); } }
  // turns and walks towards a direction, stepping round what is in the way
  walk(a, dx, dz, v, dt, face) {
    const l = Math.hypot(dx, dz) || 1; let h = Math.atan2(dx, dz); if (v > .2) { const y = a.y, free = (q) => !this.world.hit(a.x + Math.sin(q) * (.5 + v * .12), a.z + Math.cos(q) * (.5 + v * .12), .3, a, (s) => s !== this.me) && this.world.height(a.x + Math.sin(q) * .7, a.z + Math.cos(q) * .7, y) > y - .8; if (a.dt2 > 0) { a.dt2 -= dt; h += a.turn; } if (!free(h)) { let ok = null; for (const o of [.5, -.5, 1, -1, 1.5, -1.5, 2.1, -2.1]) { const s = o * (a.side || 1); if (free(h + s)) { ok = s; break; } } if (ok !== null) { h += ok; a.turn = ok; a.dt2 = .25; a.side = Math.sign(ok) * (a.side || 1) > 0 ? a.side || 1 : -(a.side || 1); } else v *= .3; } } void l;
    const f = face ?? h; a.yaw += wrap(f - a.yaw) * Math.min(1, dt * 7); a.vx = ease(a.vx, Math.sin(h) * v, 7, dt); a.vz = ease(a.vz, Math.cos(h) * v, 7, dt);
  }
  // me: the player's body, T: { fight: the player can be fought, hurt(d, a, kind), v }
  update(dt, me, cam, T) {
    this.me = me; const cx = cam.position.x, cz = cam.position.z; let turn = 0; for (const a of this.list) if (a.st === 'fight' && a.act) turn++;
    for (const a of this.list.slice()) {
      a.t += dt; a.cool -= dt; a.show = Math.max(0, a.show - dt); a.flash = Math.max(0, a.flash - dt * 4); const dx = me.x - a.x, dz = me.z - a.z, d = Math.hypot(dx, dz), far = Math.hypot(a.x - cx, a.z - cz); a.d = d; let guard = 0; a.pose = null; const x0 = a.x, z0 = a.z;
      if (a.st === 'down') { this.lie(a, dt); }
      else if (a.st === 'rise') { a.vx = a.vz = 0; if (a.t > 1.25) { a.t = 0; a.st = a.after || (a.role === 'cop' ? 'fight' : a.role === 'npc' ? 'stand' : 'flee'); a.after = null; } }
      else if (a.st === 'fight') {
        const reach = 1.05, busy = me.down || !T.fight; if (d > (a.role === 'cop' ? 80 : 26) || T.gone && a.role !== 'cop') { a.st = a.role === 'npc' ? 'stand' : 'leave'; a.t = 0; }
        else if (busy && a.role !== 'cop') { a.pose = 'guard'; this.walk(a, dx, dz, 0, dt, Math.atan2(dx, dz)); if (a.t > 6) a.st = 'leave'; }
        else if (a.act) { const q = a.act; q.t += dt; this.walk(a, dx, dz, q.t < q.hit && d > .95 ? 1.2 : 0, dt, Math.atan2(dx, dz)); if (!q.done && q.t >= q.hit) { q.done = true; if (d < 1.45 && Math.abs((me.y || 0) - a.y) < 1) T.hurt(q.k === 'kick' ? a.dmg * 1.4 : a.dmg, a, q.k); else this.whiff = true; } if (q.t > q.T) { a.act = null; a.cool = (a.role === 'cop' ? .9 : 1.0) + R() * 1.1; } }
        else {
          const g = d > 2 ? this.way(a, me.x, me.z) : [me.x, me.z, true], ring = turn >= 2 ? 2.3 : reach; let v = 0; if (d > ring + .15) v = d > 3.2 ? (a.role === 'cop' ? 4.3 : 3.6) * a.pace : 1.5; else if (d < ring - .35) v = -.8; const s = v === 0 && a.cool > .2 ? (a.side ||= R() < .5 ? -1 : 1) * .55 : 0;
          if (v > 0) this.walk(a, g[0] - a.x, g[1] - a.z, v, dt, d < 3 ? Math.atan2(dx, dz) : undefined); else if (v < 0) this.walk(a, -dx, -dz, -v, dt, Math.atan2(dx, dz)); else this.walk(a, dz * s, -dx * s, Math.abs(s), dt, Math.atan2(dx, dz)); if (d < 3) a.pose = 'guard'; guard = d < 2 && T.swing && a.brave > .5 && a.cool > .1 ? 1 : 0;
          if (!(a.hit > 0) && d < reach + .35 && a.cool <= 0 && turn < 2 && Math.abs((me.y || 0) - a.y) < 1) { const k = R() < .24 ? 'kick' : R() < .5 ? 'jab' : 'cross'; a.act = { k, t: 0, hit: k === 'kick' ? .42 : .30, T: k === 'kick' ? .85 : .58, s: k === 'jab' ? 'L' : 'R' }; turn++; }
        } if (a.hp < a.max * .25 && a.role === 'civ' && a.brave < .8) { a.st = 'flee'; a.t = 0; }
      }
      else if (a.st === 'flee') { const l = d || 1; this.walk(a, -dx / l + Math.sin(a.id) * .3, -dz / l + Math.cos(a.id) * .3, 4.2 * a.pace, dt); if (a.t > 14 && d > 24) a.st = 'leave'; }
      else if (a.st === 'leave') { const q = a.id * 1.7; this.walk(a, Math.sin(q), Math.cos(q), 1.25, dt); if (a.stuck > 1.5) { a.id += 1.1; a.stuck = 0; } }
      else if (a.st === 'go') { const g = a.to, ex = g[0] - a.x, ez = g[1] - a.z, e = Math.hypot(ex, ez); if (e < (g[3] || .5)) { a.st = a.then || 'stand'; a.t = 0; a.then = null; a.arrived = true; } else { const w = this.way(a, g[0], g[1]); this.walk(a, w[0] - a.x, w[1] - a.z, g[2] || 1.4, dt); } }
      else if (a.st === 'follow') { const v = d > 9 ? 4.4 : d > 3.2 ? 2.4 : d > 1.7 ? 1.1 : 0; const g = v ? this.way(a, me.x, me.z) : [me.x, me.z]; this.walk(a, g[0] - a.x, g[1] - a.z, v, dt, v ? undefined : Math.atan2(dx, dz)); }
      else if (a.st === 'chase') { const run = d > 1.15, g = this.way(a, a.last ? a.last[0] : me.x, a.last ? a.last[1] : me.z), e = Math.hypot(g[0] - a.x, g[1] - a.z); this.walk(a, g[0] - a.x, g[1] - a.z, run && e > .9 ? (d > 5 ? 4.6 : 3.2) * a.pace : 0, dt, d < 4 ? Math.atan2(dx, dz) : undefined); if (d < 2.4) a.pose = 'hold'; }
      else if (a.st === 'beat') { const q = a.loop.at(a.lp, a.s); a.s += a.dir * 1.15 * dt; const gx = q[0] - a.x, gz = -q[1] - a.z, e = Math.hypot(gx, gz); if (e > 2.5) a.s -= a.dir * 1.15 * dt; this.walk(a, gx, gz, Math.min(1.5, e * 2), dt); }
      else if (a.st === 'sit' || a.st === 'ride') { a.pose = a.st === 'sit' ? 'sit' : a.want || null; a.vx = a.vz = 0; }
      else { a.pose = a.want || null; this.walk(a, 0, 1, 0, dt, a.face !== undefined ? a.face : a.role === 'npc' && d < 6 ? Math.atan2(dx, dz) : a.yaw); }
      if (a.hit > 0) { a.hit -= dt; if (a.st === 'fight') { a.vx *= .5; a.vz *= .5; } }
      a.guard = ease(a.guard || 0, guard, 10, dt); if (guard) a.pose = 'block';
      if (a.st !== 'down') { const q = Math.exp(-dt * 6); a.kx *= q; a.kz *= q; } if (a.st !== 'sit' && a.st !== 'ride') this.step(a, dt); const mv = Math.min(5.5, Math.hypot(a.x - x0, a.z - z0) / dt); a.stuck = mv < .3 && Math.hypot(a.vx, a.vz) > .8 ? (a.stuck || 0) + dt : 0; a.v = a.st === 'down' ? 0 : ease(a.v, mv, 10, dt); a.far = far; const e = cam.matrixWorld.elements; a.vis = far < 120 && (a.x - cx) * -e[8] + (a.z - cz) * -e[10] > -3; a.mesh.visible = a.vis; if (a.vis) this.show(a, dt);
      if (a.role !== 'npc' && !a.keep && (far > 75 && !a.vis || far > 130)) this.drop(a);
    }
  }
  step(a, dt) { const vx = a.vx + a.kx, vz = a.vz + a.kz, n = Math.max(1, Math.ceil(Math.hypot(vx, vz) * dt / .1)), x0 = a.x, z0 = a.z; for (let i = 0; i < n; i++) { a.x += vx * dt / n; a.z += vz * dt / n; if (!this.world.solve(a, ONE, null, a)) { a.x = x0; a.z = z0; break; } } const h = this.world.height(a.x, a.z, a.y); if (h < -2.6 && !this.metro?.dry(a.x, a.z)) { a.x = x0; a.z = z0; a.vx = a.vz = a.kx = a.kz = 0; return; } a.y = Math.abs(h - a.y) > 1.2 ? ease(a.y, h, 6, dt) : ease(a.y, h, 14, dt); }
  lie(a, dt) { a.vx = a.vz = 0; if (a.lift > 0) { a.vy -= 9.8 * dt; a.lift = Math.max(0, a.lift + a.vy * dt); } const q = Math.exp(-dt * (a.lift > 0 ? .5 : 4)); a.kx *= q; a.kz *= q; if (a.t > a.long) { a.st = 'rise'; a.t = 0; a.hp = Math.max(a.hp, a.max * .45); a.brave = .2; } }
  blendIn(a) { a.tilt = 0; a.snap = 1; }
  limb(r, b, s, up, lo, dirs, w, parent) {      // turns two bones so that they point along the given directions
    const x = s === 'L' ? 1 : -1, n1 = up + s, n2 = lo + s; T1.set(dirs[0][0] * x, dirs[0][1], dirs[0][2]).normalize(); QA.setFromUnitVectors(r.rest[n1], T1); T1.set(dirs[1][0] * x, dirs[1][1], dirs[1][2]).normalize(); QB.setFromUnitVectors(r.rest[n2], T1); b[n1].quaternion.slerp(QA, w); QA.copy(b[n1].quaternion).invert().multiply(QB); b[n2].quaternion.slerp(QA, w); void parent;
  }
  show(a, dt) {
    const r = a.rig, b = r.b, P = POSE[a.pose]; a.ph += a.v * dt * (a.v > 2.4 ? 3.1 : 4.35); gait(b, a.ph, Math.min(a.v > 2.4 ? 1.45 : 1.1, .05 + a.v * .72), a.id += dt); for (const k of ['chest', 'hips', 'head', 'spine']) { const o = b[k].rotation; void o; } b.hips.position.x = b.hips.position.z = 0; b.hips.position.x = b.hips.userData.rest.x; b.hips.position.z = b.hips.userData.rest.z;
    if (a.v > 2.4) { b.spine.rotation.x += .14; for (const s of NAMES) b['farm' + s].rotation.x -= .9; }
    const L = a.lay ||= {}; for (const k in POSE) { const w = L[k] = ease(L[k] || 0, a.pose === k ? 1 : 0, 9, dt); if (w < .01) continue; const p = POSE[k]; b.spine.rotation.x += p.pitch * w; b.head.rotation.x += p.head * w; b.hips.position.y -= p.sink * w; for (const s of NAMES) { if (p['arm' + s]) this.limb(r, b, s, 'uarm', 'farm', p['arm' + s], w); if (p['leg' + s]) this.limb(r, b, s, 'thigh', 'shin', p['leg' + s], w); } if (p.sink && !p.legL) for (const s of NAMES) { b['thigh' + s].rotation.x -= p.sink * 3.4 * w; b['shin' + s].rotation.x += p.sink * 6.6 * w; b['foot' + s].rotation.x -= p.sink * 3.2 * w; } if (k === 'sit') { b.hips.position.y -= ((b.hips.userData.rest.y - .10) - (a.seat || .45) / a.sc) * w; for (const s of NAMES) b['foot' + s].quaternion.identity(); } } void P;
    a.play?.(this, a, b, dt);
    if (a.act) { const q = a.act, w0 = sm(0, q.hit * .55, q.t), out = sm(q.hit * .55, q.hit, q.t) * (1 - sm(q.hit + .06, q.T, q.t)), s = q.s; if (q.k === 'kick') { b.spine.rotation.x -= .30 * out; this.limb(r, b, 'R', 'thigh', 'shin', [[.05, -.25 + .35 * out, .8 + .2 * out], [.02, -1 + 1.05 * out, .15 + .9 * out]], Math.max(out, w0 * (1 - sm(q.hit, q.T, q.t)))); } else { const m = s === 'L' ? -1 : 1; b.chest.rotation.y += (.62 * out - .22 * w0 * (1 - out)) * m; b.spine.rotation.x += .12 * out; this.limb(r, b, s, 'uarm', 'farm', [[.02, -.10, 1], [-.16, .02, 1]], out); } }
    if (a.hit > 0) { const w = hump(1 - a.hit / .36); b.spine.rotation.x -= .30 * w; b.chest.rotation.y += .35 * a.hs * w; b.head.rotation.x -= .30 * w; b.head.rotation.y += .4 * a.hs * w; }
    let tilt = 0, y = 0; if (a.st === 'down') { const u = sm(0, .42, a.t); tilt = -1.50 * u; y = .11 * u + (a.lift || 0); b.spine.rotation.x += .5 * hump(a.t / .6); for (const s of NAMES) { const k = s === 'L' ? .55 : .25; b['thigh' + s].rotation.x -= (k + .5 * hump(a.t / .7)) * u; b['shin' + s].rotation.x += (k * 1.8 + .4 * hump(a.t / .7)) * u; this.limb(r, b, s, 'uarm', 'farm', s === 'L' ? [[.95, -.2, .02], [.75, .5, .10]] : [[.75, -.65, .02], [-.3, -.5, .55]], u); } b.head.rotation.x = .12; }
    else if (a.st === 'rise') { const u = 1 - sm(.15, 1.0, a.t), c = hump(a.t / 1.25); tilt = -1.50 * u; y = .11 * u - .30 * c * (1 - u); b.spine.rotation.x += .85 * c; for (const s of NAMES) { b['thigh' + s].rotation.x -= 1.5 * c; b['shin' + s].rotation.x += 1.9 * c; b['foot' + s].rotation.x -= .4 * c; this.limb(r, b, s, 'uarm', 'farm', [[.45, -.8, -.35], [.25, -.9, -.2]], c * u); } }
    a.mesh.position.set(a.x, a.y + y, a.z); a.mesh.rotation.set(tilt, a.yaw, 0, 'YXZ'); this.blob && M4.compose(T1.set(a.x, a.y + .012, a.z), QA.identity(), SV.set(.34 + (tilt ? .25 : 0), 1, .30 + (tilt ? .25 : 0))) && this.blob.put(M4.elements, 0, .42, 0, 0, 0); a.mesh.castShadow = a.far < 16; void E;
  }
}
const M4 = new THREE.Matrix4(), SV = V(1, 1, 1), BLIND = (s) => s.kind === 'wall' || s.type === 'car' && s.m > 2.8;

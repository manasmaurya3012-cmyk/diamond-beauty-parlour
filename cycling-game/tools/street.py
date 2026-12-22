"""Procedural NYC side street. Writes scratch/street.pkl: lightmapped quads (LM) + detail quads (DT) + prop placement.
World: x right, y forward (ride direction), z up. Road centre x=0."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
import pickle, random, math
R = random.Random(11)
RW, SW, FX = 4.8, 4.2, 9.0        # half road, sidewalk, facade x
Y0, Y1 = -26, 300; CX0, CX1 = 146, 159   # cross street
SIZE = dict(cobble=2.6, sidewalk=3.0, curb=1.6, asphalt=3.0, brick_red=1.55, brick_dark=1.1, brick_pale=2.1, stone=2.4, plaster=3.0, paint=2.0, wood=1.6, metal=1.2, roof=3.0, fabric=.8, tile=1.0)
LM, DT, CH = [], [], []            # quads, detail quads, charts (w,h,density)
PROPS = []
def V(*a): return np.array(a, 'f8')
class Frame:
    def __init__(s, o, u): s.o = V(*o); s.u = V(*u); s.z = V(0, 0, 1); s.n = np.cross(s.u, s.z)
    def p(s, u, v, d=0): return s.o + s.u * u + s.z * v + s.n * d
def chart(w, h, dens): CH.append((w, h, dens)); return len(CH) - 1
def lmq(P, uv, mat, tint, ch, c4): LM.append((np.array(P), np.array(uv, 'f8') / SIZE.get(mat, 1), mat, tint, ch, np.array(c4, 'f8')))
def dq(P, uv, mat, tint=(1, 1, 1), scale=True): DT.append((np.array(P), np.array(uv, 'f8') / (SIZE.get(mat, 1) if scale else 1), mat, tuple(tint)))
def box(F, u0, u1, v0, v1, d0, d1, mat, tint=(1, 1, 1), skip='b', su=0):
    p = F.p; o = R.random() * 3 if su == 0 else su
    if 'f' not in skip: dq([p(u0, v0, d1), p(u1, v0, d1), p(u1, v1, d1), p(u0, v1, d1)], [(u0 + o, v0), (u1 + o, v0), (u1 + o, v1), (u0 + o, v1)], mat, tint)
    if 'b' not in skip: dq([p(u1, v0, d0), p(u0, v0, d0), p(u0, v1, d0), p(u1, v1, d0)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], mat, tint)
    if 't' not in skip: dq([p(u0, v1, d1), p(u1, v1, d1), p(u1, v1, d0), p(u0, v1, d0)], [(u0 + o, d1), (u1 + o, d1), (u1 + o, d0), (u0 + o, d0)], mat, tint)
    if 'd' not in skip: dq([p(u0, v0, d0), p(u1, v0, d0), p(u1, v0, d1), p(u0, v0, d1)], [(u0 + o, d0), (u1 + o, d0), (u1 + o, d1), (u0 + o, d1)], mat, tint)
    if 'l' not in skip: dq([p(u0, v0, d0), p(u0, v0, d1), p(u0, v1, d1), p(u0, v1, d0)], [(d0 + o, v0), (d1 + o, v0), (d1 + o, v1), (d0 + o, v1)], mat, tint)
    if 'r' not in skip: dq([p(u1, v0, d1), p(u1, v0, d0), p(u1, v1, d0), p(u1, v1, d1)], [(d1 + o, v0), (d0 + o, v0), (d0 + o, v1), (d1 + o, v1)], mat, tint)
def prism(F, prof, u0, u1, mat, tint):
    """extrude (d,v) profile along u with mitred closed ends"""
    a = 0
    for (d0, v0), (d1, v1) in zip(prof[:-1], prof[1:]):
        L = math.hypot(d1 - d0, v1 - v0); dq([F.p(u0, v0, d0), F.p(u1, v0, d0), F.p(u1, v1, d1), F.p(u0, v1, d1)], [(u0, a), (u1, a), (u1, a + L), (u0, a + L)], mat, tint); a += L
    vs = [p[1] for p in prof]
    for u, s in ((u0, 1), (u1, -1)):
        for (d0, v0), (d1, v1) in zip(prof[:-1], prof[1:]):
            if abs(v1 - v0) < 1e-3: continue
            q = [F.p(u, v0, 0), F.p(u, v0, d0), F.p(u, v1, d1), F.p(u, v1, 0)]; uvq = [(0, v0), (d0, v0), (d1, v1), (0, v1)]
            if s < 0: q = q[::-1]; uvq = uvq[::-1]
            dq(q, uvq, mat, tint)
def cyl(c, r0, r1, z0, z1, mat, tint, n=14, cap=True):
    for i in range(n):
        a, b = i / n * 2 * math.pi, (i + 1) / n * 2 * math.pi
        P = [V(c[0] + r * math.cos(t), c[1] + r * math.sin(t), z) for r, t, z in ((r0, a, z0), (r0, b, z0), (r1, b, z1), (r1, a, z1))]
        dq(P, [(a * r0, z0), (b * r0, z0), (b * r0, z1), (a * r0, z1)], mat, tint)

# ------- windows: 'win' atlas 4x4 (interiors), 'glass' handled in shader ---------
def cell(i, n=4, pad=.004): x, y = i % n, i // n; return x / n + pad, 1 - (y + 1) / n + pad, (x + 1) / n - pad, 1 - y / n - pad
def window(F, u0, u1, v0, v1, st, floor=1):
    """opening already cut in the wall; adds jambs, sash, glass, sill, lintel"""
    D = .20; m, t = st['mat'], st['tint']; trim = st['trim']; tm = st['tmat']; fr = st['frame']
    j = lambda P, a, b: dq(P, [(0, 0), (a, 0), (a, b), (0, b)], m, t); p = F.p; h, w = v1 - v0, u1 - u0
    j([p(u0, v0, 0), p(u0, v0, -D), p(u0, v1, -D), p(u0, v1, 0)][::1], D, h); j([p(u1, v0, -D), p(u1, v0, 0), p(u1, v1, 0), p(u1, v1, -D)], D, h); j([p(u0, v1, -D), p(u1, v1, -D), p(u1, v1, 0), p(u0, v1, 0)], w, D)
    f = .06; vm = v0 + h * .5
    box(F, u0, u0 + f, v0, v1, -D, -D + .09, 'paint', fr, 'bltd'); box(F, u1 - f, u1, v0, v1, -D, -D + .09, 'paint', fr, 'brtd'); box(F, u0 + f, u1 - f, v1 - f, v1, -D, -D + .09, 'paint', fr, 'btlr'); box(F, u0 + f, u1 - f, v0, v0 + f * 1.2, -D, -D + .09, 'paint', fr, 'bdlr'); box(F, u0 + f, u1 - f, vm - .03, vm + .035, -D, -D + .075, 'paint', fr, 'blr')
    if st.get('mull'): um = (u0 + u1) / 2; box(F, um - .02, um + .02, vm + .035, v1 - f, -D, -D + .05, 'paint', fr, 'btd'); 
    k = R.choice(st.get('wins', range(12))); a, b, c, d = cell(k); flip = R.random() < .5
    if flip: a, c = c, a
    mid = (b + d) / 2
    dq([p(u0 + f, v0 + f, -D + .035), p(u1 - f, v0 + f, -D + .035), p(u1 - f, vm, -D + .035), p(u0 + f, vm, -D + .035)], [(a, b), (c, b), (c, mid), (a, mid)], 'win'); dq([p(u0 + f, vm, -D + .015), p(u1 - f, vm, -D + .015), p(u1 - f, v1 - f, -D + .015), p(u0 + f, v1 - f, -D + .015)], [(a, mid), (c, mid), (c, d), (a, d)], 'win')
    if st['sill']: box(F, u0 - .10, u1 + .10, v0 - .13, v0 + .02, -D + .02, .09, tm, trim, 'b')
    L = st['lintel']
    if L == 'flat': box(F, u0 - .14, u1 + .14, v1, v1 + .26, 0, .055, tm, trim, 'b')
    elif L == 'hood': box(F, u0 - .12, u1 + .12, v1, v1 + .22, 0, .06, tm, trim, 'b'); prism(F, [(.0, v1 + .22), (.16, v1 + .24), (.20, v1 + .31), (0, v1 + .36)], u0 - .2, u1 + .2, tm, trim); [box(F, u, u + .13, v1 - .22, v1 + .22, 0, .12, tm, trim, 'bt') for u in (u0 - .2, u1 + .07)]
    elif L == 'brick':
        n = max(7, int(w / .085)); 
        for i in range(n): x0 = u0 - .08 + (w + .16) * i / n; box(F, x0 + .004, x0 + (w + .16) / n - .004, v1, v1 + .23, 0, .018, m, [c * R.uniform(.78, 1.0) for c in t], 'btd')
    if floor and R.random() < st.get('ac', .10): box(F, u0 + .12, u1 - .12, v0 + .03, v0 + .42, -D, .26, 'metal', (.62, .61, .57), 'b')

def facade(F, w, h, holes, mat, tint, dens=13, v_lo=0):
    """wall rect with rectangular holes on one continuous lightmap chart"""
    ch = chart(w, h - v_lo, dens); us = sorted({0, w, *[x for a in holes for x in a[:2]]}); vs = sorted({v_lo, h, *[x for a in holes for x in a[2:]]})
    off = R.random() * 5
    for v0, v1 in zip(vs[:-1], vs[1:]):
        run = None
        for u0, u1 in list(zip(us[:-1], us[1:])) + [(None, None)]:
            solid = u0 is not None and not any(a[0] < (u0 + u1) / 2 < a[1] and a[2] < (v0 + v1) / 2 < a[3] for a in holes)
            if solid: run = (run[0], u1) if run else (u0, u1)
            if (not solid) and run:
                a, b = run; run = None; lmq([F.p(a, v0), F.p(b, v0), F.p(b, v1), F.p(a, v1)], [(a + off, v0), (b + off, v0), (b + off, v1), (a + off, v1)], mat, tint, ch, [(a / w, (v0 - v_lo) / (h - v_lo)), (b / w, (v0 - v_lo) / (h - v_lo)), (b / w, (v1 - v_lo) / (h - v_lo)), (a / w, (v1 - v_lo) / (h - v_lo))])
def cornice(F, w, h, st, big=True):
    t = st['corn']; k = 1.0 if big else .55
    prism(F, [(0, h - .75 * k), (.08, h - .75 * k), (.10, h - .30 * k), (.42 * k, h - .24 * k), (.50 * k, h - .06 * k), (.62 * k, h - .02), (.62 * k, h + .07), (0, h + .12)], 0, w, 'paint', t)
    if big:
        n = max(3, int(w / 1.15)); 
        for i in range(n + 1): u = .1 + (w - .34) * i / n; box(F, u, u + .14, h - .72, h - .24, .08, .40, 'paint', t, 'bt')
        m = int(w / .24)
        for i in range(m): u = .12 + (w - .24) * i / m; box(F, u, u + .11, h - .37, h - .27, .09, .22, 'paint', t, 'bt')
def fire_escape(F, u0, u1, floors, g, fh):
    b = (.10, .10, .11) if R.random() < .6 else (.20, .10, .08); D = 1.05
    for i in range(floors):
        v = g + fh * i + .55; box(F, u0, u1, v - .06, v, .02, D, 'metal', b, 'b')
        for vv in (v + .45, v + .92): box(F, u0, u1, vv, vv + .035, D - .035, D, 'metal', b, ''); box(F, u0, u0 + .035, vv, vv + .035, 0, D, 'metal', b, ''); box(F, u1 - .035, u1, vv, vv + .035, 0, D, 'metal', b, '')
        n = int((u1 - u0) / .16)
        for k in range(n + 1): u = u0 + (u1 - u0 - .02) * k / n; box(F, u, u + .018, v, v + .93, D - .028, D - .008, 'metal', b, 'btd')
        for k in range(1, 6): 
            for uu in (u0, u1 - .018): box(F, uu, uu + .018, v, v + .93, D * k / 6, D * k / 6 + .018, 'metal', b, 'td')
        if i < floors - 1:       # stair
            a0, a1 = (u0 + .5, u1 - .5) if i % 2 else (u1 - .5, u0 + .5); S = 11
            for k in range(S): t = k / S; u = a0 + (a1 - a0) * t; vv = v + fh * t; box(F, min(u, u + .22), max(u, u + .22), vv, vv + .03, .30, .82, 'metal', b, '')
            for d in (.29, .82):
                q = [F.p(a0, v, d), F.p(a1, v + fh, d), F.p(a1, v + fh + .16, d), F.p(a0, v + .16, d)]; dq(q, [(0, 0), (3, 0), (3, .2), (0, .2)], 'metal', b); dq(q[::-1], [(0, 0), (3, 0), (3, .2), (0, .2)], 'metal', b)

SHOPS = [ # name row in sign atlas, sign style colour is drawn in atlas; panel tint, awning tint|None, interior cell
 dict(n=0, col=(.075, .125, .17), aw=None, inn=0), dict(n=1, col=(.30, .055, .05), aw=(.42, .06, .05), inn=1), dict(n=2, col=(.05, .13, .09), aw=(.05, .20, .13), inn=2), dict(n=3, col=(.62, .58, .48), aw=None, inn=3),
 dict(n=4, col=(.05, .05, .055), aw=(.07, .07, .08), inn=1), dict(n=5, col=(.13, .17, .22), aw=(.62, .56, .42), inn=0), dict(n=6, col=(.33, .22, .11), aw=None, inn=3), dict(n=7, col=(.10, .19, .26), aw=(.09, .22, .35), inn=2),
 dict(n=8, col=(.36, .10, .04), aw=None, inn=1), dict(n=9, col=(.07, .10, .08), aw=(.45, .33, .08), inn=0), dict(n=10, col=(.55, .52, .47), aw=(.50, .10, .07), inn=2), dict(n=11, col=(.10, .07, .12), aw=None, inn=3)]
def glass(F, u0, u1, v0, v1, d): dq([F.p(u0, v0, d), F.p(u1, v0, d), F.p(u1, v1, d), F.p(u0, v1, d)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 'glass', scale=False)
def shop(F, w, G, sh, st, door=None, blade=True):
    PROPS_SHOP = [tuple(F.o), tuple(F.u), tuple(F.n), w, sh['n'], sh['inn']]
    c = sh['col']; P = .42; top = 3.12; ln = [min(1, x * 1.5 + .02) for x in c]
    for u in (0, w - P): box(F, u, u + P, 0, G - .75, 0, .16, 'paint', c, 'b'); box(F, u + .07, u + P - .07, .95, G - 1.0, .16, .185, 'paint', ln, 'b'); box(F, u - .0, u + P, 0, .55, .16, .21, 'paint', c, 'b'); box(F, u, u + P, G - 1.02, G - .78, .16, .24, 'paint', ln, 'b')
    du = door if door is not None else R.choice([w / 2 - .5, P + .1, w - P - 1.1]); dw = 1.0; PROPS.append(('shop', *PROPS_SHOP, du))
    segs = [(P, du), (du + dw, w - P)]; ris = .52
    for a, b in segs:
        if b - a < .35: 
            if b - a > .01: box(F, a, b, 0, top, -.05, .05, 'paint', c, 'b')
            continue
        box(F, a, b, 0, ris, -.12, .05, 'paint', c, 'b'); n = max(1, round((b - a) / 1.1))
        for i in range(n): x0 = a + (b - a) * i / n + .1; x1 = a + (b - a) * (i + 1) / n - .1; box(F, x0, x1, .12, ris - .1, .05, .068, 'paint', ln, 'b')
        box(F, a - .02, b + .02, ris, ris + .05, -.1, .10, 'paint', ln, 'b'); m = max(1, round((b - a) / 1.55))
        for i in range(m + 1): x = a + (b - a - .05) * i / m; box(F, x, x + .05, ris + .05, top, -.05, .03, 'paint', ln, 'btd')
        box(F, a, b, 2.52, 2.58, -.05, .035, 'paint', ln, 'blr'); glass(F, a, b, ris + .05, top, -.02)
        box(F, a, b, 0, ris - .02, -1.0, -.12, 'wood', (.55, .45, .36), 'fdb')     # display platform
    # recessed door
    rec = .75; box(F, du - .05, du, 0, top, -rec, 0, 'paint', c, 'bf'); box(F, du + dw, du + dw + .05, 0, top, -rec, 0, 'paint', c, 'bf')
    Fd = F; box(Fd, du, du + .10, .02, 2.2, -rec - .04, -rec, 'paint', ln, 'b'); box(Fd, du + dw - .10, du + dw, .02, 2.2, -rec - .04, -rec, 'paint', ln, 'b'); box(Fd, du + .1, du + dw - .1, 2.08, 2.2, -rec - .04, -rec, 'paint', ln, 'b'); box(Fd, du + .1, du + dw - .1, .02, .36, -rec - .04, -rec, 'paint', ln, 'b'); glass(F, du + .1, du + dw - .1, .36, 2.08, -rec - .02); glass(F, du, du + dw, 2.2, top, -rec - .02)
    box(F, du + dw - .19, du + dw - .165, .95, 1.35, -rec, -rec + .06, 'metal', (.75, .58, .30), 'b'); dq([F.p(du, .015, -rec), F.p(du + dw, .015, -rec), F.p(du + dw, .015, 0), F.p(du, .015, 0)], [(0, 0), (1, 0), (1, .75), (0, .75)], 'tile', (.7, .7, .7))
    dq([F.p(du, top, -rec), F.p(du + dw, top, -rec), F.p(du + dw, top, 0), F.p(du, top, 0)][::1], [(0, 0), (1, 0), (1, .75), (0, .75)], 'paint', c)
    # interior shell (emissive atlas 'shop' 2x2 for the back wall)
    B = 2.9; a, b, c2, d2 = cell(sh['inn'], 2, .002); p = F.p; asp = min(1, w / 7.0); mid = (a + c2) / 2; hw = (c2 - a) / 2 * asp
    dq([p(.1, 0, -B), p(w - .1, 0, -B), p(w - .1, top + .2, -B), p(.1, top + .2, -B)], [(mid - hw, b), (mid + hw, b), (mid + hw, d2), (mid - hw, d2)], 'shop')
    dq([p(.1, 0, 0), p(.1, 0, -B), p(.1, top + .2, -B), p(.1, top + .2, 0)], [(0, 0), (B, 0), (B, 3.3), (0, 3.3)], 'inwall', (.80, .72, .60)); dq([p(w - .1, 0, -B), p(w - .1, 0, 0), p(w - .1, top + .2, 0), p(w - .1, top + .2, -B)], [(0, 0), (B, 0), (B, 3.3), (0, 3.3)], 'inwall', (.80, .72, .60))
    dq([p(.1, .01, 0), p(w - .1, .01, 0), p(w - .1, .01, -B), p(.1, .01, -B)], [(0, 0), (w, 0), (w, B), (0, B)], 'wood', (.62, .48, .34)); dq([p(.1, top + .2, -B), p(w - .1, top + .2, -B), p(w - .1, top + .2, 0), p(.1, top + .2, 0)], [(0, 0), (w, 0), (w, B), (0, B)], 'inwall', (.9, .86, .78))
    for i in range(max(1, int(w / 2.2))): u = (i + .75) * w / (int(w / 2.2) + .5); q = [p(u - .16, 2.62, -1.3), p(u + .16, 2.62, -1.3), p(u + .16, 2.86, -1.3), p(u - .16, 2.86, -1.3)]; dq(q, [(0, 0), (1, 0), (1, 1), (0, 1)], 'bulb')
    # fascia + sign + small cornice
    f0, f1 = top, G - .30; box(F, 0, w, f0, f1, -.02, .20, 'paint', c, 'b'); prism(F, [(.20, f1), (.27, f1 + .02), (.30, f1 + .10), (.42, f1 + .14), (.42, f1 + .20), (0, f1 + .26)], 0, w, 'paint', ln)
    row = sh['n']; sh_h = f1 - f0 - .10; sw = min(w - .5, sh_h * 8); r0 = 1 - (row + 1) / 12; uvh = 1 / 12; sw = min(sw, sh_h * 8); 
    dq([p(w / 2 - sw / 2, f0 + .05, .206), p(w / 2 + sw / 2, f0 + .05, .206), p(w / 2 + sw / 2, f1 - .05, .206), p(w / 2 - sw / 2, f1 - .05, .206)], [(.5 - sw / sh_h / 16, r0), (.5 + sw / sh_h / 16, r0), (.5 + sw / sh_h / 16, r0 + uvh), (.5 - sw / sh_h / 16, r0 + uvh)], 'sign')
    for i in range(3):      # gooseneck lamps
        u = w * (i + .5) / 3; box(F, u - .012, u + .012, f1 - .02, f1 + .30, .30, .325, 'metal', (.05, .05, .05), ''); box(F, u - .012, u + .012, f1 + .28, f1 + .305, .30, .62, 'metal', (.05, .05, .05), ''); box(F, u - .09, u + .09, f1 + .17, f1 + .29, .54, .72, 'metal', (.05, .05, .05), ''); 
    if sh['aw']:
        aw = sh['aw']; a0, a1 = P - .1, w - P + .1; v0, v1, d0, d1 = 2.28, 3.10, .10, 1.30; n = max(4, int((a1 - a0) / .45))
        for i in range(n):
            x0, x1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; tt = aw if (i % 2 or sh['n'] in (2, 4, 7)) else (.72, .69, .60)
            top_ = [p(x0, v0 + .22, d1), p(x1, v0 + .22, d1), p(x1, v1, d0), p(x0, v1, d0)]; L = 1.35; dq(top_, [(x0, 0), (x1, 0), (x1, L), (x0, L)], 'fabric', tt); dq([q - np.array([0, 0, .012]) for q in top_[::-1]], [(x0, 0), (x1, 0), (x1, L), (x0, L)], 'fabric', [q * .8 for q in tt])
            val = [p(x0, v0, d1), p(x1, v0, d1), p(x1, v0 + .22, d1), p(x0, v0 + .22, d1)]; dq(val, [(x0, 0), (x1, 0), (x1, .22), (x0, .22)], 'fabric', tt); dq([q - F.n * .01 for q in val[::-1]], [(x0, 0), (x1, 0), (x1, .22), (x0, .22)], 'fabric', tt)
        for u, s in ((a0, 1), (a1, -1)):
            q = [p(u, v0 + .22, d0), p(u, v0 + .22, d1), p(u, v0 + .24, d1), p(u, v1, d0)]; dq(q if s > 0 else q[::-1], [(0, 0), (1.2, 0), (1.2, .02), (0, .6)], 'fabric', aw); dq((q[::-1] if s > 0 else q), [(0, 0), (1.2, 0), (1.2, .02), (0, .6)], 'fabric', aw)
    if blade:                 # projecting sign, two faces
        u = R.choice([.25, w - .25]); v0, d0, s = G + .15, .35, .82; b = (row % 12); x, y = b % 4, b // 4; a, bb, c3, d3 = x / 4 + .004, 1 - (y + 1) / 3 + .005, (x + 1) / 4 - .004, 1 - y / 3 - .005
        box(F, u - .035, u + .035, v0, v0 + s, d0, d0 + s, 'metal', (.06, .06, .06), 'lr'); q1 = [p(u - .036, v0, d0), p(u - .036, v0, d0 + s), p(u - .036, v0 + s, d0 + s), p(u - .036, v0 + s, d0)]; dq(q1, [(a, bb), (c3, bb), (c3, d3), (a, d3)], 'blade'); q2 = [p(u + .036, v0, d0 + s), p(u + .036, v0, d0), p(u + .036, v0 + s, d0), p(u + .036, v0 + s, d0 + s)]; dq(q2, [(a, bb), (c3, bb), (c3, d3), (a, d3)], 'blade')
        box(F, u - .015, u + .015, v0 + s + .07, v0 + s + .10, 0, d0 + s, 'metal', (.05, .05, .05), ''); [box(F, u - .008, u + .008, v0 + s, v0 + s + .08, dd, dd + .016, 'metal', (.05, .05, .05), '') for dd in (d0 + .1, d0 + s - .12)]
def stoop(F, w, G, st, col, num):
    """raised entrance with steps, railings and panelled door"""
    dw = 1.15; du = st.get('du', w * .28); H = 1.05; N = 6; tr = st['trim']; tm = st['tmat']
    for i in range(N): box(F, du - .35, du + dw + .35, .0, H - i * H / N, .0 if i == 0 else .9 + (i - 1) * .30, .9 + i * .30, tm, [x * .92 for x in tr], 'bd')
    b = (.06, .06, .065); end = .9 + (N - 1) * .3
    for u in (du - .32, du + dw + .30):
        q = [F.p(u, H + .90, .9), F.p(u, .95, end), F.p(u, 1.0, end), F.p(u, H + .95, .9)]; dq(q, [(0, 0), (2, 0), (2, .1), (0, .1)], 'metal', b); dq(q[::-1], [(0, 0), (2, 0), (2, .1), (0, .1)], 'metal', b)
        box(F, u, u + .04, H + .90, H + .95, .05, .9, 'metal', b, '')
        for k in range(14): d = .08 + k * (end - .08) / 13; vb = H if d < .9 else max(.05, H - (d - .9) / .3 * H / N - .05); vt = H + .92 if d < .9 else H + .92 - (d - .9) / (end - .9) * (H + .92 - .97); box(F, u + .01, u + .03, vb, vt, d, d + .02, 'metal', b, 'td')
        box(F, u - .03, u + .07, 0, 1.1, end, end + .1, 'metal', b, '')
    v0, v1 = H, H + 2.35; D = .28
    box(F, du - .26, du, v0, v1 + .1, 0, .13, tm, tr, 'b'); box(F, du + dw, du + dw + .26, v0, v1 + .1, 0, .13, tm, tr, 'b'); box(F, du - .34, du + dw + .34, v1 + .1, v1 + .52, 0, .18, tm, tr, 'b'); prism(F, [(.18, v1 + .52), (.34, v1 + .58), (.36, v1 + .68), (0, v1 + .74)], du - .42, du + dw + .42, tm, tr)
    dq([F.p(du, v0, 0), F.p(du, v0, -D), F.p(du, v1 + .1, -D), F.p(du, v1 + .1, 0)], [(0, 0), (D, 0), (D, 2), (0, 2)], 'paint', col); dq([F.p(du + dw, v0, -D), F.p(du + dw, v0, 0), F.p(du + dw, v1 + .1, 0), F.p(du + dw, v1 + .1, -D)], [(0, 0), (D, 0), (D, 2), (0, 2)], 'paint', col)
    box(F, du, du + dw, v0, v0 + 1.95, -D - .02, -D, 'paint', col, 'b'); ln = [min(1, x * 1.25) for x in col]
    for a, b_, c, d in ((.12, .52, .15, .75), (.63, 1.03, .15, .75), (.12, .52, .88, 1.80), (.63, 1.03, .88, 1.80)): box(F, du + a, du + b_, v0 + c, v0 + d, -D, -D + .022, 'paint', ln, 'b')
    box(F, du + dw - .12, du + dw - .07, v0 + .98, v0 + 1.05, -D, -D + .07, 'metal', (.8, .6, .3), 'b'); box(F, du + .45, du + .70, v0 + 1.02, v0 + 1.07, -D + .02, -D + .04, 'metal', (.8, .6, .3), 'b')
    a, b_, c, d = cell(12 + num % 2); dq([F.p(du, v0 + 1.98, -D + .01), F.p(du + dw, v0 + 1.98, -D + .01), F.p(du + dw, v1 + .1, -D + .01), F.p(du, v1 + .1, -D + .01)], [(a, b_), (c, b_), (c, d), (a, d)], 'win')
    return (du - .02, du + dw + .02, v0 - .0, v1 + .1)

BR = [('brick_red', (1, 1, 1)), ('brick_dark', (1, 1, 1)), ('brick_red', (.82, .74, .70)), ('brick_pale', (1, .96, .88)), ('brick_red', (1.0, .86, .78)), ('plaster', (.80, .74, .62)), ('brick_dark', (.92, .82, .78))]
TR = [((.72, .67, .58), 'stone'), ((.56, .46, .38), 'stone'), ((.80, .77, .70), 'stone')]
CO = [(.10, .14, .12), (.62, .58, .50), (.20, .10, .07), (.13, .13, .15), (.34, .36, .33), (.45, .30, .16)]
FRM = [(.80, .78, .73), (.08, .08, .09), (.10, .16, .13), (.32, .10, .08), (.75, .72, .65)]
def building(F, w, floors, depth, kind, idx, side=None, fe=False, base=.15, detail=1):
    F = Frame(F.o + V(0, 0, base), F.u); bm, bt = BR[idx % len(BR)]; tr, tm = TR[idx % 3]; bt = [x * R.uniform(.92, 1.06) for x in bt]
    st = dict(mat=bm, tint=bt, trim=tr, tmat=tm, frame=FRM[idx * 3 % 5], sill=True, lintel=['flat', 'brick', 'hood', 'flat', 'brick'][idx % 5], corn=CO[idx % 6], mull=idx % 2 == 0)
    G = 4.35 if kind != 'house' else 1.05 + 3.1; fh = 3.35 if kind != 'cast' else 3.75; H = G + fh * floors + .55; nb = max(2, round(w / (2.15 if kind != 'cast' else 1.75))); holes = []; wins = []
    if kind == 'cast': st.update(mat='paint', tint=(.70, .66, .56), sill=False, lintel='none', trim=(.74, .70, .60), tmat='paint', frame=(.12, .12, .12), corn=(.66, .62, .52))
    ww, wh = (1.10, 1.95) if kind != 'cast' else (1.30, 2.65); m0 = (w - nb * w / nb) / 2
    for f in range(floors):
        for b in range(nb):
            uc = (b + .5) * w / nb; v0 = G + f * fh + (.75 if kind != 'cast' else .55); a = (uc - ww / 2, uc + ww / 2, v0, v0 + wh); holes.append(a); wins.append(a)
    if kind == 'house':
        st['du'] = w / nb * .5 - .575 if idx % 2 else w - w / nb * .5 - .575; dcol = [(.42, .03, .03), (.04, .10, .16), (.05, .13, .08), (.06, .06, .06)][idx % 4]
        for b in range(nb):
            uc = (b + .5) * w / nb
            if abs(uc - (st['du'] + .575)) < .9: continue
            for a in ((uc - ww / 2, uc + ww / 2, 1.55, 3.55),): holes.append(a); wins.append(a)
        holes.append(stoop(F, w, G, st, dcol, idx))
        box(F, 0, w, G - .32, G - .08, 0, .07, tm, tr, 'b'); box(F, 0, w, 0, .95, 0, .05, tm, tr, 'b')
        facade(F, w, H, holes, st['mat'], st['tint'])
    else:
        facade(F, w, H, holes, st['mat'], st['tint'], v_lo=G - .1); shop(F, w, G, SHOPS[idx % 12], st)
    for a in wins: window(F, *a, st)
    if kind == 'cast':
        for f in range(floors):
            v = G + f * fh; prism(F, [(0, v + .05), (.14, v + .08), (.16, v + .22), (.24, v + .26), (.24, v + .33), (0, v + .38)], 0, w, 'paint', st['trim'])
            for b in range(nb + 1): u = min(max(b * w / nb, .16), w - .16); box(F, u - .13, u + .13, v + .38, v + fh, 0, .13, 'paint', st['trim'], 'b'); box(F, u - .17, u + .17, v + fh - .28, v + fh - .10, .13, .20, 'paint', st['trim'], 'b'); box(F, u - .17, u + .17, v + .38, v + .58, .13, .18, 'paint', st['trim'], 'b')
    elif idx % 3 == 1:
        for f in range(1, floors): v = G + f * fh; box(F, 0, w, v + .18, v + .36, 0, .045, tm, tr, 'b')
    cornice(F, w, H, st)
    if fe: c = w / nb; b0 = max(0, nb // 2 - 1); fire_escape(F, b0 * c + .12, (b0 + 2) * c - .12, floors, G + .1, fh)
    # sides, roof
    n = F.n; o = F.o; u = F.u
    for s in (0, 1):
        FF = Frame(o - n * depth if s == 0 else o + u * w, n if s == 0 else -n); mt = 'brick_red' if bm != 'brick_dark' else 'brick_dark'
        if side and side[s]: 
            hs = []; k = int(depth / 2.8)
            for f in range(floors):
                for b in range(k): uc = (b + .5) * depth / k; v0 = G + f * fh + .75; hs.append((uc - .5, uc + .5, v0, v0 + 1.85))
            facade(FF, depth, H, hs, st['mat'] if kind != 'cast' else 'brick_red', st['tint'] if kind != 'cast' else (1, 1, 1)); s2 = dict(st, lintel='flat', sill=True, trim=tr, tmat=tm) if kind == 'cast' else st
            if kind == 'cast': s2.update(mat='brick_red', tint=(1, 1, 1))
            for a in hs: window(FF, *a, s2)
            cornice(FF, depth, H, st, False)
        else: facade(FF, depth, H, [], mt, (.80, .74, .70), dens=7)
    dq([o + V(0, 0, H - .25), o + u * w + V(0, 0, H - .25), o + u * w - n * depth + V(0, 0, H - .25), o - n * depth + V(0, 0, H - .25)], [(0, 0), (w, 0), (w, depth), (0, depth)], 'roof', (.35, .33, .31))
    Fb = Frame(o + u * w - n * depth, -u); facade(Fb, w, H, [], 'brick_red', (.7, .66, .62), dens=3)
    if floors >= 4 and R.random() < .5:   # water tower
        c = o + u * (w * R.uniform(.35, .65)) - n * R.uniform(3.5, 6); 
        for a in (-1, 1):
            for b in (-1, 1): cyl(c + V(a * .9, b * .9, 0), .07, .07, H - .3, H + 2.4, 'metal', (.18, .15, .13), 5)
        cyl(c, 1.45, 1.38, H + 2.4, H + 5.4, 'wood', (.42, .33, .25), 20); cyl(c, 1.6, .03, H + 5.4, H + 6.5, 'roof', (.30, .28, .27), 20)
    if floors >= 3: c = o + u * w * R.uniform(.2, .8) - n * 2.2; cyl(c, .28, .28, H - .3, H + 1.1, 'brick_red', (.7, .6, .55), 4)
    return H

def ground():
    segs = np.arange(Y0, Y1 + 90, 24.0)
    for a, b in zip(segs[:-1], segs[1:]):
        cross = lambda y: CX0 < y < CX1
        xs = [-RW, -3.2, -1.6, 0, 1.6, 3.2, RW]; ch = chart(2 * RW, b - a, 20)
        for x0, x1 in zip(xs[:-1], xs[1:]):
            z = lambda x: .07 * (1 - (x / RW) ** 2); n = 3
            for i in range(n):
                y0, y1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; f = lambda x: (x + RW) / (2 * RW)
                lmq([V(x0, y0, z(x0)), V(x1, y0, z(x1)), V(x1, y1, z(x1)), V(x0, y1, z(x0))], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'cobble', (1, 1, 1), ch, [(f(x0), i / n), (f(x1), i / n), (f(x1), (i + 1) / n), (f(x0), (i + 1) / n)])
    for s in (-1, 1):
        for A, B in ((Y0, CX0), (CX1, Y1), (Y1 + 13, Y1 + 90)):
            m = max(1, round((B - A) / 24)); 
            for i in range(m):
                a, b = A + (B - A) * i / m, A + (B - A) * (i + 1) / m; x0, x1 = RW + .16, FX + .3; ch = chart(x1 - x0, b - a, 18)
                P = [(x0, a), (x1, a), (x1, b), (x0, b)]; c4 = [(0, 0), (1, 0), (1, 1), (0, 1)]; P = [V(s * x, y, .15 + .02 * (x - x0) / 4) for x, y in P]; uv = [(s * x0, a), (s * x1, a), (s * x1, b), (s * x0, b)]
                if s < 0: P, uv, c4 = P[::-1], uv[::-1], c4[::-1]
                lmq(P, uv, 'sidewalk', (1, 1, 1), ch, c4)
            for y in np.arange(A, B - .1, 1.5):      # granite curb stones
                L = min(1.49, B - y); t = R.uniform(.80, 1.0); j = R.uniform(-.006, .006); F = Frame((s * (RW + .16), y + (0 if s < 0 else L), 0), (0, 1 if s < 0 else -1, 0)); box(F, 0, L, -.05, .155 + j, 0, .16 + j, 'curb', (t, t, t * .98), 'bd')
    # side street + far junction in asphalt
    for ya, yb in ((CX0, CX1), (Y1, Y1 + 13)):
        for s in (-1, 1):
            ch = chart(52, yb - ya, 10); x0, x1 = s * RW, s * (RW + 52); P = [V(x0, ya, -.0), V(x1, ya, -.0), V(x1, yb, -.0), V(x0, yb, -.0)]; uv = [(x0, ya), (x1, ya), (x1, yb), (x0, yb)]; c4 = [(0, 0), (1, 0), (1, 1), (0, 1)]
            if s < 0: P, uv, c4 = P[::-1], uv[::-1], c4[::-1]
            lmq(P, uv, 'asphalt', (1, 1, 1), ch, c4)
    # zebra crossings and stop bars: decals, slightly raised
    for yb in (CX0 - 2.6, CX1 + .4, Y1 - 2.6):
        for i in range(9):
            x0 = -4.5 + i * 1.02; z = lambda x: .07 * (1 - (x / RW) ** 2) + .006; dq([V(x0, yb, z(x0)), V(x0 + .52, yb, z(x0 + .52)), V(x0 + .52, yb + 2.3, z(x0 + .52)), V(x0, yb + 2.3, z(x0))], [(x0, yb), (x0 + .52, yb), (x0 + .52, yb + 2.3), (x0, yb + 2.3)], 'zebra', (1, 1, 1))
def lot(y0, y1, side):
    """pocket garden between buildings: brick wall behind, iron fence in front"""
    s = side; w = y1 - y0; F = Frame((s * (FX + 9), y0 if s < 0 else y1, .15), (0, 1 if s < 0 else -1, 0)); facade(F, w, 4.2, [], 'brick_dark', (1, .95, .9)); box(F, 0, w, 4.2, 4.32, -.3, .06, 'stone', (.6, .56, .5), '')
    ch = chart(9, w, 12); P = [V(s * FX, y0, .16), V(s * (FX + 9), y0, .16), V(s * (FX + 9), y1, .16), V(s * FX, y1, .16)]; uv = [(0, 0), (9, 0), (9, w), (0, w)]; c4 = [(0, 0), (1, 0), (1, 1), (0, 1)]
    if s < 0: P, uv, c4 = P[::-1], uv[::-1], c4[::-1]
    lmq(P, uv, 'sidewalk', (.9, .85, .78), ch, c4); Ff = Frame((s * FX, F.o[1], .15), F.u); b = (.05, .05, .055)
    for v in (.12, 1.45): box(Ff, 0, w, v, v + .04, -.02, .02, 'metal', b, '')
    for i in range(int(w / .14)): u = i * .14 + .05; box(Ff, u, u + .018, .05, 1.62, -.009, .009, 'metal', b, 'd')
    for i in range(int(w / 2.4) + 1): u = min(i * 2.4, w - .1); box(Ff, u, u + .09, 0, 1.75, -.045, .045, 'metal', b, 'd')
    PROPS.append(('gardentree', s * (FX + 4), (y0 + y1) / 2 - 2, .15, R.random() * 6)); PROPS.append(('gardentree', s * (FX + 5.5), (y0 + y1) / 2 + 3, .15, R.random() * 6))
def run(side, y, end, plan):
    k = 0
    while y < end - 5:
        kind, w, fl, idx, fe = plan[k % len(plan)]; k += 1; w = min(w, end - y)
        if end - (y + w) < 5.5: w = end - y
        if kind == 'lot': lot(y, y + w, side); y += w; continue
        F = Frame((side * FX, y if side < 0 else y + w, 0), (0, 1 if side < 0 else -1, 0))
        near0, near1 = abs(y - CX1) < .1, abs(y + w - CX0) < .1 or abs(y + w - Y1) < .1
        sd = (near0, near1) if side < 0 else (near1, near0)
        building(F, w, fl, 13, kind, idx, sd, fe); y += w
def main():
    ground()
    # sun comes from behind-left, so the left row is lower: light reaches the road and the right-hand facades
    run(-1, Y0, CX0, [('shop', 8, 2, 2, False), ('house', 6.5, 2, 1, False), ('shop', 9, 3, 5, True), ('lot', 11, 0, 0, False), ('shop', 8.5, 2, 4, False), ('house', 6.6, 2, 6, False), ('house', 6.6, 2, 3, False), ('shop', 9.5, 3, 7, True), ('lot', 12, 0, 0, False), ('shop', 8.5, 2, 8, False), ('house', 6.8, 3, 9, False), ('shop', 10, 2, 11, False), ('house', 6.6, 2, 5, False), ('shop', 9, 3, 1, True)])
    run(-1, CX1, Y1, [('shop', 9, 3, 10, True), ('house', 6.6, 2, 2, False), ('lot', 11, 0, 0, False), ('shop', 9, 2, 0, False), ('house', 6.8, 3, 7, False), ('shop', 8.5, 2, 3, False), ('shop', 9, 3, 6, True), ('house', 6.6, 2, 4, False)])
    run(1, Y0, CX0, [('shop', 9.5, 4, 0, True), ('house', 6.8, 3, 1, False), ('shop', 9, 4, 3, False), ('cast', 11, 4, 5, False), ('shop', 8.5, 5, 2, True), ('house', 6.8, 3, 8, False), ('shop', 9.5, 4, 7, False), ('cast', 12, 4, 9, False), ('shop', 9, 4, 4, True), ('house', 6.8, 3, 11, False), ('house', 6.8, 3, 6, False), ('shop', 9.5, 5, 10, True)])
    run(1, CX1, Y1, [('cast', 12, 4, 1, False), ('shop', 9, 4, 6, True), ('house', 6.8, 3, 4, False), ('shop', 9.5, 4, 8, True), ('shop', 9, 3, 11, False), ('cast', 11, 4, 2, False), ('house', 6.8, 3, 3, False), ('shop', 9, 5, 5, True)])
    # side streets: plain rows closing the view
    for y, face in ((CX0, 1), (CX1, -1), (Y1 + 13, -1)):
        for s in (-1, 1):
            x = FX + 13.0
            for i, fl in enumerate((3, 4, 3)):
                w = 11; xa = s * x; F = Frame((xa if (face > 0) == (s < 0) else xa + s * w, y, 0), ((1 if face < 0 else -1), 0, 0)); 
                if face < 0: F = Frame((min(xa, xa + s * w), y, 0), (1, 0, 0))
                else: F = Frame((max(xa, xa + s * w), y, 0), (-1, 0, 0))
                building(F, w, fl - (s < 0), 9, 'house', i * 2 + (s > 0) + 1, None, False, base=.0); x += w
    # view stop past the end junction
    for s, fl, k in ((-1, 4, 0), (1, 5, 1)):
        y = Y1 + 13
        for i in range(4): w = 12; building(Frame((s * FX, y if s < 0 else y + w, 0), (0, 1 if s < 0 else -1, 0)), w, fl - (i % 2), 13, 'cast' if (i + k) % 3 == 0 else 'house', i * 3 + k + 1, None, False); y += w
    pickle.dump(dict(LM=LM, DT=DT, CH=CH, PROPS=PROPS), open(SCRATCH + '/street.pkl', 'wb'))
    from collections import Counter
    print('LM quads', len(LM), 'DT quads', len(DT), 'tris', 2 * (len(LM) + len(DT))); print(Counter(d[2] for d in DT)); print('chart Mpx', sum(w * h * d * d for w, h, d in CH) / 1e6)
if __name__ == '__main__': main()

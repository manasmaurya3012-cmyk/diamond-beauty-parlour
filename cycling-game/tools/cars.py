"""Parametric cars: lofted shell + boolean wheel arches + view-projected detail atlas."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *; from bl import *
from PIL import Image, ImageDraw, ImageFilter
A = 1024; SS = 2
R_SIDE = (0, 0, 1024, 352); R_TOP = (0, 356, 1024, 396); R_F = (0, 756, 508, 264); R_B = (514, 756, 508, 264)
RHS = dict(sedan=1.1, suv=1.75, hatch=1.1, van=2.25)
def crv(pts):
    x = np.array([p[0] for p in pts], 'f8'); y = np.array([p[1] for p in pts], 'f8'); h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x)); m[1:-1] = np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / np.where(d[:-1] + d[1:] == 0, 1, d[:-1] + d[1:]), 0); m[0] = d[0]; m[-1] = d[-1]
    def f(t):
        t = np.clip(t, x[0], x[-1]); i = np.clip(np.searchsorted(x, t) - 1, 0, len(h) - 1); s = (t - x[i]) / h[i]
        return (2 * s**3 - 3 * s**2 + 1) * y[i] + (s**3 - 2 * s**2 + s) * h[i] * m[i] + (-2 * s**3 + 3 * s**2) * y[i + 1] + (s**3 - s**2) * h[i] * m[i + 1]
    return f
SPEC = dict(
 sedan=dict(L=4.75, W=1.84, wb=2.80, fo=.90, wr=.335, zb=.20, top=[(-2.37, .92), (-2.2, 1.02), (-1.62, 1.08), (-.95, 1.38), (-.25, 1.455), (.35, 1.41), (1.12, 1.02), (1.75, .90), (2.2, .76), (2.37, .62)], belt=[(-2.37, .86), (-1.6, .97), (0, .94), (1.1, .92), (2.0, .80), (2.37, .60)], win=(-1.42, 1.02), pil=(-.18,), doors=(-1.02, -.14, .86), tum=.23),
 suv=dict(L=4.65, W=1.90, wb=2.70, fo=.92, wr=.365, zb=.27, top=[(-2.32, 1.0), (-2.22, 1.25), (-1.95, 1.60), (-1.3, 1.69), (-.2, 1.72), (.35, 1.67), (1.05, 1.16), (1.7, 1.06), (2.15, .94), (2.32, .75)], belt=[(-2.32, .98), (-1.6, 1.10), (0, 1.06), (1.05, 1.04), (2.0, .92), (2.32, .72)], win=(-1.98, .98), pil=(-1.18, -.16), doors=(-1.08, -.12, .86), tum=.20),
 hatch=dict(L=4.05, W=1.76, wb=2.55, fo=.80, wr=.32, zb=.20, top=[(-2.02, .85), (-1.95, 1.05), (-1.55, 1.36), (-.9, 1.48), (-.1, 1.50), (.4, 1.44), (1.08, 1.02), (1.6, .90), (1.9, .78), (2.02, .62)], belt=[(-2.02, .84), (-1.4, .99), (0, .94), (1.0, .92), (1.75, .80), (2.02, .60)], win=(-1.45, .98), pil=(-.95, -.10), doors=(-.90, -.06, .82), tum=.20),
 van=dict(L=5.3, W=2.00, wb=3.25, fo=.92, wr=.35, zb=.26, top=[(-2.65, 1.86), (-2.55, 2.08), (-2.3, 2.14), (-.5, 2.17), (1.0, 2.12), (1.35, 1.95), (1.95, 1.27), (2.3, 1.12), (2.55, .98), (2.65, .75)], belt=[(-2.65, 1.25), (-1.6, 1.28), (.6, 1.25), (1.5, 1.20), (2.3, 1.0), (2.65, .72)], win=(.62, 1.80), pil=(), doors=(-.95, .52, 1.55), tum=.10),
)
def build(kind, taxi=False, wheels=True):
    c = SPEC[kind]; L, W = c['L'], c['W']; hl = L / 2; zt, zbelt = crv(c['top']), crv(c['belt'])
    ny = 50; t = np.linspace(-1, 1, ny); ys = hl * np.sign(t) * (1 - (1 - np.abs(t)) ** 1.35) ; ys[0], ys[-1] = -hl, hl
    def hw(y): # plan half width, rounded corners
        e = np.clip((np.abs(y) - (hl - .55)) / .55, 0, 1); return W / 2 * (1 - (.07 if kind == 'van' and y < 0 else .26) * e ** 2.6) * (1 - .015 * (y / hl) ** 2)
    def endin(z, y):                                     # nose/tail lean and rounding with height
        e = np.clip((np.abs(y) - (hl - .30)) / .30, 0, 1); k = np.clip((z - .52) / .5, -1, 1.1); return e * (.10 * k * k + .02 * k) * (.12 if kind == 'van' and y < 0 else 1)
    na, nb, nc = 9, 6, 5; V = []
    axF, axR = hl - c['fo'], hl - c['fo'] - c['wb']
    for y in ys:
        w = hw(y); T = zt(y); B = min(zbelt(y), T - .015); zb = c['zb'] + .10 * np.clip((abs(y) - (hl - .5)) / .5, 0, 1) ** 2; row = []
        g = np.clip((T - B - .08) / .35, 0, 1)
        for i in range(na):                               # sill -> belt
            s = i / (na - 1); z = zb + (B - zb) * s; prof = 1 - .085 * (1 - s) ** 3 * 1.6 - .05 * max(0, s - .62) ** 1.5 * 2.2 + .012 * np.exp(-((s - .66) / .05) ** 2) - .012 * np.exp(-((s - .32) / .10) ** 2)
            row.append((w * prof, z))
        w0 = row[-1][0]; wt = w0 - .03 - c['tum'] * g * np.clip((T - B) / .5, 0, 1)
        for i in range(1, nb + 1):                        # belt -> roof edge
            s = i / nb; z = B + (T - .055 * g - .012 - B) * s; x = w0 + (wt - w0) * (s ** 1.25) - .02 * g * min(1, s * 6); row.append((x, z))
        x1, z1 = row[-1]
        for i in range(1, nc + 1):
            a = i / nc; row.append((x1 * (1 - a) ** .9 if i < nc else 0, z1 + (T - z1) * (1 - (1 - a) ** 2.6)))
        V.append([(x, y - np.sign(y) * endin(z, y), z) for x, z in row])
    V = np.array(V); nz = V.shape[1]
    bm = bmesh.new(); vr = [[bm.verts.new(p) for p in r] for r in V]; vl = [[(vr[i][j] if j == nz - 1 else bm.verts.new((-p[0], p[1], p[2]))) for j, p in enumerate(r)] for i, r in enumerate(V)]
    for i in range(ny - 1):
        for j in range(nz - 1): bm.faces.new((vr[i][j], vr[i + 1][j], vr[i + 1][j + 1], vr[i][j + 1])); bm.faces.new(tuple(dict.fromkeys((vl[i][j], vl[i][j + 1], vl[i + 1][j + 1], vl[i + 1][j]))))
        bm.faces.new((vr[i][0], vl[i][0], vl[i + 1][0], vr[i + 1][0]))
    for k in (0, ny - 1): 
        for j in range(nz - 1): bm.faces.new(tuple(dict.fromkeys((vr[k][j], vr[k][j + 1], vl[k][j + 1], vl[k][j]))))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); body = from_bm('body', bm, 'car')
    pass
    for ay in (axF, axR):
        for s in (1, -1):
            cut = lathe([(0, 0), (c['wr'] + .055, 0), (c['wr'] + .055, .36), (0, .36)], 'well', (s * (W / 2 - .30) - (.36 if s < 0 else 0) + (.0), ay, c['wr'] + .01), 'X', 28)
            m = body.modifiers.new('b', 'BOOLEAN'); m.object = cut; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; modify(body); bpy.data.objects.remove(cut)
    sharp(body, 38)
    # projected uv
    me = body.data; uv = (me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')).data; H0 = 352 / 1024 * (L + .08); sc = 1024 / (L + .08)
    def P(rect, u, v): return ((rect[0] + u) / A, 1 - (rect[1] + v) / A)
    names = [m.name for m in me.materials]
    for p in me.polygons:
        n = p.normal; w = names[p.material_index] == 'well' if len(names) > 1 else False
        for li in p.loop_indices:
            q = me.vertices[me.loops[li].vertex_index].co
            if abs(n.x) > .62: uv[li].uv = P(R_SIDE, (q.y + L / 2 + .04) * sc, 350 - q.z * sc * (1 if kind != 'van' else .8))
            elif not w and ((n.y > .70 and p.center.z < float(zbelt(L / 2 - .25)) + .12) or (n.y < (-.72 if kind in ('sedan', 'hatch') else -.42) and p.center.y < -L / 2 + .7)): r = R_F if n.y > 0 else R_B; uv[li].uv = P(r, 254 + q.x * (-1 if n.y > 0 else 1) * 508 / 2.06, 262 - q.z * 262 / (1.1 if n.y > 0 else RHS[kind]))
            elif n.z > 0: uv[li].uv = P(R_TOP, (q.y + L / 2 + .04) * sc, 198 + q.x * 396 / 2.1)
            else: uv[li].uv = P(R_SIDE, 3, 349)
    obs = [body]
    # trims, mirrors, handles, wheels
    for s in (1, -1):
        my = c['win'][1] - (.22 if kind != 'van' else .1); mz = float(zbelt(my)) + .09; mx = s * (hw(my) + .04)
        o = box((.16, .10, .125), (mx + s * .06, my, mz), 'trimP', .032, 3); obs.append(o); obs.append(box((.12, .012, .09), (mx + s * .062, my - .048, mz), 'chrome', .004, 1))
        for d in c['doors'][:2]: obs.append(box((.022, .20, .028), (s * (hw(d + .16) * 1.0 - .004), d + .17, float(zbelt(d)) - .115), 'trimP', .009, 2))
        for ay in (axF, axR) if wheels else ():
            r = c['wr']; x = s * (W / 2 - .125); o = []
            o.append(lathe([(r * .70, -.10), (r * .93, -.105), (r, -.075), (r, .075), (r * .93, .105), (r * .70, .10)], 'tyre', (x, ay, r), 'X', 22))
            o.append(lathe([(r * .70, .100), (r * .66, .092), (r * .64, .02), (.05, .01), (0, .01)] if s > 0 else [(0, -.01), (.05, -.01), (r * .64, -.02), (r * .66, -.092), (r * .70, -.100)], 'dark', (x, ay, r), 'X', 16))
            for k in range(10):
                a = k / 10 * 6.2832 + (.10 if k % 2 else -.10) + .2; b = (k // 2) * 2 / 10 * 6.2832 + .3
                o.append(tube([(x + s * .072, ay + .03 * math.cos(b), r + .03 * math.sin(b)), (x + s * .078, ay + r * .4 * math.cos(a), r + r * .4 * math.sin(a)), (x + s * .092, ay + r * .67 * math.cos(a), r + r * .67 * math.sin(a))], .019, 'rim', 4, 1))
            o.append(lathe([(.045, 0), (.04, s * .012), (0, s * .014)], 'rim', (x + s * .075, ay, r), 'X', 12)); obs += o
    if taxi: obs += [box((.52, .17, .13), (0, -.25, float(zt(-.25)) + .07), 'taxi', .03, 3)]
    obs.append(box((W * .8, L * .86, .02), (0, 0, c['zb'] + .02), 'dark', 0))
    car = join(obs, kind + ('_taxi' if taxi else '')); return car, c, (sc, zt, zbelt, hw)

def atlas(kind, c, fn, taxi=False):
    """RGB = colour (paint = white, tinted in shader), second image: R paint mask, G roughness, B metalness"""
    sc, zt, zbelt, hw = fn; N = A * SS; L = c['L']; im = Image.new('RGB', (N, N), (255, 255, 255)); mr = Image.new('RGB', (N, N), (255, 74, 0)); d = ImageDraw.Draw(im); m = ImageDraw.Draw(mr); vs = 1 if kind != 'van' else .8
    def poly(pts, col, rm): pts = [(x * SS, y * SS) for x, y in pts]; d.polygon(pts, fill=col); m.polygon(pts, fill=rm)
    def line(pts, col, w, rm=None): 
        pts = [(x * SS, y * SS) for x, y in pts]; d.line(pts, fill=col, width=int(w * SS), joint='curve')
        if rm: m.line(pts, fill=rm, width=int(w * SS), joint='curve')
    S = lambda y, z: (R_SIDE[0] + (y + L / 2 + .04) * sc, R_SIDE[1] + 350 - z * sc * vs)
    T = lambda y, x: (R_TOP[0] + (y + L / 2 + .04) * sc, R_TOP[1] + 198 + x * 396 / 2.1)
    F = lambda x, z: (R_F[0] + 254 + x * 508 / 2.06, R_F[1] + 262 - z * 262 / 1.1)
    Bk = lambda x, z: (R_B[0] + 254 + x * 508 / 2.06, R_B[1] + 262 - z * 262 / RHS[kind])
    GL, GR = (13, 16, 18), (0, 12, 0); BK, BR = (14, 14, 15), (0, 150, 0); SEAM = (62, 62, 64)
    # lower cladding
    poly([S(-L / 2, 0), S(L / 2, 0), S(L / 2, c['zb'] + .06), S(-L / 2, c['zb'] + .06)], BK, BR)
    # side glass
    y0, y1 = c['win']; yy = np.linspace(y0, y1, 40); up = [(y, min(float(zt(y)) - .085, 9)) for y in yy]; lo = [(y, float(zbelt(y)) + .028) for y in yy]
    ok = [(u, l) for u, l in zip(up, lo) if u[1] > l[1] + .01]; ring = [S(*u) for u, _ in ok] + [S(*l) for _, l in ok[::-1]]
    poly(ring, GL, GR); line(ring + ring[:1], (20, 20, 21), 3.2, BR); line([S(*l) for _, l in ok], (190, 190, 192), 2.2, (0, 50, 235))
    for p in c['pil']: poly([S(p - .035, float(zbelt(p)) + .02), S(p + .035, float(zbelt(p)) + .02), S(p + .02, float(zt(p)) - .07), S(p - .04, float(zt(p)) - .07)], (18, 18, 19), (0, 60, 0))
    for k, y in enumerate(c['doors']):
        b = float(zbelt(y)) + .02; line([S(y, b), S(y - .01, .62), S(y + (.12 if k == 0 else 0), c['zb'] + .12)], SEAM, 1.6)
    line([S(c['doors'][0] + .1, c['zb'] + .12), S(c['doors'][-1], c['zb'] + .12)], SEAM, 1.6)
    line([S(-L / 2 + .55, .36), S(-L / 2 + .62, .70), S(-L / 2 + .30, .78), S(-L / 2, .78)], SEAM, 1.3); line([S(L / 2 - .52, .40), S(L / 2 - .50, .66), S(L / 2 - .3, .72)], SEAM, 1.3)
    zh = float(zbelt(L / 2 - .28)) - .03; zr = float(zbelt(-L / 2 + .25)) - .06
    poly([S(L / 2 - .02, zh - .13), S(L / 2 - .42, zh + .03), S(L / 2 - .30, zh + .045), S(L / 2 - .02, zh)], (205, 212, 218), (0, 20, 60))
    poly([S(-L / 2, zr - .12), S(-L / 2 + .30, zr - .02), S(-L / 2 + .27, zr + .05), S(-L / 2, zr + .05)], (120, 8, 8), (0, 26, 0))
    # top: windscreen, backlight, bonnet lines, sunroof
    def wpoly(a, b, wa, wb): return [T(a, -wa), T(a, wa), T(b, wb), T(b, -wb)]
    roofF = {'sedan': .30, 'suv': .34, 'hatch': .38, 'van': 1.22}[kind]; cowl = {'sedan': 1.10, 'suv': 1.04, 'hatch': 1.06, 'van': 1.93}[kind]
    poly(wpoly(roofF, cowl, .56, .70), GL, GR); line(wpoly(roofF, cowl, .56, .70) + wpoly(roofF, cowl, .56, .70)[:1], (16, 16, 17), 4, BR); poly(wpoly(cowl - .01, cowl + .07, .70, .72), BK, BR)
    rb = {'sedan': (-1.60, -.98, .66, .55), 'suv': None, 'hatch': (-1.90, -1.52, .60, .54), 'van': None}[kind]
    if rb: poly(wpoly(*rb), GL, GR); line(wpoly(*rb) + wpoly(*rb)[:1], (16, 16, 17), 4, BR)
    if kind != 'van': poly(wpoly(-.62, .02, .36, .38), (15, 17, 19), GR)
    line([T(cowl + .07, -.76), T(L / 2 - .30, -.64), T(L / 2 - .16, 0), T(L / 2 - .30, .64), T(cowl + .07, .76)], SEAM, 1.5)
    for s in (1, -1): line([T(cowl + .1, .45 * s), T(L / 2 - .3, .30 * s)], (228, 228, 228), 3)
    if kind == 'sedan': line([T(-1.66, -.68), T(-1.66, .68), T(-L / 2 + .06, .66)], SEAM, 1.5); line([T(-1.66, -.68), T(-L / 2 + .06, -.66)], SEAM, 1.5)
    # front
    zc = .55; poly([F(-.55, zc + .10), F(.55, zc + .10), F(.47, zc - .10), F(-.47, zc - .10)], (10, 10, 11), BR)
    for k in range(5): line([F(-.53 + .01 * k, zc + .075 - .038 * k), F(.53 - .01 * k, zc + .075 - .038 * k)], (120, 122, 125), 1.6, (0, 60, 230))
    line([F(-.55, zc + .10), F(.55, zc + .10), F(.47, zc - .10), F(-.47, zc - .10), F(-.55, zc + .10)], (190, 192, 195), 2.4, (0, 45, 240))
    d.ellipse([a * SS for a in (F(-.055, zc + .055) + F(.055, zc - .055))], fill=(200, 202, 205)); m.ellipse([a * SS for a in (F(-.055, zc + .055) + F(.055, zc - .055))], fill=(0, 40, 240))
    for s in (1, -1):
        hp = [F(s * .60, zc + .07), F(s * .92, zc + .13), F(s * .94, zc + .02), F(s * .64, zc - .01)]; poly(hp, (60, 64, 70), (0, 14, 40)); 
        for q in (.70, .82): d.ellipse([a * SS for a in (*F(s * q - .042, zc + .095), *F(s * q + .042, zc + .012))], fill=(232, 236, 240))
        poly([F(s * .66, .30), F(s * .86, .33), F(s * .86, .27), F(s * .68, .24)], BK, BR)
    poly([F(-.62, .34), F(.62, .34), F(.52, .20), F(-.52, .20)], BK, BR); poly([F(-1, .22), F(1, .22), F(1, 0), F(-1, 0)], BK, BR)
    poly([F(-.155, .44), F(.155, .44), F(.155, .36), F(-.155, .36)], (222, 214, 178), (0, 120, 0))
    # rear
    zq = {'van': 1.0, 'suv': .90}.get(kind, .74)
    for s in (1, -1):
        lp = [(.48, zq + .05), (.95, zq + .09), (.95, zq - .09), (.56, zq - .06)] if kind in ('sedan', 'hatch') else [(.70, zq + .10), (.96, zq + .13), (.96, zq - .16), (.76, zq - .10)] if kind == 'suv' else [(.78, 1.25), (1.0, 1.25), (1.0, .75), (.78, .75)]
        poly([Bk(s * a, b) for a, b in lp], (128, 9, 8), (0, 24, 0)); x0 = .72 if kind != 'van' else .88; poly([Bk(s * (x0 - .05), zq + .03), Bk(s * (x0 + .05), zq + .035), Bk(s * (x0 + .05), zq - .015), Bk(s * (x0 - .05), zq - .015)], (215, 205, 200), (0, 24, 0))
    if kind in ('van', 'suv'): a, b = (.75, 1.25) if kind == 'van' else (zq - .16, zq + .13); poly([S(-L / 2 - .04, a), S(-L / 2 + (.07 if kind == 'van' else .15), a), S(-L / 2 + (.05 if kind == 'van' else .11), b), S(-L / 2 - .04, b)], (128, 9, 8), (0, 24, 0))
    if kind == 'suv': g_ = [Bk(-.70, 1.13), Bk(.70, 1.13), Bk(.58, 1.52), Bk(-.58, 1.52)]; poly(g_, GL, GR); line(g_ + g_[:1], (16, 16, 17), 4, BR)
    if kind == 'van': poly([Bk(-.74, 1.9), Bk(-.05, 1.9), Bk(-.05, 1.35), Bk(-.74, 1.35)], GL, GR); poly([Bk(.74, 1.9), Bk(.05, 1.9), Bk(.05, 1.35), Bk(.74, 1.35)], GL, GR); line([Bk(0, 2.0), Bk(0, .5)], SEAM, 2)
    else: line([Bk(-.5, zq - .16), Bk(.5, zq - .16)], SEAM, 1.4); line([Bk(-.44, zq + .02), Bk(.44, zq + .02)], (200, 200, 202), 2.4, (0, 45, 240))
    pz = zq - .11 if kind != 'van' else .62; poly([Bk(-.155, pz + .05), Bk(.155, pz + .05), Bk(.155, pz - .045), Bk(-.155, pz - .045)], (226, 218, 184), (0, 120, 0))
    poly([Bk(-1, .33), Bk(1, .33), Bk(1, 0), Bk(-1, 0)], BK, BR)
    from PIL import ImageFont; f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 17 * SS)
    tx = {'sedan': 'GLH 4127', 'suv': 'NVK 8802', 'hatch': 'EMB 3965', 'van': 'TRQ 5510'}[kind]
    for c_, r in ((F(0, .40), 1), (Bk(0, pz), 1)): d.text((c_[0] * SS, c_[1] * SS), tx, font=f, fill=(28, 36, 74), anchor='mm')
    if taxi:
        f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26 * SS); q = S(.36, .70); d.text((q[0] * SS, q[1] * SS), 'CITY CAB', font=f2, fill=(20, 20, 20), anchor='mm')
        for i in range(26):
            for j in range(2):
                if (i + j) % 2 == 0: poly([S(-1.0 + i * .07, .56 - j * .05), S(-.93 + i * .07, .56 - j * .05), S(-.93 + i * .07, .51 - j * .05), S(-1.0 + i * .07, .51 - j * .05)], (22, 22, 22), (0, 80, 0))
    # road dust towards the sills, baked as slight darkening
    a = np.asarray(im.resize((A, A), Image.LANCZOS)).astype('f4'); r = np.asarray(mr.resize((A, A), Image.LANCZOS)).astype('f4')
    rng = np.random.default_rng(3); nz = np.asarray(Image.fromarray((rng.random((A, A)) * 255).astype('u1')).filter(ImageFilter.GaussianBlur(9))).astype('f4'); nz = (nz - nz.mean()) / nz.std()
    zz = np.zeros((A, A)); zz[:352] = np.clip(1 - (350 - np.arange(352)) / (.62 * sc * vs), 0, 1)[:, None]; zz[756:1020] = np.clip(1 - (262 - np.arange(264)) / 170, 0, 1)[:, None]
    k = np.clip(zz ** 1.5 * (.75 + .2 * nz), 0, 1)[..., None]; a = a * (1 - k * .38) + np.array([80, 74, 66]) * k * .38; r[..., 1] = np.clip(r[..., 1] + k[..., 0] * 120 + 4 * nz, 5, 255); r[..., 0] *= 1 - k[..., 0] * .5
    nm = kind + ('_taxi' if taxi else ''); Image.fromarray(a.clip(0, 255).astype('u1')).save(OUT + f'car_{nm}.webp', quality=86); Image.fromarray(r.clip(0, 255).astype('u1')).save(OUT + f'car_{nm}_m.webp', quality=88)
if __name__ == '__main__':
    reset(); g = GLB(); L = []
    for k, tx in (('sedan', False), ('suv', False), ('hatch', False), ('van', False), ('sedan', True)):
        car, c, fn = build(k, tx); atlas(k, c, fn, tx); L.append(car)
        for o in L[:-1]: o.hide_render = True
        bake_ao([car], .5, 32); a = arrays(car, color='AO'); pr = []; t = 0
        for m, d in a.items():
            cols, ix = weld([zup2yup(d['p']), zup2yup(d['n']), d['uv'] * [1, -1] + [0, 1], d['c']]); t += len(ix) // 3; pr.append(g.prim(m, cols[0], cols[1], ix, cols[2], color=cols[3]))
        g.node(car.name, pr); print(car.name, t, {m: len(d['p']) // 3 for m, d in a.items()})
    g.save(SCRATCH + '/cars_raw.glb'); bpy.ops.wm.save_as_mainfile(filepath=SCRATCH + '/cars.blend')

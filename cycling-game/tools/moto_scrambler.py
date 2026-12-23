# Retro street scrambler "DHOOL 350": round lamp, mustard tank, finned single, block tyres, two springs at the back. Read by moto.py
AY, BY, RW, RAKE = .74, -.70, .325, math.radians(25.5); FD = V3((0, -math.sin(RAKE), math.cos(RAKE))); AXF = V3((0, AY, RW)); fork = lambda t, x=0.: AXF + FD * t + V3((x, 0, 0)); FX = .098
S, TW, TH = .00057, 2048, 1024      # metres per texel, picture
def side_uv(y0, z1, ur, ul, v0, wide):      # places seen from the side; the two sides have their own piece of the picture
    def f(P, N): d = (P[:, 1] - y0) / S; r = P[:, 0] >= 0; return np.stack([np.where(r, ur + d, ul + wide - d) / TW, (v0 + (z1 - P[:, 2]) / S) / TH], 1)
    return f
TANK_UV = side_uv(-.16, 1.040, 0, 1024, 0, 1024); PANEL_UV = side_uv(-.47, .765, 0, 640, 520, 640)
def paint():
    MUS, INK, CREAM = (216, 146, 22), (17, 17, 18), (238, 226, 196); C = Image.new('RGB', (TW, TH), MUS); R = Image.new('L', (TW, TH), 24); d, r = ImageDraw.Draw(C), ImageDraw.Draw(R)
    for k, u0 in ((1, 0), (-1, 1024)):
        X = lambda y: u0 + ((y + .16) / S if k > 0 else 1024 - (y + .16) / S); Z = lambda z: (1.040 - z) / S
        T = Image.new('L', (TW, TH), 0); t = ImageDraw.Draw(T); lo = [(.45, .845), (.33, .838), (.20, .826), (.08, .815), (-.04, .812), (-.18, .820)]; f = lambda o: [(X(y), Z(z + o)) for y, z in lo]
        t.polygon(f(0) + [(X(-.18), Z(.70)), (X(.45), Z(.70))], fill=255); C.paste(INK, mask=T.filter(ImageFilter.GaussianBlur(.7)))
        for o, w, c in ((.0085, 4, CREAM), (.0155, 7, INK)): d.line(f(o), fill=c, width=w, joint='curve')
        w = word('DHOOL', 78, .0, 9); x, y = int(X(.145) - w.width / 2), int(Z(.945) - w.height / 2); C.paste(INK, (x, y), w); w2 = word('KESAR BAY MOTOR WORKS', 15, 0, 3); C.paste(INK, (int(X(.145) - w2.width / 2), y + w.height + 14), w2)
        cx, cy = X(.335), Z(.925); d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], fill=INK); d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=CREAM); d.ellipse([cx - 15, cy - 22, cx + 15, cy + 8], fill=(196, 70, 24))      # a sun over dunes
        for j, q in enumerate((0, 11)): d.pieslice([cx - 34, cy - 34, cx + 34, cy + 34], 12 + q, 168 - q, fill=((150, 96, 30), INK)[j]) if j == 0 else d.chord([cx - 34, cy - 34, cx + 34, cy + 34], 38, 142, fill=INK)
        P0 = 0 if k > 0 else 640; XP = lambda y: P0 + ((y + .47) / S if k > 0 else 640 - (y + .47) / S); ZP = lambda z: 520 + (.765 - z) / S; box_ = [P0, 516, P0 + 640, 904]; d.rectangle(box_, fill=(24, 24, 25)); r.rectangle(box_, fill=120)
        w = word('350', 74, .18, 2); x, y = int(XP(-.255) - w.width / 2), int(ZP(.672) - w.height / 2); C.paste(MUS, (x, y), w); w = word('STREET SCRAMBLER', 15, 0, 3); C.paste(CREAM, (int(XP(-.262) - w.width / 2), y + 92), w)
    # clock: dial with numbers; the hand and the figures the game would need are not drawn, it shows a parked machine at rest
    d.rectangle([1280, 516, 2047, 904], fill=(20, 20, 20)); r.rectangle([1280, 516, 2047, 904], fill=130); cx, cy = 1408, 644; d.ellipse([cx - 122, cy - 122, cx + 122, cy + 122], fill=(8, 9, 10)); r.ellipse([cx - 122, cy - 122, cx + 122, cy + 122], fill=16)
    for i in range(0, 61): a = math.radians(140 + i * 260 / 60); q = 98 if i % 6 else 88; d.line([cx + 108 * math.cos(a), cy + 108 * math.sin(a), cx + q * math.cos(a), cy + q * math.sin(a)], fill=(225, 70, 40) if i > 50 else (236, 236, 230), width=2 if i % 6 else 4)
    f = ImageFont.truetype(FONT, 22)
    for i in range(0, 11): a = math.radians(140 + i * 26); d.text((cx + 70 * math.cos(a), cy + 70 * math.sin(a)), str(i), font=f, fill=(236, 236, 230), anchor='mm')
    d.rounded_rectangle([cx - 46, cy + 18, cx + 46, cy + 58], 6, fill=(96, 132, 128)); d.text((cx, cy + 38), '350', font=ImageFont.truetype(FONT, 30), fill=(10, 24, 20), anchor='mm'); a = math.radians(140 + 26 * 1.3); d.line([cx, cy, cx + 92 * math.cos(a), cy + 92 * math.sin(a)], fill=(235, 96, 30), width=6); d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=(30, 30, 30))
    d.rounded_rectangle([1540, 524, 1860, 700], 16, fill=(232, 190, 40)); r.rectangle([1536, 520, 1864, 704], fill=90); d.rounded_rectangle([1550, 534, 1850, 690], 12, outline=INK, width=5); f = ImageFont.truetype(FONT, 58); d.text((1700, 582), 'KB 35', font=f, fill=INK, anchor='mm'); d.text((1700, 646), 'DHOOL', font=ImageFont.truetype(FONT, 40), fill=INK, anchor='mm')
    C.save(os.path.join(OUT, NAME + '.webp'), quality=92, method=6); M = Image.merge('RGB', (Image.new('L', R.size, 0), R, Image.new('L', R.size, 0))); M.resize((1024, 512), Image.BOX).save(os.path.join(OUT, NAME + '_m.webp'), quality=88, method=6)
rect_uv = lambda c, ex, ey, u, v, w, h: (lambda P, N: np.stack([(u + w * (.5 + (P - np.array(c)) @ np.array(ex))) / TW, (v + h * (.5 - (P - np.array(c)) @ np.array(ey))) / TH], 1))

def build():
    B = 'body'; ENG, FIN = CASTB, col(.045, .045, .048, .5)
    # ---- wheels: block tyres on ten-spoke cast rims
    tyre('wf', AY, RW, .059, .212, 26); tyre('wr', BY, RW, .073, .212, 26)
    for n, y, w in (('wf', AY, .042), ('wr', BY, .053)):
        rimx(n, y, RW, .216, w, SATIN, GOLD); bm_put(n, ringx([(.0, -.040), (.030, -.040), (.034, -.030), (.026, -.012), (.026, .012), (.034, .030), (.030, .040), (0, .040)], sg(24, 10), 0, y, RW), SATIN, uv=(LACQ, 0))
        for i in range(5):
            a = i * TAU / 5
            for s in (-1, 1): spoke(n, y, RW, .026, .202, a + s * .07, a + s * .30, s * .012, s * .004, .015, .0095, .015, .010, SATIN)
    disc('wf', AY, RW, -.062, .150, .108, .0022, .040, 6, GOLD); disc('wr', BY, RW, .062, .120, .085, .0022, .036, 5, SATIN)
    if FINE: bm_put('wf', ringx([(.040, -.054), (.052, -.054), (.052, -.050), (.040, -.050)], 40, 0, AY, RW), STEEL); [bolt('wf', (-.0645, AY + .034 * math.sin(a), RW + .034 * math.cos(a)), (-1, 0, 0), .005) for a in np.arange(6) * TAU / 6 + .5]; [bolt('wr', (.0645, BY + .031 * math.sin(a), RW + .031 * math.cos(a)), (1, 0, 0), .005) for a in np.arange(5) * TAU / 5 + .5]
    # ---- lower half of the fork: bright tubes, axle clamps, caliper, mudguard. It slides
    L = 'lower'
    for s in (-1, 1):
        bm_put(L, rod(fork(.030, s * FX), fork(.42, s * FX), [(.0195, 0), (.0195, 1)], 18), CHR); bm_put(L, rod(fork(-.030, s * FX), fork(.075, s * FX), [(.020, 0), (.028, .10), (.029, .45), (.025, .60), (.025, .92), (.022, 1)], 16), SATIN, uv=(CAST, 0)); bm_put(L, cyl(AXF + V3((s * .080, 0, 0)), AXF + V3((s * .128, 0, 0)), .016, 14, .002), STEEL); bm_put(L, cyl(AXF + V3((s * .124, 0, 0)), AXF + V3((s * .131, 0, 0)), .011, 6), GOLD)
        if FINE: bolt(L, fork(-.012, s * FX) + V3((0, .022, 0)), (0, 1, 0), .005); bolt(L, fork(.006, s * FX) + V3((0, .024, 0)), (0, 1, 0), .005)
        bm_put(L, tube([fork(.14, s * FX), V3((s * .088, .575, .60)), V3((s * .066, .52, .665))], .0055, sg(7, 4), sg(4, 2)), BLK); bm_put(L, tube([fork(.09, s * FX), V3((s * .096, .73, .56)), V3((s * .067, .79, .665))], .0055, sg(7, 4), sg(4, 2)), BLK)
    ca = V3((-.062, AY - .118, RW + .068)); [bm_put(L, box(ca + V3((-.030, -j * .0045, j * .0078)), (.004, .040, .005), .001, 1, Matrix.Rotation(-.52, 4, 'X')), DARK) for j in (-6, 0, 6)] if FINE else None; bm_put(L, box(ca, (.058, .056, .118), .012, 2, Matrix.Rotation(-.52, 4, 'X')), GOLD, uv=(CAST, 0)); bm_put(L, box(ca + V3((.026, .028, -.010)), (.018, .05, .085), .005, 1, Matrix.Rotation(-.52, 4, 'X')), SATIN)
    if FINE:
        for j in (-1, 1): bm_put(L, cyl(ca + V3((-.027, -j * .018, j * .031)), ca + V3((-.034, -j * .018, j * .031)), .0165, 16, .002), SATIN)
    G = []; n = sg(20, 8)
    for i in range(n): a = -.92 + 1.62 * i / (n - 1); q = RW + .030; e = .068 * min(1, (1 - abs(2 * i / (n - 1) - 1) ** 6) ** .35 + .55); G.append([(x * e, AY + math.sin(a) * (q - dz), RW + math.cos(a) * (q - dz)) for x, dz in ((-1, .034), (-.97, .016), (-.72, .003), (-.3, 0), (.3, 0), (.72, .003), (.97, .016), (1, .034), (.90, .034), (.68, .008), (.3, .004), (-.3, .004), (-.68, .008), (-.90, .034))])
    bm_put(L, solid(grid(G, caps=(1, 1))), BLK, uv=(LACQ, 0), ang=50)
    # ---- steering: outer tubes, clamps, bars, lamp, clock
    T = 'steer'
    for s in (-1, 1):
        bm_put(T, rod(fork(.335, s * FX), fork(.755, s * FX), [(.0215, 0), (.0285, .012), (.0285, .30), (.0265, .33), (.0265, .985), (.022, 1)], 20), SATIN, uv=(LACQ, 0)); bm_put(T, rod(fork(.745, s * FX), fork(.768, s * FX), [(.020, 0), (.020, .6), (.014, .75), (.014, 1)], 6), GOLD)
        if FINE: bm_put(T, rod(fork(.337, s * FX), fork(.350, s * FX), [(.029, 0), (.0305, .3), (.0305, .8), (.029, 1)], 20), GOLD)
    for t, h, k in ((.505, .030, SATIN), (.700, .020, SATIN)):      # clamps: plate between the tubes, wrapped round them
        c = fork(t) + V3((0, -.026, .004)); M = Matrix.Rotation(RAKE, 4, 'X'); bm_put(T, box(c, (.150, .074, h), .008, 1, M), k, uv=(CAST, 0))
        for s in (-1, 1): bm_put(T, rod(fork(t - h / 2, s * FX), fork(t + h / 2, s * FX), [(.034, 0), (.037, .15), (.037, .85), (.034, 1)], 20), k, uv=(CAST, 0)); bolt(T, fork(t, s * (FX - .024)) + V3((0, .036, 0)), (0, 1, 0), .005)
    st = fork(.745) + V3((0, -.036, 0)); bm_put(T, cyl(st - FD * .01, st + FD * .014, .019, 6, .002), ALU)
    BC = V3((0, .392, 1.055)); g0, g1 = V3((.262, .300, 1.118)), V3((.395, .246, 1.106)); half = [V3((0, .396, 1.056)), V3((.075, .396, 1.056)), V3((.135, .384, 1.082)), V3((.195, .345, 1.112)), V3((.262, .300, 1.118))]
    for s in (-1, 1):
        m = lambda p: V3((p[0] * s, p[1], p[2])); bm_put(T, tube([m(p) for p in half] + [m(g1)], .0125, sg(12, 6), sg(5, 2)), SATIN); grips(T, m(g0), m(g1), s); lever(T, m(g0.lerp(g1, -.12)) + V3((0, .004, -.004)), s, SATIN)
        bm_put(T, box(m(g0.lerp(g1, -.42)), (.044, .040, .040), .009, 1), BLK); bm_put(T, cyl(V3((s * .038, .394, 1.000)), V3((s * .038, .396, 1.046)), .013, 14, .002), SATIN); bm_put(T, box((s * .038, .396, 1.062), (.026, .040, .032), .008, 1), SATIN, uv=(CAST, 0))
        if FINE:
            for q in (-.014, .014): bolt(T, (s * .038, .396 + q, 1.077), (0, 0, 1), .0042)
            for j, c in ((0, col(.5, .02, .01, .4)), (1, col(.4, .4, .4, .5)), (2, col(.35, .22, .02, .5))): bm_put(T, box(m(g0.lerp(g1, -.42)) + V3((s * (j - 1) * .010, -.021, .006 - j * .006)), (.008, .006, .007), .0015, 1), c)
        mirror('mir' + 'LR'[s > 0], m((.205, .345, 1.116)), m((.345, .335, 1.262)), s); blinker(T, (s * .118, .485, .848), (s * .062, .006, 0), s, 1)
        bm_put(T, box((s * .100, .500, .885), (.012, .060, .070), .004, 1), SATIN)
    rs = V3((.205, .375, 1.128)); bm_put(T, cyl(rs, rs + V3((0, 0, .034)), .021, 16, .003), BLK); bm_put(T, cyl(rs + V3((0, 0, .034)), rs + V3((0, 0, .041)), .023, 16, .002), SATIN)      # brake fluid
    if FINE:
        bm_put(T, tube([(.20, .395, 1.118), (.13, .47, 1.03), (.06, .52, .97), (-.02, .50, .80), (-.055, .56, .62), (-.085, .625, .455)], .0045, 7, 6), RUB, uv=(RUBB, .1)); bm_put(T, tube([(-.21, .375, 1.105), (-.13, .46, 1.05), (-.05, .47, .97), (-.03, .40, .88)], .0042, 7, 6), RUB, uv=(RUBB, .1)); bm_put(T, tube([(.215, .355, 1.10), (.14, .45, 1.04), (.05, .46, .95), (.03, .39, .87)], .0042, 7, 6), RUB, uv=(RUBB, .1))
    HL = V3((0, .556, .902)); hd = V3((0, 1, -.05)).normalized(); M = along(HL, HL + hd); hs = sg(36, 14)      # lamp: bucket, rim, reflector, ring of light, projector
    bm_put(T, lathe([(0, -.090), (.030, -.088), (.062, -.074), (.082, -.045), (.089, -.010), (.089, .012)], hs, mx=M, cap=False), BLK, uv=(LACQ, 0)); bm_put(T, ringm([(.089, .006), (.0935, .010), (.0935, .024), (.087, .029), (.082, .024), (.082, .010)], hs, M), GOLD if False else BLK, uv=(LACQ, 0))
    bm_put(T, inward(lathe([(.082, .020), (.074, .000), (.054, -.022), (.036, -.030)], hs, mx=M, cap=False), HL + hd * .02), col(.20, .20, .205, .22, 1)); bm_put(T, ringm([(.078, .012), (.078, .019), (.0685, .019), (.0685, .012)], hs, M), WHITE, uv=(LAMP, .55)); bm_put(T, lathe([(.036, -.030), (.036, -.004), (.031, .002)], sg(24, 10), mx=M, cap=False), SATIN); bm_put(T, lathe([(.031, .001), (.024, .008), (.012, .0125), (0, .014)], sg(24, 10), mx=M), WHITE, uv=(LAMP, 1))
    bm_put(T, box(HL + V3((0, .006, 0)), (.140, .008, .0065), .002, 1), WHITE, uv=(LAMP, .55)) if False else None; bm_put('glass', inward(lathe([(.085, .021), (.070, .030), (.040, .037), (0, .040)], 30, mx=M, cap=False), HL + hd), WHITE)
    CK = V3((.0, .432, 1.098)); cd = V3((0, -.78, .62)).normalized(); M = along(CK, CK + cd); bm_put(T, lathe([(0, -.030), (.034, -.028), (.050, -.014), (.054, .004), (.054, .012), (.050, .015), (.049, .008)], sg(30, 12), mx=M, cap=False), BLK, uv=(LACQ, 0)); ex, ey = V3((1, 0, 0)), cd.cross(V3((1, 0, 0))); c0 = CK + cd * .009
    bm_put(T, lathe([(.0495, .0085), (0, .009)], sg(30, 12), mx=M), None, uv=rect_uv(c0, ex / .100, ey / .100, 1286, 522, 244, 244)); bm_put('glass', inward(lathe([(.050, .014), (.030, .017), (0, .018)], 24, mx=M, cap=False), CK + cd), WHITE)
    # ---- tank: a drop with hollows for the knees, a black band along its back, cap, ribbed pads
    R, f = rows_of([(.418, .040, .885, .915, .850, 2, 2), (.404, .090, .885, .950, .812, 2.2, 2.3), (.365, .132, .884, .990, .772, 2.3, 2.6), (.290, .164, .882, 1.022, .742, 2.4, 2.9), (.190, .174, .876, 1.030, .730, 2.4, 3.1), (.080, .160, .864, 1.016, .728, 2.4, 3.1), (-.020, .128, .848, .980, .732, 2.4, 2.9), (-.090, .100, .836, .934, .740, 2.3, 2.7), (-.135, .070, .828, .892, .758, 2.2, 2.4), (-.152, .030, .824, .850, .79, 2, 2)], sg(34, 11))
    bm_put(B, sweep(R, sg(44, 14), oval), None, uv=TANK_UV, ang=60)
    def on(y, a, o=0.): r = [y] + [float(g(y)) for g in f]; p, q, w = V3(oval(r, a)), V3(oval(r, a + .02)), V3(oval([y + .004] + [float(g(y + .004)) for g in f], a)); n = (q - p).cross(w - p).normalized(); n = -n if n.dot(V3((math.cos(a), 0, math.sin(a)))) < 0 else n; return p + n * o, n
    n = sg(26, 8); bm_put(B, solid(grid([[tuple(on(y, math.pi / 2 + w * a, o)[0]) for a, o in ((-1, -.001), (-.96, .0022), (-.5, .0030), (.5, .0030), (.96, .0022), (1, -.001))] for y, w in [(.385 - .50 * i / (n - 1), .17 + .05 * math.sin(math.pi * i / (n - 1)) - .02 * i / (n - 1)) for i in range(n)]], cyc=False)), BLK, uv=(LACQ, 0), ang=60)
    p, nn = on(.175, math.pi / 2, .001); M = along(p, p + nn); bm_put(B, lathe([(.044, 0), (.044, .004), (.040, .006), (.031, .006), (.030, .009), (.012, .0095), (.011, .008), (0, .008)], sg(28, 12), mx=M), SATIN, uv=(CAST, 0)); [bolt(B, p + nn * .0045 + (M.to_3x3() @ V3((.0375 * math.cos(a), .0375 * math.sin(a), 0))), nn, .0035) for a in np.arange(5) * TAU / 5]
    for s in (-1, 1):      # knee pads
        n, m = sg(44, 8), sg(9, 4); G = []
        for i in range(n):
            u = i / (n - 1); y = .150 - .215 * u; e = math.sin(math.pi * u) ** .35; r = []
            for j in range(m): v = j / (m - 1) * 2 - 1; a = -.52 + .20 * v * e; o = (.0030 + .0045 * (math.sin(u * TAU * 11) > -.1)) * (1 - abs(v) ** 6) - .0012; r.append(tuple(on(y, a if s > 0 else math.pi - a, o)[0]))
            G.append(r)
        bm_put(B, solid(grid(G, cyc=False)), RUB, uv=(RUBB, .1), ang=50, shade=None)
    # ---- seat: one long bench with sewn ribs, rising at the back
    R, _ = rows_of([(-.040, .078, .812, .860, .770, 2.2, 2.4), (-.070, .102, .806, .864, .745, 2.4, 2.6), (-.170, .124, .790, .838, .735, 2.7, 3), (-.280, .144, .786, .826, .728, 2.9, 3.2), (-.390, .147, .794, .838, .732, 2.9, 3.2), (-.470, .144, .812, .862, .744, 2.9, 3.2), (-.560, .139, .828, .880, .758, 2.9, 3.2), (-.680, .126, .843, .890, .780, 2.8, 3), (-.745, .098, .851, .888, .806, 2.5, 2.6), (-.770, .054, .855, .876, .832, 2.2, 2.2)], sg(90, 14)); n = sg(30, 12)
    def seat(r, a): x, y, z = oval(r, a); s = math.sin(a); w = max(0, s) ** .6 * (1 if -.70 < y < -.12 else 0) * FINE; return (x * (1 + .0), y, z - .0042 * w * max(0, 1 - abs(((y / .0375) % 1) - .5) * 2 * 1.15) ** .6 * (1 if abs(x) < .80 * r[1] else 0))
    bm_put(B, sweep(R, n, seat), col(.075, .040, .022, .58), uv=(VINYL, 0), ang=75)
    if FINE:
        for s in (-1, 1): bm_put(B, tube([(s * oval(r, .32)[0] * 1.004, r[0], oval(r, .32)[2]) for r in R[4:-4:6]], .0028, 6, 2), col(.40, .27, .08, .6))      # piping
    bm_put(B, tube([(-.105, -.50, .790), (-.142, -.62, .812), (-.128, -.77, .840), (-.05, -.835, .850), (.05, -.835, .850), (.128, -.77, .840), (.142, -.62, .812), (.105, -.50, .790)], .0095, sg(9, 5), sg(6, 2)), SATIN)      # grab rail
    # ---- frame
    for s in (-1, 1):
        t = lambda P, r, k=SATIN: bm_put(B, tube([(s * x, y, z) for x, y, z in P], r, sg(10, 5), sg(6, 2)), k, uv=(LACQ, 0))
        t([(.022, .398, .842), (.052, .340, .690), (.090, .300, .440), (.098, .268, .285), (.100, .180, .222), (.100, .00, .212), (.102, -.12, .230), (.112, -.185, .330)], .0150); t([(.030, .400, .880), (.088, .300, .815), (.100, .05, .775), (.108, -.13, .745), (.112, -.19, .600), (.112, -.18, .40)], .0150); t([(.104, -.10, .752), (.118, -.30, .745), (.118, -.52, .770), (.108, -.74, .805)], .0115); t([(.112, -.185, .47), (.122, -.33, .60), (.122, -.49, .752)], .0110)
        bm_put(B, slab(rnd([(-.115, .52), (-.225, .50), (-.225, .33), (-.150, .245), (-.095, .26), (-.095, .42)], .03, sg(4, 2)), s * .100, s * .122, .004), SATIN, uv=(CAST, 0)); bm_put(B, cyl((s * .121, -.165, .400), (s * .130, -.165, .400), .021, 16, .002), STEEL); bolt(B, (s * .130, -.165, .400), (s, 0, 0), .012, GOLD, .006)
    c = fork(.60) + V3((0, -.036, 0)); bm_put(B, cyl(c - FD * .075, c + FD * .080, .030, 18, .003), SATIN)
    # ---- engine: finned single leaning a little forward
    case = rnd([(.262, .300), (.285, .400), (.235, .500), (.100, .535), (-.085, .520), (-.150, .440), (-.135, .310), (-.050, .240), (.180, .238)], .05, sg(5, 2)); bm_put(B, slab(case, -.102, .102, .010, 2), ENG, uv=(CAST, 0)); bm_put(B, slab(np.array(case) * .985 + np.array((.001, .006)), -.008, .008, .001, 1), ENG)
    for s, y, z, r, d, k in ((1, .055, .385, .098, .050, ENG), (-1, .110, .395, .086, .046, ENG)):      # clutch and dynamo covers: rim with bolts, dome, polished ring, badge
        circ = [(y + r * math.cos(a) * 1.02, z + r * math.sin(a)) for a in np.linspace(0, TAU, sg(36, 14), endpoint=False)]; bm_put(B, cover(circ, .097, d, s, ((1.06, 0), (1.06, .30), (1.0, .34), (.96, .70), (.88, .92), (.72, 1), (.70, .93), (.40, .93))), k, uv=(CAST, 0)); bm_put(B, ringx([(r * .69, d + .094), (r * .72, d + .094), (r * .72, d + .099), (r * .69, d + .099)] if s > 0 else [(r * .69, -d - .094), (r * .72, -d - .094), (r * .72, -d - .099), (r * .69, -d - .099)], sg(36, 14), 0, y, z), GOLD)
        [bolt(B, (s * .1115, y + r * 1.03 * math.cos(a), z + r * 1.01 * math.sin(a)), (s, 0, 0), .006) for a in np.arange(9) * TAU / 9 + .2]
        if FINE: [bm_put(B, slab([(y - .034, z + q - .003), (y + .034, z + q - .003), (y + .034, z + q + .003), (y - .034, z + q + .003)], s * (.094 + d * .92), s * (.097 + d * .95), .001), ALU) for q in (-.018, 0, .018)]
    bm_put(B, cover(rnd([(.02, .33), (.02, .46), (-.06, .49), (-.140, .46), (-.140, .35), (-.07, .31)], .035, sg(4, 2)), .097, .030, -1), ENG, uv=(CAST, 0)); bm_put(B, cover(rnd([(.235, .36), (.225, .47), (.165, .47), (.165, .34)], .02, sg(4, 2)), .097, .026, 1), ENG, uv=(CAST, 0))
    tl = V3((0, .11, 1)).normalized(); cb = V3((0, .118, .520)); M = along(cb, cb + tl, (1, 0, 0)); fin = lambda P, N: np.where((np.abs(N[:, 2]) > .6)[:, None], FIN, ALU)
    bm_put(B, box((0, 0, 0), (.150, .150, .24), .02, 2), FIN, mx=M @ Matrix.Translation((0, 0, .095)), uv=(CAST, 0))
    nf = 8
    for i in range(nf + 5 if FINE else 6):
        h = .010 + i * (.0142 if FINE else .031); hd_ = h > .010 + (nf - .5) * .0142; w, d = (.226, .212) if not hd_ else (.244, .228); w += .006 * math.sin(i * .5) * FINE; bm_put(B, box((0, 0, h), (w, d, .0048 if FINE else .016), .0018 if FINE else 0, 1), None, shade=fin, mx=M, uv=(CAST, 0))
    bm_put(B, box((0, 0, .196), (.200, .180, .044), .012, 2), ENG, mx=M, uv=(CAST, 0)); bm_put(B, box((0, 0, .219), (.120, .060, .010), .004, 1), ALU, mx=M)
    if FINE: [bolt(B, M @ V3((x, y, .218)), tl, .0055) for x in (-.086, .086) for y in (-.075, 0, .075)]
    bm_put(B, rod(M @ V3((-.105, .02, .150)), M @ V3((-.142, .035, .165)), [(.009, 0), (.009, .3), (.012, .35), (.011, 1)], 12), RUB); bm_put(B, tube([M @ V3((-.140, .035, .165)), (-.152, .13, .720), (-.10, .06, .765)], .0042, sg(7, 4), sg(5, 2)), col(.35, .05, .02, .5))
    # breathing side: throttle body, rubber neck, box
    bm_put(B, rod((0, .045, .640), (0, -.115, .655), [(.026, 0), (.026, .15), (.034, .18), (.034, .52), (.027, .56), (.032, .62), (.030, .70), (.036, .78), (.040, 1)], 20), SATIN); bm_put(B, box((.045, -.035, .650), (.034, .045, .050), .006, 1), ALU, uv=(CAST, 0)); bm_put(B, box((0, -.245, .655), (.190, .250, .165), .02, 2), SATIN); bm_put(B, cyl((-.045, .02, .515), (-.105, .02, .55), .012, 10), SATIN)
    # oil cooler and its hoses, plate under the engine
    bm_put(B, box((0, .368, .600), (.150, .022, .088), .004, 1), None, shade=lambda P, N: np.where((np.abs(N[:, 1]) > .8)[:, None], col(.12, .12, .125, .5, 1), SATIN), uv=lambda P, N: np.stack([np.where(np.abs(N[:, 1]) > .8, MESH_, PLAIN), np.zeros(len(P))], 1))
    for s in (-1, 1): bm_put(B, tube([(s * .070, .355, .565), (s * .085, .33, .50), (s * .070, .28, .455)], .0075, sg(8, 5), sg(5, 2)), RUB, uv=(RUBB, .1))
    pl = [(.335, .405), (.318, .300), (.262, .205), (.180, .172), (.000, .166), (-.100, .180)]; n = sg(5, 3); G = []
    for i, (y, z) in enumerate(pl): w = (.070, .098, .112, .114, .112, .096)[i]; G.append([(x * w, y + dy, z + dz) for x, dy, dz in ((-1.05, -.02, .050), (-1, 0, .012), (-.6, .004, 0), (.6, .004, 0), (1, 0, .012), (1.05, -.02, .050))])
    bm_put(B, thick(G, .0035), col(.33, .33, .34, .42, 1), uv=(CAST, 0), ang=50); [bolt(B, (s * .080, y, z), (0, y * .6, -1), .006, SATIN) for s in (-1, 1) for y, z in ((.20, .176), (-.03, .166))]
    # ---- exhaust on the right: steel pipe, blued near the head, black can with a bright end
    ep = [(.030, .225, .640), (.040, .290, .620), (.066, .338, .555), (.096, .345, .460), (.120, .318, .340), (.134, .240, .262), (.146, .120, .240), (.158, -.020, .245), (.168, -.140, .272), (.176, -.215, .305)]; bl = lambda P, N: np.stack([np.full(len(P), PIPE), np.clip((.355 - P[:, 1]) * 0 + (P[:, 2] - .30) / .36, 0, 1)], 1)
    bm_put(B, tube(ep, .0195, sg(16, 7), sg(6, 2)), col(.50, .46, .40, .22, 1), uv=bl, ang=60); bm_put(B, rod((.028, .200, .643), (.036, .238, .636), [(.033, 0), (.033, .5), (.024, .7), (.024, 1)], 18), STEEL)
    e0, e1 = V3((.172, -.185, .292)), V3((.196, -.610, .420)); bm_put(B, rod(e0, e1, [(.022, 0), (.030, .04), (.046, .16), (.050, .22), (.050, .84), (.047, .845), (.047, .86)], 28), SATIN, uv=(CAST, 0)); bm_put(B, rod(e0, e1, [(.0515, .84), (.0515, .93), (.045, .985), (.036, 1.0), (.034, .985), (.030, .90), (0, .90)], 28), None, shade=lambda P, N: np.where((np.linalg.norm(np.cross(P - np.array(e0), np.array((e1 - e0).normalized())), axis=1) < .0335)[:, None], DARK, STEEL))
    bm_put(B, rod(e0, e1, [(.0515, .215), (.0525, .22), (.0525, .245), (.0515, .25)], 28), STEEL); d = (e1 - e0).normalized(); sh = []
    for i in range(sg(12, 4)): u = i / (sg(12, 4) - 1); c = e0.lerp(e1, .30 + .46 * u); w = .62 * math.sin(math.pi * (.08 + .84 * u)) ** .4; sh.append([tuple(c + V3((math.cos(a), 0, math.sin(a))) * .0585) for a in np.linspace(.22 - w, .22 + w, sg(8, 4))])
    bm_put(B, thick(sh, .0025), STEEL, uv=(CAST, 0), ang=50)
    if FINE: [bm_put(B, slab(rnd([(-.026, -.0045), (.026, -.0045), (.026, .0045), (-.026, .0045)], .0044, 3), 0, .001, 0), DARK, mx=Matrix.Translation(e0.lerp(e1, .40 + .085 * i) + V3((.0588 * math.cos(.22), 0, .0588 * math.sin(.22)))) @ Matrix.Rotation(-.22, 4, 'Y') @ Matrix.Rotation(-.29, 4, 'X')) for i in range(4)]
    bm_put(B, slab(rnd([(-.42, .43), (-.38, .43), (-.33, .60), (-.36, .61)], .01, 2), .118, .124, .001), SATIN)
    # ---- side panels, mudguard, lamp and plate at the back
    pan = rnd([(-.105, .742), (-.420, .742), (-.455, .725), (-.360, .600), (-.225, .548), (-.140, .560), (-.110, .640)], .030, sg(5, 2))
    for s in (-1, 1): bm_put(B, cover(pan, .112, .020, s, ((1, 0), (1, .45), (.97, .72), (.92, .86), (.70, 1.0), (.35, 1.06))), None, uv=PANEL_UV, ang=50); [bolt(B, (s * .1275, y, z), (s, 0, 0), .006, GOLD) for y, z in ((-.140, .715), (-.405, .718), (-.205, .572))]
    G = []; n = sg(18, 7)
    for i in range(n): a = -.06 - .58 * i / (n - 1); q = .440 - .012 * i / (n - 1); w = .076 - .010 * i / (n - 1); G.append([(x * w, BY - .02 + math.sin(a) * (q - dz) * 1.0, RW + .012 + math.cos(a) * (q - dz)) for x, dz in ((-1, .030), (-.95, .012), (-.6, .001), (.6, .001), (.95, .012), (1, .030))])
    bm_put(B, thick(G, .003), SATIN, uv=(CAST, 0), ang=50)
    bm_put(B, box((0, -.800, .822), (.150, .060, .044), .012, 2), BLK, uv=(LACQ, 0)); bm_put(B, box((0, -.829, .826), (.124, .010, .022), .004, 1), RED, uv=(LAMP, 0)); bm_put(B, box((0, -.830, .805), (.060, .006, .008), .002, 1), RED, uv=(LAMP, 0))
    pn = V3((0, -1, .24)).normalized(); pc = V3((0, -1.000, .640)); up = V3((0, .24, 1)).normalized(); M = along(pc, pc + pn); bm_put(B, tube([(0, -.93, .735), (0, -.965, .70), (0, -.985, .66)], .011, sg(8, 5), sg(5, 2)), SATIN); bm_put(B, box((0, 0, 0), (.178, .100, .004), 0), None, mx=M, uv=lambda P, N: np.where(((N @ np.array(pn)) > .5)[:, None], rect_uv(pc, V3((-1, 0, 0)) / -.178 if False else V3((1, 0, 0)) / .178, up / .100, 1540, 524, 320, 176)(P, N), np.array((1542 / TW, 527 / TH))))
    for s in (-1, 1): blinker(B, (s * .060, -.925, .738), (s * .062, -.006, .004), s, -1)
    # ---- pegs, pedals
    for s in (-1, 1):
        bm_put(B, box((s * .150, -.200, .372), (.060, .034, .030), .006, 1), SATIN); bm_put(B, box((s * .212, -.200, .388), (.086, .038, .018), .004, 1), STEEL)
        if FINE: [bm_put(B, box((s * (.180 + i * .0125), -.200 + j * .013, .399), (.006, .009, .008), 0), STEEL) for i in range(6) for j in (-1, 0, 1)]
        bm_put(B, box((s * .150, -.415, .475), (.050, .030, .026), .006, 1), SATIN); bm_put(B, cyl((s * .165, -.415, .478), (s * .180, -.500, .492), .0095, 10, .002), RUB); bm_put(B, tube([(s * .118, -.33, .60), (s * .140, -.415, .475)], .009, sg(8, 5)), SATIN)
    bm_put(B, tube([(.140, -.185, .345), (.165, -.10, .318), (.178, .010, .345)], .0065, sg(8, 5), sg(4, 2)), STEEL); bm_put(B, box((.190, .020, .350), (.050, .026, .010), .003, 1), STEEL); bm_put(B, tube([(-.128, -.110, .330), (-.158, -.05, .325), (-.168, .030, .352)], .0060, sg(8, 5), sg(4, 2)), STEEL); bm_put(B, cyl((-.160, .030, .354), (-.205, .030, .356), .0095, 10, .002), RUB)
    # ---- swing arm, chain, springs, stand
    A, CX = 'arm', -.0865
    for s in (-1, 1):
        G = []
        for i in range(sg(9, 4)): u = i / (sg(9, 4) - 1); y = -.165 + (BY - .035 + .165) * u; z = .400 + (RW - .400) * u - .010 * math.sin(math.pi * u); h = .030 - .008 * u; w = .0125; x = s * (.095 + .021 * min(1, u * 3)); G.append([(x + w * a, y, z + h * b) for a, b in ((-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7))])
        bm_put(A, solid(grid(G, caps=(1, 1))), SATIN, uv=(CAST, 0)); bm_put(A, box((s * .116, BY + .01, RW), (.032, .070, .046), .005, 1), ALU, uv=(CAST, 0)); bm_put(A, cyl((s * .130, BY, RW), (s * .140, BY, RW), .0150, 6, .002), STEEL); bm_put(A, cyl((s * .108, -.620, .352), (s * .150, -.620, .352), .011, 12, .002), STEEL)
    bm_put(A, cyl((-.094, -.165, .400), (.094, -.165, .400), .026, 16, .002), SATIN); bm_put(A, cyl((-.098, -.285, .392), (.098, -.285, .392), .015, 12), SATIN); bm_put(A, cyl((-.128, BY, RW), (.128, BY, RW), .0085, 10), STEEL)
    bm_put(A, box((.078, BY + .098, RW + .058), (.040, .080, .052), .010, 1, Matrix.Rotation(.6, 4, 'X')), GOLD, uv=(CAST, 0)); bm_put(A, tube([(.095, -.60, .375), (.098, -.40, .43), (.100, -.20, .43)], .004, sg(6, 4), sg(5, 2)), RUB)
    chain('chain', (-.060, .402), .034, (BY, RW), .092, CX); sprocket('wr', BY, RW, .092, CX, 38, STEEL); sprocket(B, -.060, .402, .034, CX, 14, STEEL, 0) if FINE else None
    if FINE: NODE.setdefault('link', []); [link('link', Matrix.Translation((0, 0, 0)), o, .0159) for o in (0,)]
    G = [[(x, y, z + dz) for x, dz in ((CX - .020, -.026), (CX - .018, -.004), (CX - .010, 0), (CX + .012, 0))] for y, z in ((-.24, .468), (-.36, .470), (-.50, .462), (-.62, .448), (-.70, .432))]; bm_put(A, thick(G, .003), SATIN, uv=(CAST, 0), ang=50)
    S0, S1 = V3((.146, -.478, .752)), V3((.146, -.620, .352)); LS = (S0 - S1).length      # one spring, used on both sides: from the top eye down
    K = 'shock'; bm_put(K, lathe([(.0075, -.012), (.0075, -LS + .012)], sg(12, 6)), CHR); bm_put(K, lathe([(.010, 0), (.021, -.018), (.0245, -.030), (.0245, -.085), (.020, -.090), (.016, -.092), (.016, -.21), (.008, -.215)], sg(20, 8)), GOLD); bm_put(K, lathe([(.008, -LS + .055), (.0255, -LS + .052), (.0255, -LS + .044), (.012, -LS + .038), (.010, -LS)], sg(20, 8)), SATIN); helix(K, LS - .148, .0215, .0040, 9, col(.62, .30, .02, .3), -.096)
    for q in (0, -LS): bm_put(K, lathe([(.0145, -.014), (.0145, .014)], sg(16, 8), 'x', at=(0, 0, q)), SATIN); bm_put(K, lathe([(.007, -.019), (.007, .019)], sg(10, 6), 'x', at=(0, 0, q)), STEEL)
    for s in (-1, 1): bm_put(B, cyl((s * .108, -.478, .752), (s * .165, -.478, .752), .0095, 12, .002), STEEL)
    PV = V3((-.112, -.085, .235)); ft = V3((-.262, -.010, .044)); bm_put('stand', tube([PV, PV.lerp(ft, .5) + V3((-.012, 0, -.006)), ft], .0095, sg(10, 5), sg(4, 2)), SATIN); bm_put('stand', box(ft + V3((-.006, .008, -.002)), (.040, .058, .010), .003, 1, Matrix.Rotation(.16, 4, 'Y')), SATIN)
    H = lambda p: [round(float(p[0]), 4), round(float(p[2]), 4), round(float(-p[1]), 4)]; SH = V3((0, .430, .880))
    return dict(at={'steer': tuple(SH), 'lower': tuple(SH), 'mirL': tuple(SH), 'mirR': tuple(SH), 'glass': tuple(SH), 'wf': (0, AY, RW), 'wr': (0, BY, RW), 'arm': (0, -.165, .400), 'chain': (0, -.165, .400), 'stand': tuple(PV)}, shock=[S0, S1], r=RW, rr=RW, zf=-AY, zr=-BY, st=H(SH), rake=RAKE, pivot=H((0, -.165, .400)), axle=H((0, BY, RW)), shockN=2, sprocket=.092, grip=[H(g0.lerp(g1, .42) - SH), H(g0.lerp(g1, .86) - SH)], lamp=H(HL + hd * .05), tail=H((0, -.84, .826)))
def thick(G, t):      # an open skin made solid
    G = [[V3(p) for p in r] for r in G]; m = len(G[0]); N = [[None] * m for _ in G]
    for i in range(len(G)):
        for j in range(m): N[i][j] = ((G[min(i + 1, len(G) - 1)][j] - G[max(i - 1, 0)][j]).cross(G[i][min(j + 1, m - 1)] - G[i][max(j - 1, 0)])).normalized()
    return solid(grid([[tuple(p) for p in r] + [tuple(p - n * t) for p, n in list(zip(r, q))[::-1]] for r, q in zip(G, N)], caps=(1, 1)))
def ringm(prof, seg, M): bm = solid(grid([[(r * math.cos(TAU * j / seg), r * math.sin(TAU * j / seg), h) for j in range(seg)] for r, h in list(prof) + [prof[0]]])); bm.transform(M); return bm
def inward(bm, c):      # faces turned towards a place
    bm.normal_update(); bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.dot(V3(c) - f.calc_center_median()) < 0]); return bm

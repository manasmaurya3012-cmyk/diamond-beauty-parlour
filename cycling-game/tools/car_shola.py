# SHOLA RS: a wide-body retro coupe. Fastback, round lamps at the ends of high front wings, broad hips with a cooling slot, black skirt, ducktail.
AY, BY, RW = 1.25, -1.20, .338      # axles and wheel radius
U = [(.17, -1.62), (.27, -1.2), (.42, -.5), (.58, .25), (.72, .95), (.80, 1.30), (.85, 1.48)]
rows = [      # w: half width by y, z: height by y
    Ring([(-1.7, .74), (1.6, .72)], [(-2, .19), (-1.2, .15), (2, .13)], 1.98, -1.90, 3, 3, .55, .50),
    Ring([(-1.7, .90), (-1.18, .90), (-.5, .845), (.4, .835), (1.26, .865), (1.6, .85)], [(-2.1, .24), (-1.2, .18), (2.2, .15)], 2.10, -2.03, 3.0, 3.2, .60, .45),
    Ring([(-1.7, .925), (-1.18, .945), (-.62, .872), (.4, .858), (1.26, .895), (1.6, .88)], [(-2.2, .36), (-1.2, .31), (1.2, .28), (2.2, .27)], 2.145, -2.10, 3.0, 3.2, .60, .45),
    Ring([(-1.7, .935), (-1.18, .960), (-.62, .866), (.4, .856), (1.26, .905), (1.6, .885)], [(-2.2, .50), (0, .46), (2.2, .42)], 2.14, -2.13, 2.9, 3.2, .62, .45),
    Ring([(-1.7, .935), (-1.18, .965), (-.62, .870), (.4, .862), (1.26, .905), (1.6, .875)], [(-2.2, .65), (0, .62), (1.3, .60), (2.2, .54)], 2.115, -2.135, 2.7, 3.1, .66, .47),
    Ring([(-1.7, .905), (-1.18, .940), (-.62, .855), (.4, .850), (1.26, .880), (1.6, .845)], [(-2.2, .77), (-1.2, .79), (0, .745), (1.3, .755), (1.7, .70), (2.1, .605)], 2.06, -2.13, 2.5, 3.0, .70, .50),
    Ring([(-1.7, .835), (-1.18, .860), (-.62, .795), (.4, .795), (1.26, .800), (1.6, .760)], [(-2.2, .835), (-1.7, .875), (-1.18, .895), (-.3, .830), (.4, .830), (1.2, .875), (1.45, .855), (1.75, .775), (2.05, .655)], 1.99, -2.115, 2.4, 2.9, .70, .52),
    Ring([(-1.7, .70), (-1.18, .74), (-.4, .735), (.4, .725), (1.26, .665), (1.6, .625)], [(-2.2, .865), (-1.7, .925), (-1.18, .940), (0, .870), (.8, .885), (1.2, .905), (1.45, .885), (1.7, .815), (1.98, .69)], 1.95, -2.09, 2.4, 2.8, .70, .52),
    Ring([(-1.7, .45), (0, .50), (1.26, .46), (1.6, .43)], [(-2.2, .870), (-1.7, .955), (-1.2, .980), (0, .895), (.8, .905), (1.2, .835), (1.5, .775), (1.75, .725), (1.98, .665)], 1.94, -2.08, 2.5, 2.6, .66, .52),
    Ring([(-1.7, .22), (0, .25), (1.26, .22), (1.6, .20)], [(-2.2, .872), (-1.7, .965), (-1.2, 1.0), (0, .91), (.85, .905), (1.2, .835), (1.5, .775), (1.75, .725), (1.98, .665)], 1.945, -2.08, 2.5, 2.5, .66, .52),
    Ring([(-1.7, .0), (1.6, 0)], [(-2.2, .872), (-1.7, .968), (-1.2, 1.0), (0, .92), (.85, .910), (1.2, .842), (1.5, .782), (1.75, .730), (1.98, .668)], 1.945, -2.08, 2.5, 2.5, .66, .52)]
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def disp(G, N):      # wings over the wheels stand proud with a hard upper edge; the hip opens to a cooling slot
    x, y, z = G[..., 0], G[..., 1], G[..., 2]; w = ss(.35, .7, N[..., 0]); h = 0 * x
    for y0, r0, r1, a in ((AY, .425, .475, .036), (BY, .430, .485, .046)): d = np.hypot(y - y0, (z - RW - .01) * .97); h = np.maximum(h, a * (1 - ss(r0, r1, d)) + .012 * (1 - ss(r1, r1 + .22, d)))
    s = lambda q: q[..., None]; return s(h * w) * np.stack([np.ones_like(x), 0 * x, .22 * np.ones_like(x)], -1)
BODY = Surf(rows, U, nu=560, nv=260, tight={2: 1}, disp=disp); say('body', BODY.Lu, BODY.Lv)
UG = [(.20, -1.25), (.35, -.9), (.5, -.4), (.65, .1), (.76, .42)]
gl = [
    Ring([(-1.2, .72), (-.6, .755), (.4, .745)], [(-1.9, .90), (-1.2, .87), (0, .82), (1.1, .84)], 1.12, -1.86, 2.5, 2.4, .70, .75),
    Ring([(-1.2, .70), (-.6, .752), (.4, .742)], [(-1.85, .93), (-1.2, .925), (0, .875), (1.1, .90)], 1.05, -1.82, 2.5, 2.4, .70, .75),
    Ring([(-1.2, .635), (-.6, .700), (.4, .692)], [(-1.6, 1.03), (-1.2, 1.03), (0, 1.02), (.8, 1.03)], .78, -1.55, 2.6, 2.4, .60, .65),
    Ring([(-1.0, .555), (-.6, .618), (.2, .612)], [(-1.4, 1.13), (-1.0, 1.15), (0, 1.17), (.6, 1.16)], .48, -1.22, 2.7, 2.4, .50, .55),
    Ring([(-.8, .47), (-.5, .52), (.1, .51)], [(-1.1, 1.20), (-.8, 1.225), (-.2, 1.255), (.4, 1.225)], .27, -.94, 2.6, 2.4, .42, .45),
    Ring([(-.8, .28), (-.5, .30), (.1, .30)], [(-1.1, 1.225), (-.7, 1.255), (-.2, 1.285), (.2, 1.265)], .15, -.80, 2.4, 2.4, .40, .42),
    Ring([(-.8, 0), (.1, 0)], [(-1.1, 1.24), (-.7, 1.265), (-.2, 1.292), (.2, 1.278)], .11, -.74, 2.4, 2.4, .40, .42)]
TOP = Surf(gl, UG, nu=300, nv=140); say('top')
if 'shape' in sys.argv:
    for S_ in (BODY, TOP): G, NN = S_.G, S_.N; i = np.r_[np.arange(0, S_.nu - 1, 2), S_.nu - 1]; G, NN = G[::2][:, i], NN[::2][:, i]; a, b = G.shape[:2]; P, N = G.reshape(-1, 3), NN.reshape(-1, 3); F = np.array([t for j in range(a - 1) for q in range(j * b, j * b + b - 1) for t in ((q, q + 1, q + b + 1), (q, q + b + 1, q + b))]); [put('body', P * [s, 1, 1], N * [s, 1, 1], F if s > 0 else F[:, ::-1], PAINT, (0, 0)) for s in (1, -1)]
    for y in (AY, BY): both(lambda s, m: bm_put('body', cyl((.70, y, RW), (.945 + .055 * (y < 0), y, RW), RW, 40, .02), col(.02, .02, .02, .8), mx=m)); 
    preview({k: VIEWS[k] for k in ('side', 'f34', 'r34', 'front')}, sys.argv[-1], 760, 400, 12); sys.exit()
# ------------------------------------------------------------------ lines on the sheets
R_ = RW + .052; WZ = RW + .012; LOW = level(BODY, lambda x, y: .435 + .010 * y); BT, BB = belt(TOP, BODY); say('belt', len(BT)); LU, LV = BODY.Lu, BODY.Lv
mid = lambda L, S_=BODY: np.concatenate([L, [(L[-1][0], S_.Lv + .1), (L[0][0], S_.Lv + .1)]])      # closes a line drawn from above along the middle of the car
opn = lambda P, S_=BODY: clean([S_.uv((max(a, 1e-4), y, 3), (0, 0, -1)) for a, y in dense(P, .02, False)])
behind = lambda P: clean([BODY.uv((max(a, 1e-4), -4., z), (0, 1, 0)) for a, z in dense(P, .02)])
band = lambda z0, z1, u1: np.concatenate([level(BODY, z0, 0, u1, 60), level(BODY, z1, 0, u1, 60)[::-1]])
DOOR = [(.600, 1.10), (.612, .80), (.612, .50), (.585, .300), (.545, .262), (.45, .252), (-.38, .255), (-.450, .272), (-.485, .33), (-.505, .50), (-.505, 1.10)]
LAMPC, LAMPD = (.660, 1.80, .700), (-.16, -1, -.36)
CL = {
    'fbump': np.concatenate([level(BODY, lambda x, y: .565 - .03 * max(0, 1 - x / .5), .74, 1, 80), [(LU, 0), (.74 * LU, 0)]]),
    'rbump': np.concatenate([[(0, 0)], level(BODY, lambda x, y: .60, 0, .20, 60), [(.20 * LU, 0)]]),
    'bonnet': mid(opn([(0, 1.03), (.30, 1.025), (.585, .97), (.62, 1.0), (.575, 1.35), (.50, 1.62), (.42, 1.735), (.28, 1.79), (0, 1.805)])),
    'elid': mid(opn([(0, -1.475), (.36, -1.47), (.50, -1.50), (.545, -1.60), (.545, -1.93), (.50, -1.985), (0, -2.0)])),
    'vent': mid(opn([(0, -1.60), (.34, -1.60), (.42, -1.615), (.43, -1.65), (.43, -1.80), (.40, -1.83), (0, -1.835)])),
    'door': side(BODY, DOOR),
    'scoop': side(BODY, rnd([(-.560, .800), (-.625, .815), (-.690, .770), (-.752, .60), (-.752, .43), (-.700, .315), (-.560, .315), (-.600, .56)], .035, 5)),
    'lamp': along(BODY, LAMPC, LAMPD, (1, 0, .10), circle(.112, 48, p=2.15)),
    'grille': front(BODY, [(0, .270), (.42, .270), (.460, .30), (.460, .40), (.42, .430), (0, .430)]),
    'fog': front(BODY, circle(.072, 40, (.625, .385))),
    'tail': band(lambda x, y: .705, lambda x, y: .775, .135),
    'plate': behind([(0, .47), (.27, .47), (.27, .59), (0, .59)]),
    'diff': np.concatenate([level(BODY, lambda x, y: .345, 0, .095, 30), [(.105 * LU, 0), (0, 0)]]),
    'archF': wheelhole(BODY, AY, WZ, R_), 'archR': wheelhole(BODY, BY, WZ, R_ + .004),
    'hole': mid(BB)}
WIN = rnd([(.665, .84), (.655, .905), (.255, 1.150), (.10, 1.186), (-.15, 1.204), (-.485, 1.196), (-.470, .84)], .035, 4)
QW = rnd([(-.525, .84), (-.540, 1.190), (-.66, 1.172), (-.86, 1.105), (-1.085, .985), (-1.13, .84)], .035, 4)
FRM = rnd([(.715, .80), (.710, .905), (.690, .945), (.268, 1.192), (.10, 1.222), (-.15, 1.236), (-.505, 1.226), (-.505, .80)], .02, 3)
CT = {'frame': side(TOP, FRM), 'win': side(TOP, WIN), 'quart': side(TOP, QW), 'screen': mid(opn([(0, 1.09), (.50, 1.0), (.655, .80), (.668, .74), (.640, .60), (.505, .205), (.470, .168), (.35, .176), (0, .195)], TOP), TOP), 'rear': mid(opn([(0, -.765), (.36, -.755), (.425, -.775), (.462, -.83), (.500, -1.20), (.495, -1.42), (.46, -1.475), (.30, -1.52), (0, -1.545)], TOP), TOP),
    'below': np.concatenate([BT, [(TOP.Lu + .1, BT[-1][1]), (TOP.Lu + .1, -1), (-.1, -1), (-.1, BT[0][1])]])}
CARD = side(BODY, rnd([(.50, .72), (.46, .42), (-.36, .42), (-.42, .74), (-.10, .76)], .06, 5)); down = lambda L: np.concatenate([L, [(LU + 1, L[-1][1]), (LU + 1, -1), (-1, -1), (-1, L[0][1])]])
# ------------------------------------------------------------------ colours
PNT = col(.285, .302, .330, .24); SK = col(.018, .018, .020, .36); LEA = col(.030, .029, .030, .55); LEA2 = col(.16, .062, .022, .58); STI = col(.40, .20, .08, .7); ALC = col(.022, .022, .024, .95); ROOF = col(.10, .095, .088, .95); CARP = col(.016, .016, .017, .98); GL = col(.01, .012, .012, .04); TRIM = col(.008, .008, .009, .30); MIRR = col(.8, .82, .84, .03, 1)
X0 = -.36; EYE = (X0, -.41, 1.078); WHC = (X0, .115, .782); WHT = -.36; PIV = (.80, .598, .62)      # the driver sits on the left; the steering wheel and its slant; the hinge of the door
PAR = {}
def shell():
    st = .050 if FINE else .15; B = 'body'; P = PAR['P' + str(FINE)] = cut(BODY, CL, st, [((AY, WZ), R_ + .012, R_ + .16, .026), ((BY, WZ), R_ + .012, R_ + .17, .026)] if FINE else None, lines=[LOW, CARD] if FINE else [LOW]); INK = (down(LOW), SK, (LACQ, .1)); lip, gap = (.016, .0018) if FINE else (0, 0)
    for n in ('rest', 'fbump', 'rbump', 'bonnet', 'elid'): panel(B, BODY, P[n], PNT, (LACQ, .9), gap, lip, ink=INK)
    for s, n in ((1, 'doorR'), (-1, 'doorL')): panel(n if FINE else B, BODY, P['door'], PNT, (LACQ, .9), gap, .078 if FINE else 0, (s,), LEA if FINE else None, ink=INK, backink=(CARD, LEA2, (HIDE, 0)))
    if FINE: X, N, F, rim = panel('_', BODY, P['door'], PNT, lip=0, gap=0); NODE.pop('_'); jamb(B, [(X[a], X[b]) for a, b in rim if not (X[a, 2] > .80 and X[b, 2] > .80 and abs(X[a, 1] - X[b, 1]) > abs(X[a, 2] - X[b, 2]))], np.array([-.115, 0, 0]), PNT, (LACQ, .9))
    # wheel arches: a rolled lip and a dark liner
    for n, y in (('archF', AY), ('archR', BY)):
        X, N, F, rim = panel('_', BODY, P[n], DARK, lip=0, gap=0); NODE.pop('_'); q = [(X[a], X[b]) for a, b in rim if max(X[a, 2], X[b, 2]) > .20]
        jamb(B, q, np.array([-.030, 0, 0]), SK, (LACQ, .1)); m = sg(26, 10); G = [[(x, y + r * math.cos(t), WZ + r * math.sin(t)) for t in np.linspace(-.45, math.pi + .45, m)] for x, r in ((.90, R_ + .010), (.52, R_ + .010), (.515, .02))]; [loft(B, G, DARK, (CARPET, 0), mx=MIR if s < 0 else None, face=(1.2, y, WZ)) for s in (1, -1)]
    # below: a flat floor, open over the wheels
    r0 = BODY.G[0]; ys = np.linspace(-1.98, 2.08, sg(64, 24)); w = [float(np.interp(y, r0[:, 1], r0[:, 0])) for y in ys]; w = [min(a, .515) if min(abs(y - AY), abs(y - BY)) < R_ + .03 else a for a, y in zip(w, ys)]; loft(B, [[(s * a, y, .150 + .02 * max(0, abs(y) - 1.7)) for s in (-1, -.5, 0, .5, 1)] for a, y in zip(w, ys)], DARK, face=(0, 0, -5))
    if not FINE: panel(B, BODY, P['scoop'], DARK, gap=0, lip=0); panel(B, BODY, P['lamp'], col(.35, .36, .38, .1), gap=0, lip=0); [panel(B, BODY, P[n], DARK, gap=0, lip=0) for n in ('grille', 'vent', 'plate', 'diff')]; panel(B, BODY, P['fog'], col(.5, .5, .5, .2), gap=0, lip=0); panel(B, BODY, P['tail'], RED, (LAMP, .65), gap=0, lip=0)
    return P
def on(x, y): h = BODY.tree.ray_cast(V3((max(abs(x), 1e-4), y, 3)), V3((0, 0, -1))); return h[0].z
def outside(P):
    B = 'body'; F_ = V3((0, 1, 0))
    # cooling slot in the hip, with two blades
    pocket(B, BODY, P['scoop'], .085, BLK, DARK, (LACQ, .1), (MESH_, 0), d=(-1, .15, 0)); [both(lambda s, m: bm_put(B, box((.832, -.655 + .02 * j, z), (.05, .16, .006), .002, 1, Matrix.Rotation(-.12, 4, 'Z')), SATIN, mx=m)) for j, z in enumerate((.44, .54, .64))]
    # engine lid: louvres
    pocket(B, BODY, P['vent'], .020, BLK, DARK, uvf=(MESH_, 0)); n = 9
    for i in range(n): y = -1.622 - .024 * i; [loft(B, [[(x, y + dy, on(x, y) + dz) for x in np.linspace(-.415, .415, 13)] for dy, dz in ((.004, -.014), (-.006, .0005), (-.010, -.001), (-.002, -.016))], SATIN, cyc=False, face=(0, y, 3), ang=30)]
    # head lamps: a round bowl, a lens, two arcs of daylight, blinker below
    d = V3(LAMPD).normalized(); X, N, F, rim = pocket(B, BODY, P['lamp'], .13, BLK, DARK, (PLAIN, 0), (PLAIN, 0), d=LAMPD); c = V3(X[list({i for e in rim for i in e})].mean(0)); f = -d; M = axes(c + d * .045, (1, 0, 0), f)
    def arc(r0, r1, a0, a1, z, k, uv, h=.006, n=16): G = [[(r * math.cos(a), r * math.sin(a), q) for r, q in ((r0, z), (r0, z + h), (r1, z + h), (r1, z))] for a in np.linspace(a0, a1, n)]; [loft(B, G, k, uv, caps=(1, 1), cyc=True, ang=30, mx=(MIR if s < 0 else Matrix()) @ M) for s in (1, -1)]
    lens = lambda prof, k, uv, off=(0, 0): both(lambda s, m: bm_put(B, lathe(prof, 32), k, uv, mx=(m or Matrix()) @ M @ Matrix.Translation((*off, 0))))
    lens([(.104, .010), (.098, -.018), (.05, -.035), (0, -.035)], SATIN, (PLAIN, 0)); lens([(.050, -.03), (.050, .010), (.045, .014), (.043, .004), (.0395, .002)], CHROME, (PLAIN, 0)); lens([(.0400, .002), (.034, .013), (.020, .020), (0, .022)], WHITE, (LAMP, .25))
    for a in (0, math.pi): arc(.074, .086, a - .95, a + .95, .004, WHITE, (LAMP, .05))
    arc(.072, .088, math.pi * 1.5 - .42, math.pi * 1.5 + .42, .003, AMBER, (LAMP, .45)); arc(.074, .086, math.pi * .5 - .42, math.pi * .5 + .42, .003, SATIN, (PLAIN, 0))
    panel('glass', BODY, P['lamp'], GL, (GLASS, .2), .0022, .005); rl = loop3(BODY, CL['lamp']); hoop(B, rl, loop3(BODY, CL['lamp'], -.014), BLK)
    # nose: opening with fine mesh and three struts, a big ring lamp either side
    pocket(B, BODY, P['grille'], .075, BLK, DARK, uvf=(MESH_, 0)); [bm_put(B, box((x, 2.085 - .02 * abs(x), .350), (.012, .05, .165), .003, 1), SATIN) for x in (-.30, -.10, .10, .30)]; bm_put(B, box((0, 2.055, .350), (.46, .012, .10), .003, 1), col(.10, .10, .105, .5, 1), (MESH_, .5))
    X, N, F, rim = pocket(B, BODY, P['fog'], .060, BLK, DARK); c = V3(X.mean(0)); M = axes(c + V3((0, -.022, 0)), (1, 0, 0), (.16, 1, .05)); lens([(.0705, -.03), (.0705, .030), (.066, .034), (.060, .028), (.058, -.01), (.036, -.02)], CHROME, (PLAIN, 0)); lens([(.036, -.020), (.030, -.006), (.015, 0), (0, .001)], WHITE, (LAMP, .15)); lens([(.056, .004), (.0560, .010), (.052, .010), (.052, .004)], WHITE, (LAMP, .05))
    # lip in front, blades along the sills, fins behind
    def blade(u0, u1, o, z, t, k, n, dz=0, taper=True):
        L = np.array([BODY.at([(u * LU, .05)])[0] for u in np.linspace(u0, u1, n)]); T = np.gradient(L, axis=0); G = []
        for i, (p, q) in enumerate(zip(L, T)): e = V3((-q[1], q[0], 0)).normalized(); e = -e if e.x * p[0] < 0 or (p[0] < .1 and e.y * p[1] < 0) else e; w_ = o * (min(1, (i + 1) / n * 6, (n - i) / n * 6 if u1 < 1 else 1) if taper else 1); e = V3((0, math.copysign(1, p[1]), 0)) if i == n - 1 and u1 == 1 else e; a = V3((p[0], p[1], z)); G.append([tuple(a - e * .10), tuple(a + e * w_ + V3((0, 0, dz))), tuple(a + e * (w_ - .003) + V3((0, 0, dz + t))), tuple(a - e * .10 + V3((0, 0, t)))])
        for r in G:
            for j in range(4):
                if r[j][0] < 1e-3 or r is G[-1] and u1 == 1: r[j] = (0, r[j][1], r[j][2])
        [loft(B, G, k, (CARB, 0), cyc=True, caps=(1, 0 if u1 == 1 else 1), ang=30, mx=MIR if s < 0 else None) for s in (1, -1)]
    blade(.795, 1, .075, .124, .012, BLK, 44); blade(.375, .60, .030, .140, .014, BLK, 30)
    X, N, F, rim = pocket(B, BODY, P['diff'], .10, SK, DARK, (LACQ, .1), (PLAIN, 0), d=(0, 1, .1)); [bm_put(B, box((x, -2.01, .235), (.008, .15, .13), .002, 1), BLK, (CARB, 0)) for x in (-.40, -.24, 0, .24, .40)]
    for s in (-1, 1): bm_put(B, lathe([(.030, -.12), (.047, -.10), (.0475, .075), (.045, .080), (.041, .076), (.040, -.10)], 28, 'y', at=(s * .115, -2.055, .285), mx=Matrix.Rotation(math.pi, 4, 'Z'), cap=False), col(.42, .40, .38, .20, 1), (CAST, 0)); bm_put(B, lathe([(.041, 0), (0, .001)], 20, 'y', at=(s * .115, -2.0, .285), mx=Matrix.Rotation(math.pi, 4, 'Z')), DARK)
    # tail: a dark red band from side to side, two lines of light in it, blinkers at the ends
    panel(B, BODY, P['tail'], col(.05, .004, .004, .10), (LACQ, 0.02), .0015, .010)
    def line(z, u0, u1, r, k, uv, n=40, off=.0015): L = level(BODY, lambda x, y: z, u0, u1, n); Q = loop3(BODY, L, off); [bm_put(B, tube([tuple(q * [s, 1, 1]) for q in Q], r, 6, 1), k, uv) for s in (1, -1)]
    line(.752, .0005, .128, .0048, RED, (LAMP, .65)); line(.728, .034, .096, .0060, RED, (LAMP, .75)); line(.728, .100, .128, .0060, AMBER, (LAMP, .45), 14); line(.728, .0005, .030, .0045, WHITE, (LAMP, .85), 12)
    X, N, F, rim = pocket(B, BODY, P['plate'], .016, BLK, SATIN); y = X[:, 1].min(); word(B, 'SHOLA', .085, axes((0, y + .006, .500), (1, 0, 0), (0, -1, .06)), CHROME, wide=1.35, deep=.006)
    word(B, 'RS', .050, axes((-.42, float(BODY.at([BODY.uv((.42, -4, .655), (0, 1, 0))])[0][1]) - .002, .640), (1, -.10, 0), (-.10, -1, .1)), BLK, deep=.004)
    # ducktail
    G = []
    for x in np.linspace(-1, 1, sg(33, 9)):
        q = .615 * x; h = .058 * (1 - abs(x) ** 5) + .001; e = -.05 * abs(x) ** 3; z = lambda y: on(q, y); G.append([(q, -1.845 - e, z(-1.845 - e) - .002), (q, -1.95 - e, z(-1.95 - e) + h * .42), (q, -2.045 - e, z(-1.99 - e) + h), (q, -2.058 - e, z(-1.99 - e) + h - .004), (q, -2.050 - e, z(-1.99 - e) + h - .012), (q, -2.005 - e, z(-2.0 - e) - .010)])
    loft(B, G, PNT, (LACQ, .9), cyc=False, face=(0, -1.9, 5), ang=42)
    word(B, 'SHOLA', .042, axes((0, 1.93, on(0, 1.93) + .0015), (1, 0, 0), (0, .35, 1)), BLK, deep=.003, wide=1.3)
    # wipers
    for x0, x1 in ((-.52, .02), (.02, .50)):
        g = lambda x, y: (x, y, TOP.tree.ray_cast(V3((max(1e-4, abs(x)), y, 3)), V3((0, 0, -1)))[0].z + .010); y0, y1 = 1.0 - .16 * x0 ** 2 * 2.2 - .035, 1.0 - .16 * x1 ** 2 * 2.2 - .05; bm_put(B, tube([g(x0 + (x1 - x0) * t, (y0 + (y1 - y0) * t)) for t in np.linspace(0, 1, 7)], .0045, 6, 1), TRIM)
def greenhouse():
    st = .055 if FINE else .16; B = 'body'; P = cut(TOP, CT, st); lip, gap = (.018, .0015) if FINE else (0, 0); panel(B, TOP, P['rest'], PNT, (LACQ, .9), gap, lip, back=ROOF if FINE else None, thick=.024)
    if not FINE: [panel(B, TOP, P[n], GL, (GLASS, .9), gap=0, lip=0) for n in ('win', 'quart', 'screen', 'rear')]; panel(B, TOP, P['frame'], TRIM, (LACQ, .1), gap=0, lip=0); return P
    for s, n in ((1, 'R'), (-1, 'L')): panel('door' + n, TOP, P['frame'], TRIM, (LACQ, .1), gap, .022, (s,), TRIM); panel('glass' + n, TOP, P['win'], GL, (GLASS, .5), 0, 0, (s,), off=-.007)
    for n, L in (('quart', CT['quart']), ('screen', CT['screen']), ('rear', CT['rear'])):
        panel('glass', TOP, P[n], GL, (GLASS, .5), 0, 0, off=-.006)
        X, N, F, rim = panel('_', TOP, P[n], GL, lip=0, gap=0); NODE.pop('_')      # a black edge, printed on the glass
        In = {}; 
        for a, b in rim:
            t = X[b] - X[a]; q = np.cross(N[a] + N[b], t); q /= np.linalg.norm(q) + 1e-12
            if np.dot(q, X[F].mean((0, 1)) - X[a]) < 0 and n != 'screen': pass
            for i in (a, b): In.setdefault(i, []).append(q)
        w_ = .030 if n != 'quart' else .014
        for a, b in rim:
            if X[a, 0] < 1e-3 and X[b, 0] < 1e-3: continue
            e = lambda i: X[i] + (lambda v: v / max(.5, np.linalg.norm(v) ** 2))(np.mean(In[i], 0)) * w_; Q = np.array([X[a], X[b], e(b), e(a)]); Q[:, 0] = np.where(X[[a, b, b, a], 0] < 1e-3, 0, Q[:, 0]); nn = N[a]
            for o, sg_ in ((-.004, 1), (-.009, -1)):
                for s in (1, -1): M = np.array([s, 1, 1]); f = np.array([[0, 1, 2], [0, 2, 3]]); f = f if sg_ * s > 0 else f[:, ::-1]; put(B, (Q + nn * o) * M, np.tile(nn * sg_, (4, 1)) * M, f, TRIM, (LACQ, .1))
    return P
def door_parts():
    for s, n in ((1, 'doorR'), (-1, 'doorL')):
        m = MIR if s < 0 else None; q = lambda bm, k, uv=(PLAIN, 0): bm_put(n, bm, k, uv, mx=m)
        # mirror: a rounded shell on a slim arm
        c = V3((.935, .565, .972)); G = []
        for y, w_, h_ in ((-.046, .086, .050), (-.044, .092, .056), (-.010, .094, .058), (.030, .084, .050), (.052, .060, .034), (.062, .026, .012)): G.append([(c.x + math.copysign(abs(math.cos(t)) ** .75, math.cos(t)) * w_, c.y + y + .14 * (math.cos(t) * w_ > 0) * 0 - .25 * math.cos(t) * w_, c.z + math.copysign(abs(math.sin(t)) ** .75, math.sin(t)) * h_) for t in [TAU * j / sg(28, 10) for j in range(sg(28, 10))]])
        loft(n, G, PNT, (LACQ, .9), cyc=True, caps=(0, 1), ang=60, mx=m); loft(n, [G[0], [(c.x + (p[0] - c.x) * .95, p[1] + .010, c.z + (p[2] - c.z) * .92) for p in G[0]]], TRIM, cyc=True, mx=m, face=tuple(c)); r = [(c.x + (p[0] - c.x) * .95, p[1] + .010, c.z + (p[2] - c.z) * .92) for p in G[0]]; bm = bmesh.new(); f = bm.faces.new([bm.verts.new(p) for p in r]); bm.normal_update(); (bmesh.ops.reverse_faces(bm, faces=[f]) if f.normal.y > 0 else None); xs = [p[0] for p in r]; zs = [p[2] for p in r]; mu = (lambda P, N, s=s: np.stack([(13.01 + .98 * ((.66 + .32 * (np.abs(P[:, 0]) - min(xs)) / (max(xs) - min(xs))) if s < 0 else (.34 - .32 * (np.abs(P[:, 0]) - min(xs)) / (max(xs) - min(xs))))) / 16, .08 + .84 * (P[:, 2] - min(zs)) / (max(zs) - min(zs))], 1)); bm_put(n, bm, MIRR, mu, mx=m)
        q(tube([(.735, .575, .912), (.800, .572, .915), (.880, .567, .935)], [.022, .016, .018], 8, 3), TRIM, (LACQ, .1))
        # outer handle, a flap that lies flush
        h = BODY.tree.ray_cast(V3((3, -.375, .735)), V3((-1, 0, 0))); o = h[0]; q(box(o + V3((.002, 0, 0)), (.010, .150, .026), .004, 2), PNT, (LACQ, .9)); q(box(o + V3((.0035, 0, -.018)), (.004, .150, .010), .001, 1), DARK)
        # inside: arm rest, handle, strap, loudspeaker, sill
        x = .775; q(egg([(-.33, x - .015, .585, .022, .022), (-.30, x - .022, .588, .038, .030), (-.05, x - .025, .590, .042, .032), (.15, x - .020, .600, .036, .030), (.33, x - .005, .620, .022, .022)], sg(16, 8), .8), LEA, (HIDE, 0)); q(tube([(x - .035, .12, .665), (x - .052, .20, .672), (x - .035, .28, .680)], .008, 8, 5), ALU, (CAST, 0)); q(box((x - .012, .20, .675), (.012, .12, .034), .005, 2), TRIM); q(lathe([(.088, 0), (.090, .008), (.084, .012), (.080, .007), (0, .004)], 32, 'x', at=(x - .004, .40, .42), mx=Matrix.Rotation(math.pi, 4, 'Z')), TRIM, (MESH_, 0)); q(box((x - .045, .06, .842), (.030, .90, .022), .008, 2), LEA, (HIDE, 0)); q(box((x - .058, .10, .612), (.018, .11, .008), .002, 1), TRIM); [q(box((x - .060, .07 + .03 * i, .619), (.012, .018, .008), .002, 1), SATIN) for i in range(3)]
        q(tube([(x - .016, -.36, .775), (x - .012, -.10, .770), (x - .012, .20, .765), (x - .016, .46, .752)], .0022, 5, 3), STI)
def seats():
    I = 'inside'
    for s in (-1, 1): seat(I, (s * .36, .10, .335), LEA, LEA2, .50, .66, .36, stitch=STI); [bm_put(I, box((s * .36 + d, -.14, .215), (.03, .52, .05), .006, 1), SATIN, (CAST, 0)) for d in (-.17, .17)]; bm_put(I, box((s * .15, -.32, .37), (.020, .03, .12), .005, 1), BLK); bm_put(I, box((s * .15, -.32, .432), (.022, .034, .02), .004, 1), RED * [1, 1, 1, 0] + [0, 0, 0, .8])
    for s in (-1, 1):      # belts: from the pillar to the reel
        G = [[(s * x + d * .0, y + d, z) for d in (-.022, .022)] for x, y, z in ((.560, -.555, 1.075), (.640, -.545, .88), (.690, -.53, .60), (.700, -.53, .34))]; [loft(I, G, BLK, (CARPET, 0), face=(f, -.5, .7)) for f in (-9, 9)]
        for sd in (0, 1):      # little seats at the back
            pass
        P = [(-.60, .385), (-.70, .355), (-.80, .350), (-.86, .37), (-.89, .45), (-.95, .60), (-1.02, .74), (-1.06, .80), (-1.12, .82)]; x = lambda t: s * (.085 + .43 * t); w_ = lambda t: .035 * (2 * abs(t - .5)) ** 3; loft(I, [[(x(t), y + w_(t) * .7, z + w_(t)) for t in np.linspace(0, 1, 9)] for y, z in P], LEA2, (SUEDE, 0), face=(s * .3, .5, 2), ang=60)
def cabin():
    I = 'inside'; W_ = .715; ys = [.93, .84, .72, .55, .20, -.20, -.50, -.60]
    zf = lambda y: .205 + max(0, y - .62) * 1.05; R = []
    for y in ys: z = zf(y); t = .37 if y < .5 else .37 + (y - .5) * .4; R.append([(-W_, y, .40), (-W_, y, z + .03), (-W_ + .03, y, z), (-.16, y, z), (-.125, y, z + .04), (-.105, y, t - .02), (-.08, y, t), (.08, y, t), (.105, y, t - .02), (.125, y, z + .04), (.16, y, z), (W_ - .03, y, z), (W_, y, z + .03), (W_, y, .40)])
    loft(I, R, CARP, (CARPET, 0), face=(0, 0, 5), ang=30); loft(I, [[(x, .93, z) for x in (-W_, -.3, .3, W_)] for z in (.35, .75)], CARP, (CARPET, 0), face=(0, 0, .5))
    [loft(I, [[(s * W_, y, z) for y in (.93, .60)] for z in (.22, .84)], CARP, (CARPET, 0), face=(0, .7, .5)) for s in (1, -1)]
    # behind: box round the little seats, shelf under the rear window
    [loft(I, [[(s * .70, -.50, z), (s * .62, -.70, z), (s * .56, -1.12, z)] for z in (.22, .60, .90)], CARP, (CARPET, 0), face=(0, -.7, .6)) for s in (1, -1)]; loft(I, [[(x, -.58, z) for x in (-.62, 0, .62)] for z in (.22, .385)], CARP, (CARPET, 0), face=(0, 5, .3)); loft(I, [[(-.09, y, z + .03), (.09, y, z + .03)] for y, z in ((-.60, .385), (-.86, .37), (-1.02, .74), (-1.12, .84))], CARP, (CARPET, 0), face=(0, 0, 2)); loft(I, [[(-.66, y, z), (0, y, z + .02), (.66, y, z)] for y, z in ((-1.10, .835), (-1.30, .885), (-1.60, .905))], CARP, (CARPET, 0), face=(0, 0, 3))
    # dashboard: a long level shelf with a leather band and a row of round dials
    sec = [(1.10, .880), (.98, .902), (.70, .925), (.56, .930), (.515, .922), (.500, .905), (.502, .880), (.515, .866), (.512, .800), (.518, .790), (.545, .700), (.575, .640), (.62, .612), (.80, .600)]; xs = np.linspace(-.735, .735, sg(41, 15)); G = [[(x, y - .10 * abs(x / .735) ** 3 * (y < .75) + (.0 if y < .75 else -.16 * (x / .735) ** 2), z - .025 * abs(x / .735) ** 4) for y, z in sec] for x in xs]; col_ = lambda a, b, k, uv: loft(I, [r[a:b] for r in G], k, uv, face=(0, 0, 1.6 if a < 5 else .8) if a < 3 else (0, -2, .8), ang=50); col_(0, 6, LEA, (HIDE, 0)); col_(5, 8, LEA, (HIDE, 0)); col_(7, 9, LEA2, (HIDE, 0)); col_(8, 14, LEA, (HIDE, 0)); [bm_put(I, tube([tuple(V3(r[j]) + V3((0, -.002, o))) for r in G[::2]], .0018, 5, 1), STI) for j, o in ((6, -.004), (4, .002))]
    # hood over the dials
    c = V3((X0, .455, .910)); H = []
    for y, gx, gz in ((.62, .205, .060), (.50, .212, .072), (.425, .215, .078), (.420, .212, .075), (.425, .205, .068), (.50, .200, .062)): H.append([(c.x + gx * math.copysign(abs(math.cos(t)) ** .55, math.cos(t)), y, c.z - .010 + (gz + .010) * abs(math.sin(t)) ** .6) for t in np.linspace(0, math.pi, sg(29, 11))])
    loft(I, H[:4], LEA, (HIDE, 0), face=(X0, .5, 3), ang=50); loft(I, H[3:], DARK, face=(X0, .4, .90)); loft(I, [[(X0 - .21, y, .894), (X0 + .21, y, .894)] for y in (.421, .52)], DARK, face=(X0, .4, 2)); loft(I, [[(X0 - .208, .460, z), (X0 + .208, .460, z)] for z in (.88, .968)], DARK, face=(X0, -2, .93)); loft(I, [[(X0 - .214, .4215, z), (X0 + .214, .4215, z)] for z in (.862, .8945)], LEA, (HIDE, 0), face=(X0, -2, .88)); loft(I, [[(X0 - .214, y, .862), (X0 + .214, y, .862)] for y in (.4215, .53)], LEA, (HIDE, 0), face=(X0, .4, -2))
    for i, r in zip(range(-2, 3), (.030, .034, .043, .034, .030)): x = X0 + (0, .083, .156)[abs(i)] * (1 if i > 0 else -1); bm_put(I, lathe([(r + .0045, 0), (r + .0045, .008), (r + .001, .009), (r, .002)], 32, 'y', at=(x, .4585, .938), mx=Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Rotation(.0, 4, 'X')), CHROME)
    PAR['dial'] = [X0, .4590, .938, .40, .10, 0.]
    # middle: a screen, round vents, knobs; lever and hand brake on the tunnel
    bm_put(I, box((.03, .494, .838), (.262, .020, .076), .006, 2), TRIM); PAR['nav'] = [.03, .483, .838, .246, .066]
    for x in (-.655, .215, .315, .655): dy = -.10 * abs(x / .735) ** 3; bm_put(I, lathe([(.036, -.01), (.037, .012), (.031, .016), (.029, .004), (.012, .002), (.010, .010), (0, .011)], 28, 'y', at=(x, .508 + dy, .834), mx=Matrix.Rotation(math.pi, 4, 'Z')), ALU, (CAST, 0)); [bm_put(I, box((x, .500 + dy, .834 + .012 * j), (.054, .012, .002)), BLK) for j in (-1, 0, 1)]
    for x in (-.055, .03, .115): bm_put(I, lathe([(.021, 0), (.020, .018), (.017, .021), (0, .021)], 24, 'y', at=(x, .528, .755), mx=Matrix.Rotation(math.pi, 4, 'Z')), ALU, (CAST, 0)); bm_put(I, box((x, .506, .768), (.002, .002, .010)), RED * [1, 1, 1, 0] + [0, 0, 0, .8])
    [bm_put(I, box((-.04 + .035 * i, .548, .700), (.026, .016, .014), .003, 1), SATIN) for i in range(5)]
    dy = lambda x, z: float(np.interp(z, [.612, .640, .700, .790], [.62, .575, .545, .518])) - .10 * abs(x / .735) ** 3; bm_put(I, tube([(x, dy(x, z) - .0005, z) for x, z in dense([(.24, .775), (.62, .775), (.62, .655), (.24, .655), (.24, .775)], .04, False)], .0022, 5, 1), DARK); bm_put(I, box((.43, dy(.43, .752) - .006, .752), (.06, .012, .012), .003, 1), ALU, (CAST, 0))
    bm_put(I, box((0, .10, .378), (.15, .62, .02), .008, 2), TRIM, (CARB, 0)); bm_put(I, lathe([(.045, 0), (.034, .02), (.018, .06), (.0, .06)], 20, at=(0, .27, .385)), LEA, (HIDE, 0)); bm_put(I, cyl((0, .27, .42), (0, .262, .530), .0065, 10), STEEL); bm_put(I, lathe([(0, -.030), (.016, -.028), (.024, -.008), (.0255, .008), (.018, .024), (0, .028)], 24, at=(0, .261, .548)), LEA2, (HIDE, 0))
    bm_put(I, tube([(.05, -.10, .40), (.05, .00, .425), (.05, .075, .440)], [.012, .010, .013], 10, 4), LEA, (HIDE, 0)); [bm_put(I, lathe([(.040, 0), (.042, .006), (.036, .007), (.035, -.03), (0, -.03)], 24, at=(0, -.19 - .095 * j, .388)), SATIN) for j in (0, 1)]
    # pedals, steering column with its two stalks
    for x, w_, y, z in ((X0 + .10, .055, .70, .315), (X0 + .0, .075, .68, .335), (X0 - .10, .06, .68, .335)): bm_put(I, box((x, y, z), (w_, .010, .085 if w_ < .06 else .062), .004, 2, Matrix.Rotation(-.55, 4, 'X')), ALU, (DISC, .5)); bm_put(I, tube([(x, y + .01, z), (x, y + .06, z + .10), (x, y + .13, z + .22)], .008, 8, 4), BLK)
    a = V3((0, math.cos(WHT), -math.sin(WHT) * -1)); a = V3((0, math.cos(WHT), math.sin(WHT))); wc = V3(WHC); bm_put(I, rod(wc + a * .055, wc + a * .42, [(.034, 0), (.046, .03), (.050, .30), (.040, 1)], 18), LEA, (HIDE, 0)); [bm_put(I, tube([wc + a * .085, wc + a * .080 + V3((s * .08, 0, .004)), wc + a * .066 + V3((s * .150, 0, .012))], [.007, .006, .009], 8, 4), TRIM) for s in (-1, 1)]
    # mirror under the roof, visors, roof lamp
    c = V3((0, .235, 1.150)); bm_put(I, tube([(0, .215, 1.225), (0, .240, 1.200), (0, .243, 1.165)], .007, 8, 4), TRIM); M = axes(c, (1, .08, 0), (0, -1, -.10)); G = [[(math.copysign(abs(math.cos(t)) ** .5, math.cos(t)) * w_, math.copysign(abs(math.sin(t)) ** .6, math.sin(t)) * h, z) for t in [TAU * j / 28 for j in range(28)]] for w_, h, z in ((.05, .012, -.026), (.112, .030, -.016), (.118, .034, 0), (.116, .032, .004))]; loft(I, G, TRIM, cyc=True, caps=(1, 0), mx=M, ang=60); bm = grid([[(p[0], p[1], .002) for p in G[2]], [(p[0] * .3, p[1] * .1, .002) for p in G[2]]]); bm.free(); bm = bmesh.new(); bm.faces.new([bm.verts.new((p[0], p[1], .003)) for p in G[3]]); bm_put('mirror', bm, MIRR, lambda P, N: np.stack([(13.01 + .98 * (.5 - .22 * P[:, 0] / .117)) / 16, .5 + .42 * (P[:, 2] - 1.150) / .034], 1), mx=M)
    PAR['mir'] = [0, .235, 1.150, .232, .064]
    zr = lambda x, y: TOP.tree.ray_cast(V3((abs(x), y, 3)), V3((0, 0, -1)))[0].z
    for s in (-1, 1): a = math.atan((zr(s * .3, .06) - zr(s * .3, -.04)) / .10); b = math.atan((zr(s * .4, .01) - zr(s * .2, .01)) / .2); bm_put(I, box((s * .30, .01, zr(s * .3, .01) - .040), (.27, .12, .009), .004, 2, Matrix.Rotation(a, 4, 'X') @ Matrix.Rotation(-b, 4, 'Y')), ROOF, (SUEDE, 0))
    bm_put(I, box((0, -.08, 1.258), (.10, .07, .012), .004, 1), col(.5, .5, .48, .4))
def wheels():
    for n, w_ in (('wF', .118), ('wR', .148)):
        rr = .254; tyre(n, RW, rr, w_); m = sg(60, 14); ox = w_ * .96
        loft(n, spin_([(rr - .012, -w_ * .9), (rr - .030, -w_ * .7), (rr - .030, ox * .62), (.206, ox * .70)], m), col(.18, .18, .185, .40, 1), (CAST, 0), cyc=True, face=(0, 0, 0) if False else None, ang=30)
        W = col(.62, .62, .63, .30); loft(n, spin_([(rr - .010, ox - .012), (rr + .004, ox - .002), (rr - .002, ox + .003), (rr - .010, ox), (.206, ox * .93), (.200, ox * .90), (.200, ox * .60)], m), W, (LACQ, .1), cyc=True, face=(9, 0, 0), ang=30)
        if FINE:
            for i in range(20):      # slots in the outer ring
                a0 = TAU * i / 20; G = [[(ox * .93 + (ox - ox * .93) * (r - .206) / (rr - .010 - .206) + .0012, r * math.sin(a), r * math.cos(a)) for r in (.217, .232)] for a in np.linspace(a0 - .085, a0 + .085, 5)]; loft(n, G, DARK, face=(9, 0, 0))
        k = col(.42, .42, .43, .24, 1); N_ = 10
        for i in range(N_):      # thin spokes in pairs
            for s in (-1, 1):
                a = TAU * i / N_; r = [.040, .10, .150, .204]; d = [.008 * s, .012 * s, .018 * s, .027 * s]; x = [ox * .52, ox * .40, ox * .42, ox * .66]; G = []
                for r_, d_, x_, h in zip(r, d, x, (.013, .0095, .0080, .0095)): t = V3((0, math.cos(a), -math.sin(a))); c = V3((x_, r_ * math.sin(a), r_ * math.cos(a))) + t * d_; G.append([tuple(c + t * h * p + V3((q, 0, 0))) for p, q in ((-1, -.022), (-.85, 0), (-.3, .006), (.3, .006), (.85, 0), (1, -.022))])
                loft(n, G, k, (CAST, 0), cyc=True, caps=(1, 1), ang=40)
        bm_put(n, lathe([(.060, ox * .30), (.060, ox * .48), (.052, ox * .54), (.036, ox * .56), (.036, ox * .56 + .022), (.030, ox * .56 + .026), (0, ox * .56 + .026)], sg(36, 10), 'x'), k, (CAST, 0)); bm_put(n, lathe([(.024, ox * .56 + .024), (.024, ox * .56 + .040), (.018, ox * .56 + .042), (0, ox * .56 + .036)], 6, 'x'), RED * [1, 1, 1, 0] + [0, 0, 0, .7], (LACQ, 0)) if FINE else None
        disc(n, .120, .188, .0) if FINE else None
    if FINE:
        for s, q in ((1, 'R'), (-1, 'L')): caliper('cF' + q, .188, 0, -1.35, col(.03, .035, .045, .35), s); caliper('cR' + q, .182, 0, 1.35, col(.03, .035, .045, .35), s)
WX = {'F': .815, 'R': .842}
def build():
    P = shell(); outside(P) if FINE else None; greenhouse()
    if FINE: door_parts(); seats(); cabin(); steering('steer', .178, ALC, SATIN, STI)
    wheels()
    AT = {'doorR': PIV, 'doorL': (-PIV[0], *PIV[1:]), 'glassR': PIV, 'glassL': (-PIV[0], *PIV[1:])}
    return {'at': AT}
# for the game: outline seen from above in front and behind, lamps, seat, door handle, where a hand finds the pull (x right, y up, z back)
EXTRA = {'plan': [[.80, 2.14, -.80, -2.13]], 'lamp': [.66, .70, -1.84], 'tail': [.56, .74, 2.07], 'seat': [-.36, .435, .245], 'handle': [.90, .735, .375], 'pull': [.72, .67, -.20], 'open': 1.12, 'pedal': [.70, .27]}

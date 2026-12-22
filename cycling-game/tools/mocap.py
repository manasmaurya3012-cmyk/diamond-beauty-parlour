"""Real motion capture for the player -> assets/moves.json
Source: CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu, free to use), as fitted to a skeleton by the dm_control project
(https://storage.googleapis.com/dm_control/cmu_2020_dfe3e9e0.h5, saved as $SCRATCH/mocap/cmu.h5). Retargets clips to the player's bones,
cuts clean loops, removes the drift, puts the feet on the ground and marks when each foot carries weight."""
import os, json, base64, h5py, numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d as smooth
S = os.environ.get('SCRATCH', '/tmp/claude-0/s/123585003516/scratchpad') + '/mocap/'; OUT = os.path.dirname(os.path.abspath(__file__)) + '/../assets/moves.json'; K = 1.04; DT = .03
F = h5py.File(S + 'cmu.h5'); rig = [x for x in json.load(open(os.path.dirname(OUT) + '/man.gltf.json'))['nodes'] if x.get('name') == 'man'][0]['extras']; J = {k: np.array(v) for k, v in rig['joints'].items()}; TOE = {s: np.array(rig['ends']['toeEnd' + s]) for s in 'LR'}
BODY = 'lhipjoint lfemur ltibia lfoot ltoes rhipjoint rfemur rtibia rfoot rtoes lowerback upperback thorax lowerneck upperneck head x lclavicle lhumerus lradius lwrist lhand lfingers lthumb rclavicle rhumerus rradius rwrist rhand rfingers rthumb'.split()
z = np.load(S + 'zero.npz'); Z = {n: (p, Ro.from_quat(q[[1, 2, 3, 0]])) for n, p, q in zip(z['names'], z['pos'], z['quat'])}; C = Ro.from_matrix([[1, 0, 0], [0, 0, 1], [0, -1, 0]])     # z up -> y up
MAP = dict(hips='lhipjoint', spine='upperback', chest='thorax', neck='upperneck', head='head'); PAR = dict(rig['rig'])
for s, c in (('L', 'l'), ('R', 'r')): MAP |= {'clav' + s: c + 'clavicle', 'uarm' + s: c + 'humerus', 'farm' + s: c + 'radius', 'hand' + s: c + 'hand', 'thigh' + s: c + 'femur', 'shin' + s: c + 'tibia', 'foot' + s: c + 'foot'}
NAMES = list(MAP)
def arc(a, b): a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); return Ro.from_rotvec(v / (np.linalg.norm(v) + 1e-12) * np.arccos(np.clip(a @ b, -1, 1)))
A = {n: Ro.identity() for n in NAMES}
for s, c in (('L', 'l'), ('R', 'r')):
    for me, a, b, za, zb in (('clav', 'clav', 'uarm', 'clavicle', 'humerus'), ('uarm', 'uarm', 'farm', 'humerus', 'radius'), ('farm', 'farm', 'hand', 'radius', 'wrist'), ('hand', 'hand', 'fa', 'wrist', 'fingers'), ('thigh', 'thigh', 'shin', 'femur', 'tibia'), ('shin', 'shin', 'foot', 'tibia', 'foot')): A[me + s] = arc(J[b + s] - J[a + s], Z[c + zb][0] - Z[c + za][0])
    A['clav' + s] = Ro.from_euler('z', -6 if s == 'L' else 6, degrees=True)      # relaxed, sloping shoulders
    A['foot' + s] = arc(np.array([0, 0, 1.]), np.array([Z[c + 'toes'][0][0] - Z[c + 'foot'][0][0], 0, Z[c + 'toes'][0][2] - Z[c + 'foot'][0][2]]))
def load(k):
    w = F['CMU_' + k]['walkers/walker_0']; P = np.array(w['body_positions']).T.reshape(-1, 31, 3); Q = np.array(w['body_quaternions']).T.reshape(-1, 31, 4); g = {}
    for n in NAMES:
        i = BODY.index(MAP[n]); g[n] = C * Ro.from_quat(Q[:, i][:, [1, 2, 3, 0]]) * Z[MAP[n]][1].inv() * A[n]
    for s in 'LR': g['hand' + s] = g['farm' + s] * Ro.from_rotvec((g['farm' + s].inv() * g['hand' + s]).as_rotvec() * .3)       # wrist markers are noisy
    return C.apply(P[:, 0]), g
def fk(hip, g):       # joint positions of my skeleton, model units
    n = len(hip); at = {'hips': hip}
    def pos(j):
        if j not in at: p = PAR[j]; at[j] = pos(p) + g[p].apply(np.tile(J[j] - J[p], (n, 1)))
        return at[j]
    for j in NAMES: pos(j)
    out = {}
    for s in 'LR': f = J['foot' + s]; out[s] = {k: at['foot' + s] + g['foot' + s].apply(np.tile(v - f, (n, 1))) for k, v in dict(heel=np.array([f[0], 0, f[2] - .045]), ball=np.array([J['toe' + s][0], 0, J['toe' + s][2]])).items()}
    return at, out
LEG = (np.linalg.norm(J['shinL'] - J['thighL']) + np.linalg.norm(J['footL'] - J['shinL'])) / .83    # my leg against theirs
def turn(g, yaw): q = Ro.from_euler('y', yaw); return {n: q * r for n, r in g.items()}
def flatfeet(hip, g):  # the mocap foot's own zero is a little off: when the weight is on it, the sole is flat
    for s in 'LR':
        at, o = fk(hip, g); b = o[s]['ball']; h = o[s]['heel']; v = np.linalg.norm(np.gradient(at['foot' + s], axis=0), axis=1); m = v < np.percentile(v, 18); d = (b - h)[m]; p = np.median(np.arctan2(d[:, 1], np.hypot(d[:, 0], d[:, 2]))); f = g['foot' + s].apply([0, 0, 1.]); yaw = np.arctan2(f[:, 0], f[:, 2]); ax = np.stack([np.cos(yaw), 0 * yaw, -np.sin(yaw)], 1); g['foot' + s] = Ro.from_rotvec(ax * p) * g['foot' + s]
        up = g['foot' + s].apply([0, 1., 0])[m]; side = np.median(np.einsum('ij,ij->i', up, ax[m])); fw = np.stack([np.sin(yaw), 0 * yaw, np.cos(yaw)], 1); g['foot' + s] = Ro.from_rotvec(fw * np.arcsin(side)) * g['foot' + s]
def res(t, T, R): return Slerp(T, R)(t)
def sub(hip, g, t): T = np.arange(len(hip)); return np.stack([np.interp(t, T, hip[:, i]) for i in range(3)], 1), {n: res(t, T, r) for n, r in g.items()}
def close_loop(hip, g, n):       # n + 1 samples whose ends nearly meet -> n samples that do
    w = np.arange(n + 1) / n; h = hip - (w - .5)[:, None] * (hip[-1] - hip[0]); G = {}
    for k, r in g.items(): e = (r[0] * r[-1].inv()).as_rotvec(); G[k] = (Ro.from_rotvec((w - .5)[:, None] * e) * r)[:n]
    return h[:n], G
def even(h, G, k):                # part of the way to a stride whose left and right halves match
    n = len(h); q = lambda r: Ro.from_quat(r.as_quat() * [1, -1, -1, 1]); sw = lambda a: a[:-1] + {'L': 'R', 'R': 'L'}[a[-1]] if a[-1] in 'LR' else a; o = {}
    for a, r in G.items(): m = q(Ro.from_quat(np.roll(G[sw(a)].as_quat(), -n // 2, 0))); o[a] = r * Ro.from_rotvec((r.inv() * m).as_rotvec() * k * .5)
    return h * (1 - k * .5) + np.roll(h, -n // 2, 0) * [-1, 1, 1] * k * .5, o
def level(g, up=0):               # eyes on the horizon on average
    f = g['head'].apply([0, 0, 1.]).mean(0); q = Ro.from_rotvec([np.arctan2(f[1], f[2]) - up, 0, 0]); g['head'] = q * g['head']; g['neck'] = Ro.from_rotvec(q.as_rotvec() * .5) * g['neck']
def arms(g, deg):                 # room for the hoodie
    for s, d in (('L', 1), ('R', -1)):
        ax = g['chest'].apply([0, 0, 1.]); q = Ro.from_rotvec(ax * np.radians(deg) * d)
        for n in ('uarm', 'farm', 'hand'): g[n + s] = q * g[n + s]
def ground(hip, g, fly=False):
    _, o = fk(hip, g); low = np.min([o[s][k][:, 1] for s in 'LR' for k in ('heel', 'ball')], 0); return hip - np.array([0, 1, 0]) * (low[:, None] if not fly else np.percentile(low, 12))
clips = {}
def put(name, hip, g, v=0, dur=0, con=None, **o):
    q = np.stack([g[n].as_quat() for n in NAMES], 1)
    for i in range(1, len(q)): q[i] *= np.where((q[i] * q[i - 1]).sum(-1, keepdims=True) < 0, -1, 1)
    clips[name] = dict(n=len(hip), v=round(float(v), 3), dur=round(float(dur), 4), hip=np.round(hip * 1e4).astype(int).tolist(), q=base64.b64encode(np.round(q * 32767).astype('<i2').tobytes()).decode(), **({'con': con} if con else {}), **o)
def loop(name, k, a=0, b=None, N=32, arm=-7, fly=False):
    hip, g = load(k); hip = hip[a:b]; g = {n: r[a:b] for n, r in g.items()}; d = hip[-1] - hip[0]; yaw = np.arctan2(d[0], d[2]); g = turn(g, -yaw); hip = Ro.from_euler('y', -yaw).apply(hip) * LEG; T = np.arange(len(hip)); flatfeet(hip, g)
    at, o = fk(hip, g); fw = {s: smooth(at['foot' + s][:, 2] - hip[:, 2], 1) for s in 'LR'}; pk = [i for i in range(1, len(T) - 1) if fw['L'][i] >= fw['L'][i - 1] and fw['L'][i] > fw['L'][i + 1] and fw['L'][i] > fw['L'].max() * .6]; best = None
    for i in pk:
        for j in pk:
            if 14 < j - i < 60 and not any(i < q < j for q in pk): e = sum((g[n][i] * g[n][j].inv()).magnitude() for n in NAMES); best = min(best or (9e9,), (e, i, j))
    if not best: print(name, 'no cycle', pk, len(T)); return
    e, i, j = best; par = lambda f, c: 0 if not 0 < c < len(f) - 1 else (f[c - 1] - f[c + 1]) / (2 * (f[c - 1] - 2 * f[c] + f[c + 1]) + 1e-9)
    ia, ja = i + par(fw['L'], i), j + par(fw['L'], j); t = np.linspace(ia, ja, N + 1); h, G = sub(hip, g, np.clip(t, 0, len(T) - 1)); dur = (ja - ia) * DT; dist = h[-1, 2] - h[0, 2]; h[:, 2] -= h[0, 2] + np.linspace(0, dist, N + 1); h[:, 2] -= h[:, 2].mean() - .0; h[:, 0] -= np.linspace(h[0, 0], h[-1, 0], N + 1); h[:, 0] -= h[:, 0].mean(); h, G = close_loop(h, G, N); h, G = even(h, G, .6); arms(G, arm); level(G)
    # weight on a foot: low and moving back with the ground
    h = ground(h, G, fly); 
    if not fly: h[:, 1] = np.real(np.fft.ifft(np.fft.fft(h[:, 1]) * (np.abs(np.fft.fftfreq(N, 1 / N)) < 7)))
    _, o = fk(h, G); W = {}; con = {}; vs = []
    for s in 'LR':
        lo = np.minimum(o[s]['heel'][:, 1], o[s]['ball'][:, 1]); pt = np.where((o[s]['heel'][:, 1] < o[s]['ball'][:, 1])[:, None], o[s]['heel'], o[s]['ball']); vz = np.minimum(np.gradient(np.r_[o[s]['heel'][-1:, 2], o[s]['heel'][:, 2], o[s]['heel'][:1, 2]])[1:-1], np.gradient(np.r_[o[s]['ball'][-1:, 2], o[s]['ball'][:, 2], o[s]['ball'][:1, 2]])[1:-1]) / (dur / N); W[s] = (lo, vz)
        m = lo < .025; vs.append(-np.median(vz[m])); con[s] = m
    v = float(np.mean(vs)); C_ = {}
    for s in 'LR': m = con[s] & (W[s][1] < -.35 * v); C_[s] = [int(x) for x in m]
    print(name, k, 'cycle %.2fs err %.2f speed %.2f (path %.2f)' % (dur, best[0], v * K, dist / dur * K), 'L', ''.join(map(str, C_['L'])), 'R', ''.join(map(str, C_['R']))); put(name, h, G, v * K, dur, C_)
def shot(name, k, t0, t1, take=None, land=None, hz=30, arm=-7, blendloop=0, still=False):
    hip, g = load(k); T = np.arange(len(hip)) * DT; n = int(round((t1 - t0) * hz)) + 1; hip, g = sub(hip * LEG, g, np.linspace(t0, t1, n) / DT); f = g['hips'].apply([0, 0, 1.]); yaw = np.arctan2(f[:, 0].mean(), f[:, 2].mean()) if still else np.arctan2(f[0, 0], f[0, 2]); g = turn(g, -yaw); hip = Ro.from_euler('y', -yaw).apply(hip - hip[0] * [1, 0, 1]); flatfeet(hip, g); arms(g, arm)
    if still:
        level(g); at, o = fk(hip, g); mid = (at['footL'] + at['footR']) / 2; hip -= mid.mean(0) * [1, 0, 1] + [0, 0, -.045]; hip = ground(hip, g, False); hip[:, 1] = smooth(hip[:, 1], 6); m = int(blendloop * hz); w = np.linspace(0, 1, m); w = w * w * (3 - 2 * w); L = n - m
        # the last seconds fade into the first
        for i in range(m): hip[i] = hip[L + i] * (1 - w[i]) + hip[i] * w[i]
        for nme in NAMES: a = g[nme][L:L + m]; b = g[nme][:m]; g[nme] = Ro.concatenate([a * Ro.from_rotvec((a.inv() * b).as_rotvec() * w[:, None]), g[nme][m:L]])
        hip = hip[:L]; put(name, hip, g, 0, L / hz, loop=1); print(name, k, L / hz, 's')
    else:
        level({'head': g['head'], 'neck': g['neck']}); _, o = fk(hip, g); low = np.min([o[s][q][:, 1] for s in 'LR' for q in ('heel', 'ball')], 0); i0, i1 = int((take - t0) * hz), int((land - t0) * hz); y = low.copy(); y[i0:i1 + 1] = np.linspace(low[i0], low[i1], i1 - i0 + 1); hip[:, 1] -= y; print(name, k, 'air', i0, i1, 'of', n, 'rise %.2f' % (low[i0:i1] - y[i0:i1]).max(), 'forward %.2f' % (hip[-1, 2] - hip[0, 2])); 
        drop = np.interp(np.arange(n), [i0, i1], [0, 0]); air = np.zeros(n); air[i0:i1 + 1] = (low - y)[i0:i1 + 1]; hip[:, 1] -= air; zz = hip[:, 2].copy(); hip[:, 2] = 0; hip[:, 0] = 0; _, o = fk(hip, g); put(name, hip, g, 0, (n - 1) / hz, {s: [int(x) for x in np.minimum(o[s]['heel'][:, 1], o[s]['ball'][:, 1]) < .03] for s in 'LR'}, take=i0, land=i1)
if __name__ == '__main__':
    loop('slow', '016_16', arm=-4); loop('walk', '035_02', arm=-5); loop('brisk', '016_21'); loop('jog', '016_36', fly=True); loop('run', '035_22', fly=True)
    shot('idle', '082_08', 2.4, 8.4, still=True, blendloop=1.2, arm=2); shot('jump', '016_04', .7, 2.6, 1.29, 1.83); shot('leap', '016_10', 1.6, 3.4, 2.31, 2.82)
    json.dump(dict(bones=NAMES, hz=30, clips=clips), open(OUT, 'w'), separators=(',', ':')); print('size', os.path.getsize(OUT))

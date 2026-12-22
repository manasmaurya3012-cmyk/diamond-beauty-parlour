"""Shared helpers: MakeHuman CC0 pack reader, tiny GLB writer, Blender mesh glue."""
import gzip, json, struct, os
import numpy as np

SCRATCH = os.environ.get('SCRATCH', '/tmp/claude-0/s/123585003516/scratchpad')
MH = SCRATCH + '/npm/ara3d-data/package/assets/'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets') + '/'

def load_pack(path):
    b = gzip.decompress(open(path, 'rb').read())
    assert b[:4] == b'MHP1'
    n = struct.unpack_from('<I', b, 4)[0]
    h = json.loads(b[8:8 + n]); base = (8 + n + 3) & ~3
    ty = dict(Uint32Array='<u4', Uint16Array='<u2', Uint8Array='u1', Float32Array='<f4', Int16Array='<i2')
    return h['meta'], {a['name']: np.frombuffer(b, ty[a['type']], a['length'], base + a['offset']).copy() for a in h['arrays']}

COMP = {'f4': 5126, 'u4': 5125, 'u2': 5123, 'u1': 5121, 'i1': 5120, 'i2': 5122}
TYP = {1: 'SCALAR', 2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}

class GLB:
    """prims: dict of numpy attribute arrays (already in glTF Y-up space)."""
    def __init__(s): s.bin = bytearray(); s.acc = []; s.views = []; s.meshes = []; s.nodes = []; s.mats = []; s.skins = []; s.scene = []
    def add(s, a, target=34962, norm=False, mm=False):
        a = np.ascontiguousarray(a)
        while len(s.bin) % 4: s.bin.append(0)
        s.views.append(dict(buffer=0, byteOffset=len(s.bin), byteLength=a.nbytes, **({'target': target} if target else {})))
        s.bin += a.tobytes()
        d = dict(bufferView=len(s.views) - 1, componentType=COMP[a.dtype.str[1:]], count=len(a), type=TYP[a.shape[1] if a.ndim > 1 else 1])
        if a.ndim > 1 and a.shape[1] == 16: d['type'] = 'MAT4'
        if norm: d['normalized'] = True
        if mm: d['min'] = [float(x) for x in a.min(0)]; d['max'] = [float(x) for x in a.max(0)]
        s.acc.append(d); return len(s.acc) - 1
    def mat(s, name):
        for i, m in enumerate(s.mats):
            if m['name'] == name: return i
        s.mats.append(dict(name=name)); return len(s.mats) - 1
    def prim(s, name, pos, nor, idx, uv=None, uv1=None, color=None, joints=None, weights=None):
        at = dict(POSITION=s.add(pos.astype('f4'), mm=True), NORMAL=s.add(nor.astype('f4')))
        if uv is not None: at['TEXCOORD_0'] = s.add(uv.astype('f4'))
        if uv1 is not None: at['TEXCOORD_1'] = s.add(uv1.astype('f4'))
        if color is not None: at['COLOR_0'] = s.add((np.clip(color, 0, 1) * 255 + .5).astype('u1'), norm=True)
        if joints is not None:
            at['JOINTS_0'] = s.add(joints.astype('u1')); at['WEIGHTS_0'] = s.add(weights.astype('f4'))
        ix = idx.reshape(-1); ix = ix.astype('u2' if ix.max() < 65535 else 'u4')
        return dict(attributes=at, indices=s.add(ix, 34963), material=s.mat(name))
    def node(s, name, prims=None, parent=None, **kw):
        d = dict(name=name, **kw)
        if prims: s.meshes.append(dict(name=name, primitives=prims)); d['mesh'] = len(s.meshes) - 1
        s.nodes.append(d); i = len(s.nodes) - 1
        if parent is None: s.scene.append(i)
        else: s.nodes[parent].setdefault('children', []).append(i)
        return i
    def save(s, path):
        g = dict(asset=dict(version='2.0', generator='golden-hour-tools'), scene=0, scenes=[dict(nodes=s.scene)], nodes=s.nodes, meshes=s.meshes,
                 accessors=s.acc, bufferViews=s.views, materials=s.mats, buffers=[dict(byteLength=len(s.bin))])
        if s.skins: g['skins'] = s.skins
        j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); b = bytes(s.bin) + b'\0' * (-len(s.bin) % 4)
        with open(path, 'wb') as f:
            f.write(b'glTF' + struct.pack('<II', 2, 28 + len(j) + len(b)) + struct.pack('<I', len(j)) + b'JSON' + j + struct.pack('<I', len(b)) + b'BIN\0' + b)
        print('saved', path, os.path.getsize(path) // 1024, 'KB')

def zup2yup(p): return np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1)

def weld(cols):
    """cols: list of (n,k) per-corner arrays -> unique vertices + index."""
    key = np.concatenate([np.round(c, 5).reshape(len(c), -1) for c in cols], 1).astype('f4')
    v = np.ascontiguousarray(key).view(np.dtype((np.void, key.dtype.itemsize * key.shape[1]))).ravel()
    _, first, inv = np.unique(v, return_index=True, return_inverse=True)
    return [c[first] for c in cols], inv.astype('u4')

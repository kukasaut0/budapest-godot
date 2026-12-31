"""Free car models (glb) -> assets/budapest/cars.bin, read by vehicle_kit.gd. Only by hand, after a change:
venv/bin/python tools/budapest/carmodels.py ../budapest_source/models/cars
All CC BY 4.0, from the public dataset Objaverse (first published on Sketchfab); authors and links are taken from the files and written to assets/budapest/cars_credits.txt.
Every triangle gets a role (paint, glass, black plastic, lamp ...); interiors and whatever cannot be seen from outside are left out, the rest is thinned. Lengths: published ones."""
import ctypes, io, json, struct, sys
from multiprocessing import Pool
from pathlib import Path
import meshoptimizer as mo
import numpy as np
from PIL import Image
_f, _z, _u = ctypes.POINTER(ctypes.c_float), ctypes.c_size_t, ctypes.POINTER(ctypes.c_uint); _s = sys.modules['meshoptimizer.simplifier'].lib.meshopt_simplifyWithAttributes      # the package leaves these out
_s.argtypes = [_u, _u, _z, _f, _z, _z, _f, _z, _f, _z, ctypes.POINTER(ctypes.c_ubyte), _z, ctypes.c_float, ctypes.c_uint, _f]; _s.restype = _z
ROLES = dict(P=(1, 1, 1, 0, .28, .25, 0), G=(.018, .024, .028, 1, .05, 0, 0), K=(.013, .013, .014, 1, .55, 0, 0), C=(.42, .43, .44, 1, .16, .9, 0), R=(.34, .35, .36, 1, .35, .8, 0), W=(.016, .016, .018, 1, .85, 0, 0), F=(.20, .22, .24, 1, .05, 0, 1), B=(.30, .012, .010, 1, .12, 0, 2), O=(.42, .13, .01, 1, .12, 0, 0), N=(.60, .60, .58, 1, .5, 0, 0), D=(.44, .40, .33, 1, .4, 0, 0))
SHARE = dict(P=2700, G=420, K=1250, C=380, R=1150, W=560, F=220, B=160, O=40, N=8, D=120)      # most triangles of a role
# length; roles by material (X = left out; E = lamp: white in front, red behind; L.nn = glass, but lamp below that part of the height; T = by the picture's colour, T:r,g,b = that colour is the paint)
CARS = dict(
    passat=(4.70, 'chrome C trim K paint P material R plastic K lens X tyre W interior_metal X glass G rearlight B relfector_mirror F relfector_mirror_none X headlight F headlight_cover F rearlight_cover B sidemarker_front O mirror C sidemarker_rear X plate N'),
    clio=(3.77, 'mat19 X mat8 R material_0 P mat7 K mat0 L.62 mat21 K mat23 F mat29 X mat25 O mat5 B mat11 N mat13 X mat16 X'),
    bmw3=(4.52, 'velg R material_0 P text__0 X material.006 C material.001 W material.004 K glass G material.005 X material.008 X material.002 E material.009 X'),
    a4=(4.48, 'hull.001 T:.04,.08,.18 interior.001 X car_rim.001 R car_extra_parts.001 T glass.001 G wheel.001 W'),
    scenic=(4.26, 'color-beige-green P black-plastic K tires W glass G dark-glass G wheels R front-lights F back-lights B black-plastic2 X black-textured K sweethome3d_window_mir C plate N'),
    punto=(3.76, 'gt_body P gt_details K gt_rim R gt_tire W gt_black K hemi.001 E gt_windows G gt_license N gt_shadow X'),
    logan=(4.35, 'exterior T:0,.12,.38 interior X exterior_transparent L.65'),
    duster=(4.34, 'material T uv_int X uv_body T:.75,.38,.12 uv_glass_clear G taillight B headlight F uv_body_mir_cap C uv_glass_red B reverselight B foglight F'),
    trabant=(3.56, 'material C paint P material_3 W material_9 K roof D l_back B glass G plate N indicator O light F'),
    felicia=(3.88, 'material.001 W metal_blue P material.002 R plastic_black K metallic C black_void K glassmirror G back_lights B glass F material_0 X turn_lights O'),
    ducato=(5.41, 'black_plastic K metal R varnish P chrome C sits_leather X wheel_rubber W glass L.54 panel X metal_dark R brakelights_red B interior X brakes X front_lamps F blinker_lamps O back_blinkers O rearlights_white X mirror_left C mirror_right C'),
    sprinter=(5.91, '.021 R material P .002 K .024 R .026 R .016 K .018 K .031 X .023 W .022 W .010 K .005 F .025 R .032 X .027 X .030 X .004 F .020 W .006 F .012 G .028 X .007 O .014 B .013 K .009 X .001 K .029 X .033 X .015 X .019 C .003 K .011 B .008 N .017 X'),
    tucson=(4.48, 'black_plastic K varnish P chrome C sits_leather X metal R wheel_rubber W glass L.58 brakelights_red B metal_dark R interior X panel X rearlights_white X front_lamps F brakes X back_blinkers O mirror_left C mirror_right C blinker_lamps O'),
    micra=(3.75, 'material.001 P material.003 K material.004 F material.007 W material.009 R material.019 X material.002 G material.013 X material.016 W material.006 C material.008 K material.017 W material.011 F material.015 N material.014 X material.005 B'),
    vitara=(4.18, 'carwheel T carextirior T:auto carglass.001 L.60 carglass L.60 carinterior X'),
    milano=(3.76, 'body P ucb_bottom T gen4dr_interior X krmlgtbdy85_headlights E numberplates N rb3_stampedeuro_chrome T generic_badges X ucb_glass_clean G'),
    kiri86=(4.35, 'bodycolor P ucb_bottom T ucb_glass_clean G krmlgtbdy85_headlights E generic_badges X gen4dr_interior X rimstock_02_1 T numberplates_dif N material_26 X'),
    kiri10=(4.54, 'solar_body P solar_bottom T solar_headlights E 07_-_default K plastic K solar_glass L.58 solar_tier W solar_void X solar_glass_rim K'),
    i30=(4.25, 'black_1 W black1 X paint P wheel1 R headlight-reflect F black0 K foglamp-reflect F tyre_side W chrome C color_c01 K lamp-red B r-lamp-edge B black K tire_1 W rearlight-0-1 B rearlight-0-2 B r-lamp-body B window-1 G color_a08 C headlight-0-1 F headlight-0-2 F window-0-1 G window-0-2 G mirror C -edit N color_a07_1 P'),
    lorry=(5.90, 'body P void X bottom T 07_-_default K light E lights_glass E glass G plastic K metall C material R tire W'))
SKIP = ('interior', 'seat', 'engine', 'suspension', 'exhaust', 'steering', 'dashboard', 'doorcard', 'badge', 'street_', 'sweepers')


def mat(n):
    if 'matrix' in n: return np.array(n['matrix'], float).reshape(4, 4).T
    m = np.eye(4); s, t, q = n.get('scale'), n.get('translation'), n.get('rotation')
    if q: x, y, z, w = q; m[:3, :3] = [[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]
    if s: m[:3, :3] = m[:3, :3]*s
    if t: m[:3, 3] = t
    return m


def smooth(X, T):      # normals of a model that has none
    _, w = np.unique(np.round(X/np.ptp(X, axis=0).max()*2e4).astype(int), axis=0, return_inverse=True); w = w.ravel(); n = np.cross(X[T[:, 1]]-X[T[:, 0]], X[T[:, 2]]-X[T[:, 0]]); N = np.zeros((w.max()+1, 3))
    for k in range(3): np.add.at(N, w[T[:, k]], n)
    return N[w]


def parts(f):
    """[(name, material, points, normals, uv, triangles, base colour, picture)]"""
    b = f.read_bytes(); l = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+l]); B = b[28+l:]; out = []; pics = {}
    def arr(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}[a['componentType']]; n = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]; w = np.dtype(t).itemsize
        return np.ndarray((a['count'], n), t, B, v.get('byteOffset', 0)+a.get('byteOffset', 0), (v.get('byteStride', w*n), w)).copy()
    def pic(i):
        if i not in pics: v = j['bufferViews'][j['images'][j['textures'][i]['source']]['bufferView']]; o = v.get('byteOffset', 0); pics[i] = np.asarray(Image.open(io.BytesIO(B[o:o+v['byteLength']])).convert('RGBA').resize((256, 256), Image.BOX), float)/255
        return pics[i]
    def go(i, M):
        n = j['nodes'][i]; M = M@mat(n)
        if 'mesh' in n:
            for p in j['meshes'][n['mesh']]['primitives']:
                if p.get('mode', 4) != 4 or 'material' not in p: continue
                a = p['attributes']; m = j['materials'][p['material']]; q = m.get('pbrMetallicRoughness', {}); X = arr(a['POSITION'])@M[:3, :3].T+M[:3, 3]; T = (arr(p['indices']) if 'indices' in p else np.arange(len(X))).reshape(-1, 3).astype(int); N = arr(a['NORMAL'])@np.linalg.inv(M[:3, :3]) if 'NORMAL' in a else smooth(X, T); N = N/np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
                out.append((j['meshes'][n['mesh']]['name'].lower(), m.get('name', '-').lower(), X, N, arr(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else None, T, q.get('baseColorFactor', [1, 1, 1, 1]), pic(q['baseColorTexture']['index']) if 'baseColorTexture' in q else None))
        for c in n.get('children', []): go(c, M)
    for r in j['scenes'][j.get('scene', 0)]['nodes']: go(r, np.eye(4))
    return out


def roles(k, f):
    """points (metres, front towards +z, wheels on 0), triangles with a role letter each"""
    length, spec = CARS[k]; t = spec.split(); role = dict(zip(t[::2], t[1::2])); Q = [q for q in parts(f) if role.get(q[1], 'X') != 'X' and not (k in ('milano', 'kiri86', 'kiri10', 'lorry', 'trabant') and any(w in q[0] for w in SKIP))]; A = np.concatenate([q[2][np.unique(q[5])] for q in Q if role[q[1]][0] in 'PGT'])
    lo, hi = A.min(0), A.max(0); ax = 0 if hi[0]-lo[0] > hi[2]-lo[2] else 2; V, F, L, n = [], [], [], 0
    front = [q[2][q[5]].mean(1)[:, ax] for q in Q if role[q[1]] == 'F'] or [q[2][q[5]].mean(1)[:, ax] for q in Q if 'head' in q[0] or 'front' in q[0]]; x = (A[:, ax]-lo[ax])/(hi[ax]-lo[ax]); ends = [A[(x > c-.06) & (x < c+.06), 1].max() for c in (.12, .88)]
    sg = FRONT.get(k) or (1 if (np.concatenate(front).mean() > (lo[ax]+hi[ax])/2 if front else ends[1] < ends[0]) else -1)      # by the lamps, else the bonnet is the lower end
    R = np.array([[0, 0, -sg], [0, 1, 0], [sg, 0, 0]], float) if ax == 0 else np.diag([sg, 1., sg]); s = length/(hi[ax]-lo[ax]); mid = np.array([(lo[0]+hi[0])/2, 0, (lo[2]+hi[2])/2])
    for name, m, P, N, uv, T, base, pic in Q:
        v = (P-mid)*s@R.T; nr = N@R.T; T = T[np.linalg.norm(np.cross(v[T[:, 1]]-v[T[:, 0]], v[T[:, 2]]-v[T[:, 0]]), axis=1) > 1e-9]; c = np.cross(v[T[:, 1]]-v[T[:, 0]], v[T[:, 2]]-v[T[:, 0]]); T = np.where(((c*nr[T].mean(1)).sum(1) < 0)[:, None], T[:, ::-1], T); g = v[T].mean(1); r = role[m]
        h = (g[:, 1]-lo[1]*s)/((hi[1]-lo[1])*s); end = np.where(g[:, 2] > 0, 'F', 'B')
        if r == 'E': a = end
        elif r[0] == 'L': a = np.where((h < float(r[1:])) | (g[:, 2] < -length*.485), end, 'G')
        elif r[0] == 'T':
            i = np.clip((uv[T].mean(1) % 1*256).astype(int), 0, 255) if uv is not None and pic is not None else None; c = pic[i[:, 1], i[:, 0]][:, :3]*np.array(base[:3])**.45 if i is not None else np.tile(np.array(base[:3])**.45, (len(T), 1)); lum = c.mean(1); sat = np.ptp(c, axis=1); a = np.where(lum > (.16 if 'rim' in m or 'euro' in m else .42), 'C', 'K'); red = (c[:, 0] > .3) & (c[:, 1] < c[:, 0]*.45) & (c[:, 2] < c[:, 0]*.45)
            if ':' in r:
                ref = np.array([float(x) for x in r[2:].split(',')]) if 'auto' not in r else np.array([.6, .05, .05]); d = c/np.maximum(np.linalg.norm(c, axis=1), .02)[:, None]@(ref/np.linalg.norm(ref)); a = np.where((sat > .06) & (d > .94), 'P', a)
            if 'auto' not in r: a = np.where(red & (g[:, 2] < -length*.40), 'B', a)
        else: a = np.full(len(T), r)
        V.append(v); F.append(T+n); L.append(a); n += len(v)
    V, F, L = np.concatenate(V), np.concatenate(F), np.concatenate(L)
    if k == 'clio':      # its tyres have the paint of the body
        c = pieces(V, F); e = np.array([[np.ptp(V[F[c == i]].reshape(-1, 3), axis=0)[1:].max(), V[F[c == i]].reshape(-1, 3)[:, 1].max()] for i in range(c.max()+1)]); L[(L == 'P') & (e[c, 0] < .72) & (e[c, 1] < lo[1]*s+.75)] = 'W'
    w = V[F[L == 'W']].reshape(-1, 3); V = V-[0, w[:, 1].min() if len(w) else V[F].reshape(-1, 3)[:, 1].min(), 0]; return V, F, L


def mirror(V, F, L, side):      # a model that is damaged on one side: the other one twice
    o = (V[F].mean(1)[:, 0]*side > 0) & ((V[F][:, :, 0]*side).min(1) > -.12); F, L = F[o], L[o]; V = V.copy(); V[:, 0] = np.where(V[:, 0]*side < 0, 0, V[:, 0]); return np.concatenate([V, V*[-1, 1, 1]]), np.concatenate([F, F[:, ::-1]+len(V)]), np.concatenate([L, L])


def weld(V, F):
    q, i, w = np.unique(np.round(V*2e3).astype(int), axis=0, return_index=True, return_inverse=True); F = w.ravel()[F]; return V[i], F


def pieces(V, F):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    v, f = weld(V, F); n = len(v); e = np.concatenate([f[:, :2], f[:, 1:]]); return np.unique(connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)[1][f[:, 0]], return_inverse=True)[1]


def thin(V, F, L, most, far, opt=0):
    out = []
    for r in np.unique(L):
        v, f = weld(V, F[L == r]); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; u, i = np.unique(f, return_inverse=True); v, f = v[u], i.reshape(-1, 3); m = most(r, len(f))
        if len(f) > m:      # keeps surfaces closed; stops when the shape would move by more than `far` (share of the size)
            d = np.zeros(f.size, 'u4'); c = np.ascontiguousarray(v, 'f4'); k = mo.simplify(d, f.ravel().astype('u4'), c, target_index_count=int(m)*3, target_error=far, options=opt); f = d[:k].reshape(-1, 3).astype(int); u, i = np.unique(f, return_inverse=True); v, f = v[u], i.reshape(-1, 3)
        out.append((r, v, f))
    n = np.cumsum([0]+[len(v) for _, v, _ in out]); return np.concatenate([v for _, v, _ in out]), np.concatenate([f+n[i] for i, (_, _, f) in enumerate(out)]), np.concatenate([np.full(len(f), r) for r, _, f in out])


def seen(V, F, W=560):
    """triangles that can be seen from 26 places round the car, with their neighbours"""
    P = V[F]; mid = (V.min(0)+V.max(0))/2; e = np.linalg.norm(np.ptp(V, axis=0)); ok = np.zeros(len(F), bool)
    for az, el in [(a, 4) for a in range(0, 360, 36)]+[(a+18, 24) for a in range(0, 360, 36)]+[(a, 55) for a in range(0, 360, 72)]+[(0, 89)]:
        a, b = np.radians(az), np.radians(el); R = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])@np.array([[np.cos(a), 0, -np.sin(a)], [0, 1, 0], [np.sin(a), 0, np.cos(a)]]); q = (P-mid)@R.T/e*W+W/2; Z = np.full((W, W), -1e9); I = np.full((W, W), -1); lo = np.maximum(np.floor(q[..., :2].min(1)).astype(int), 0); hi = np.minimum(np.ceil(q[..., :2].max(1)).astype(int), W-1)
        for f in range(len(q)):
            (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = q[f]; d = (y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
            if abs(d) < 1e-9: continue
            gx = np.arange(lo[f, 0], hi[f, 0]+1); gy = np.arange(lo[f, 1], hi[f, 1]+1)[:, None]; u = ((y1-y2)*(gx-x2)+(x2-x1)*(gy-y2))/d; w = ((y2-y0)*(gx-x2)+(x0-x2)*(gy-y2))/d; z = u*z0+w*z1+(1-u-w)*z2; s = np.s_[lo[f, 1]:hi[f, 1]+1, lo[f, 0]:hi[f, 0]+1]; o = (u >= -.02) & (w >= -.02) & (u+w <= 1.02) & (z > Z[s]); Z[s][o] = z[o]; I[s][o] = f
        ok[np.unique(I[I >= 0])] = True
    v, f = weld(V, F); near = np.zeros(len(v), bool); near[f[ok]] = True; return ok | near[f].all(1)


def normals(V, F, cos=.80):
    """corner normals, sharp where faces meet at more than 37 degrees -> points, triangles"""
    n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); u = n/np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; at = [[] for _ in V]
    for i, f in enumerate(F):
        for c in f: at[c].append(i)
    N = np.zeros((len(F), 3, 3))
    for i, f in enumerate(F):
        for j, c in enumerate(f): a = np.array(at[c]); d = u[a]@u[i]; N[i, j] = n[a][d > cos].sum(0)
    return N/np.maximum(np.linalg.norm(N, axis=2), 1e-12)[..., None]


def pack(V, F, L):
    N = normals(V, F); q = np.round(np.column_stack([V[F].reshape(-1, 3)*5e3, N.reshape(-1, 3)*127, np.repeat([list(ROLES).index(r) for r in L], 3)])).astype(int); u, i = np.unique(q, axis=0, return_inverse=True); return u, i.ravel()


def convert(a):
    k, f = a; V, F, L = roles(k, f); n0 = len(F); V, F, L = thin(V, F, L, lambda r, n: max(n*min(1, 30000/n0), 60), .004)
    if k in GOOD: V, F, L = mirror(V, F, L, GOOD[k])
    o = seen(V, F); n1 = o.sum(); F, L = F[o], L[o]; A = thin(V, F, L, lambda r, n: SHARE[r], .02); A = tyres(*A) if k in ROUND else A; near = pack(*A); B = light(V, F, L); far = pack(*B); D = light(V, F, L, 190, .16, True); mid = pack(*D)
    x = json.loads(f.read_bytes()[20:20+struct.unpack('<I', f.read_bytes()[12:16])[0]])['asset'].get('extras', {}); e = np.ptp(A[0], axis=0)
    print(f"{k:9} {n0:7} -> seen {n1:6} -> {len(A[1]):5}, {len(B[1]):5} and {len(D[1]):4} triangles, {len(near[0]):5} and {len(far[0]):5} points, size {e.round(2).tolist()}", flush=True); return k, near, far, mid, x


def light(V, F, L, most=1250, err=.05, plain=False):
    """for further away: the body as one skin, so nothing gapes; colours from the nearest place of the full model; plain wheels"""
    from scipy.spatial import cKDTree
    g = V[F].mean(1); C = []; t = V[F[L == 'W']].reshape(-1, 3); t = t[np.abs(t[:, 0]) > .4]; wide = np.percentile(np.abs(V[F[np.isin(L, ['W', 'R', 'K', 'C']) & (g[:, 1] < .35)]].reshape(-1, 3)[:, 0]), 97)
    for sz in (-1, 1):      # the wheels: middle and radius
        if len(t): c = t[t[:, 2]*sz > 0]; z0, z1 = np.percentile(c[:, 2], [1, 99]); C.append(((z0+z1)/2, min((z1-z0)/2, np.percentile(c[:, 1], 99)/2+.02)))
        else: c = V[F].reshape(-1, 3); c = c[(c[:, 1] < .05) & (c[:, 2]*sz > 0) & (np.abs(c[:, 0]) > .4)]; C.append((np.median(c[:, 2]), .35 if np.ptp(V[F].reshape(-1, 3)[:, 1]) > 1.58 else .30))
    w = np.isin(L, ['W', 'R'])
    for z, r in C: w |= (L != 'P') & (np.hypot(g[:, 2]-z, g[:, 1]-r) < r*1.04)
    o = ~w & ~((g[:, 1] < .30) & (np.abs(g[:, 0]) < .55)); v, f = weld(V, F[o]); l = L[o]; k = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); f, l = f[k], l[k]; u, i = np.unique(f, return_inverse=True); v, f = v[u], i.reshape(-1, 3)
    G = np.array([[r == 'P', r == 'G', r in 'KN', r in 'FC', r in 'BO'] for r in l], float); at = np.zeros((len(v), 5)); n = np.zeros(len(v))
    for j in range(3): np.add.at(at, f[:, j], G); np.add.at(n, f[:, j], 1)
    at = np.ascontiguousarray(at/np.maximum(n, 1)[:, None], 'f4'); d = np.zeros(f.size, 'u4'); k = mo.simplify_with_attributes(d, f.ravel().astype('u4'), np.ascontiguousarray(v, 'f4'), at, np.full(5, .035, 'f4'), vertex_lock=np.zeros(len(v), 'u1'), target_index_count=most*3, target_error=err, options=0); h = d[:k].reshape(-1, 3).astype(int)
    q = np.array([[.6, .2, .2], [.2, .6, .2], [.2, .2, .6], [1/3, 1/3, 1/3], [.45, .45, .1], [.1, .45, .45], [.45, .1, .45]]); p = v[f]; m = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]); m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]; big = np.linalg.norm(p-p.mean(1)[:, None], axis=2).max(1); rep = np.where(big > .12, 1, 0); pts, lab, nm = [], [], []
    for a in q: pts.append((p*a[None, :, None]).sum(1)); lab.append(l); nm.append(m)
    for i in np.flatnonzero(rep):      # large faces: more places
        t = int(min(np.ceil(big[i]/.06), 24)); a, b = np.meshgrid(np.arange(t+1), np.arange(t+1)); c = a+b <= t; a, b = a[c]/t, b[c]/t; pts.append(p[i, 0]+a[:, None]*(p[i, 1]-p[i, 0])+b[:, None]*(p[i, 2]-p[i, 0])); lab.append(np.full(len(a), l[i])); nm.append(np.tile(m[i], (len(a), 1)))
    T = cKDTree(np.column_stack([np.concatenate(pts), np.concatenate(nm)*.10])); lab = np.concatenate(lab); x = v[h]; z = np.cross(x[:, 1]-x[:, 0], x[:, 2]-x[:, 0]); z /= np.maximum(np.linalg.norm(z, axis=1), 1e-9)[:, None]; vote = np.array([lab[T.query(np.column_stack([(x*a[None, :, None]).sum(1), z*.10]))[1]] for a in q]); out = np.array([max(set(c), key=list(c).count) for c in vote.T])
    Vo, Fo, Lo = [v], [h], [out]; n = len(v); a = np.arange(12)*np.pi/6
    for sx in (-1, 1):
        for z, r in C:
            y = r; xo = wide
            if plain:      # from 90 m on: two discs with eight corners
                q = np.arange(8)*np.pi/4; P = np.concatenate([np.column_stack([np.full(8, (xo+d)*sx), y+np.sin(q)*e, z+np.cos(q)*e]) for d, e in ((0, r), (.012, r*.62))]); tr = np.array([[o, o+j, o+j+1] for o in (0, 8) for j in range(1, 7)]); tr = tr[:, ::-1] if np.cross(P[tr[0, 1]]-P[tr[0, 0]], P[tr[0, 2]]-P[tr[0, 0]])[0]*sx < 0 else tr
                Vo.append(P); Fo.append(tr+n); Lo.append(np.array(['W']*6+['R']*6)); n += len(P); continue
            ring = lambda x, e: np.column_stack([np.full(12, x*sx), y+np.sin(a)*e, z+np.cos(a)*e]); P = np.concatenate([ring(xo-.20, r), ring(xo, r), ring(xo, r*.64), ring(xo+.004, r*.64), [[(xo+.004)*sx, y, z]]]); i = np.arange(12); k = (i+1) % 12
            tr = [np.column_stack([i, k, k+12]), np.column_stack([i, k+12, i+12]), np.column_stack([i+12, k+12, k+24]), np.column_stack([i+12, k+24, i+24]), np.column_stack([i+36, k+36, np.full(12, 48)])]; tr = np.concatenate(tr); X = P[tr]; nr = np.cross(X[:, 1]-X[:, 0], X[:, 2]-X[:, 0]); mid = np.array([(xo-.10)*sx, y, z]); bad = ((X.mean(1)-mid)*nr).sum(1) < 0; tr[bad] = tr[bad][:, ::-1]
            Vo.append(P); Fo.append(tr+n); Lo.append(np.array(['W']*48+['R']*12)); n += len(P)
    return np.concatenate(Vo), np.concatenate(Fo), np.concatenate(Lo)


GOOD = dict(clio=1)
ROUND = ('i30',)      # tyres that come out torn: plain ones in their place


def tyres(V, F, L, n=28):
    t = V[F[L == 'W']].reshape(-1, 3); o = L != 'W'; Vo, Fo, Lo = [V], [F[o]], [L[o]]; k = len(V); a = np.arange(n)*2*np.pi/n
    for sx in (-1, 1):
        for sz in (-1, 1):
            c = t[(t[:, 0]*sx > .4) & (t[:, 2]*sz > 0)]; z0, z1 = np.percentile(c[:, 2], [.5, 99.5]); r = (z1-z0)/2; y, z = r, (z0+z1)/2; x1, x0 = np.percentile(np.abs(c[:, 0]), [99, 1]); d = L == 'R'; q = V[F[d]].reshape(-1, 3); q = q[(q[:, 0]*sx > 0) & (q[:, 2]*sz > 0)]; ri = min(np.percentile(np.hypot(q[:, 1]-y, q[:, 2]-z), 97), r*.80)
            P = np.concatenate([np.column_stack([np.full(n, x*sx), y+np.sin(a)*e, z+np.cos(a)*e]) for x, e in ((x0, ri), (x0, r*.96), (x0+.02, r), (x1-.02, r), (x1, r*.95), (x1-.004, ri), (x1-.05, ri*.97))]); i = np.arange(n); j = (i+1) % n
            for m in range(6): Fo.append(np.concatenate([np.column_stack([i, j, j+n]), np.column_stack([i, j+n, i+n])])+k+m*n if sx < 0 else np.concatenate([np.column_stack([j, i, j+n]), np.column_stack([j+n, i, i+n])])+k+m*n); Lo.append(np.full(2*n, 'W'))
            Vo.append(P); k += len(P)
    return np.concatenate(Vo), np.concatenate(Fo), np.concatenate(Lo)
FRONT = {}
if __name__ == '__main__':
    src = Path(sys.argv[1]); to = Path(__file__).resolve().parents[2]/'assets'/'budapest'; K = [k for k in CARS if len(sys.argv) < 3 or k in sys.argv[2:]]
    with Pool(5) as p: out = p.map(convert, [(k, src/f'{k}.glb') for k in sorted(K, key=lambda k: -(src/f'{k}.glb').stat().st_size)], chunksize=1)
    blob = b''; head = {}; cred = []
    for k, near, far, mid, x in sorted(out, key=lambda o: o[0]):
      for n, (u, i) in (('c_'+k, near), ('c_'+k+'_lo', far), ('c_'+k+'_mid', mid)):
        v = np.zeros(len(u), [('p', '<i2', 3), ('n', 'i1', 3), ('r', 'u1')]); v['p'] = u[:, :3]; v['n'] = u[:, 3:6]; v['r'] = u[:, 6]; head[n] = [len(blob), len(u), len(blob)+v.nbytes, len(i)]; blob += v.tobytes()+i.astype('<u2').tobytes()+b'\0'*(len(i) % 2*2)
      cred.append(f"{x.get('title')} | {x.get('author')} | {x.get('license')} | {x.get('source')}")
    h = json.dumps(dict(roles=list(ROLES.values()), cars=head)).encode()
    if len(K) == len(CARS): (to/'cars.bin').write_bytes(struct.pack('<I', len(h))+h+blob); (to/'cars_credits.txt').write_text('Car models, changed: interiors left out, thinned, own colours\n'+'\n'.join(cred)+'\n'); print(round((to/'cars.bin').stat().st_size/1e6, 2), 'MB')

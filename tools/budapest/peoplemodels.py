"""People -> assets/budapest/people.bin, read by vehicle_kit.gd. Only by hand, after a change:
venv/bin/python tools/budapest/peoplemodels.py ../budapest_source/models/people [picture.png]
Bodies, clothes, shoes, hair and skins: MakeHuman, all released into the public domain (CC0). base/ holds base.obj, the shape targets and the bone weights from its repository, dl/ the pack "MakeHuman system assets".
Each person is put together from these parts, the arms are lowered, colours of the pictures go to the corners, and each corner gets its share in the leg, shin, arm and forearm: the shader makes them walk."""
import ctypes, json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from carmodels import _s, _f, _u, normals
# sex, age, share of the heavy (+) or thin (-) body, tall (+) or short (-), height in metres, clothes, shoes, hair, skin, hat
WHO = dict(
    jacket=('male', 'young', 0, .1, 1.80, 'male_casualsuit05', 'shoes01', 'short02', 'young_lightskinned_male', 0), jumper=('male', 'young', -.35, .2, 1.83, 'male_casualsuit02', 'shoes05', 'short04', 'young_lightskinned_male', 0),
    suit=('male', 'young', .2, 0, 1.78, 'male_elegantsuit01', 'shoes04', 'short01', 'middleage_lightskinned_male', 0), shirt=('male', 'old', .75, -.1, 1.73, 'male_casualsuit03', 'shoes02', 'short04', 'old_lightskinned_male', 0),
    tee=('male', 'young', .1, 0, 1.76, 'male_casualsuit06', 'shoes06', 'short03', 'young_lightskinned_male', 0), hat=('male', 'old', .3, -.2, 1.70, 'male_casualsuit05', 'shoes03', 'short02', 'old_lightskinned_male', 1),
    girl=('female', 'young', 0, 0, 1.68, 'female_casualsuit01', 'shoes05', 'ponytail01', 'young_lightskinned_female', 0), skirt=('female', 'young', 0, 0, 1.66, 'female_elegantsuit01', 'shoes04', 'bob02', 'young_lightskinned_female', 0),
    parka=('female', 'young', -.2, 0, 1.70, 'male_casualsuit05', 'shoes03', 'long01', 'young_lightskinned_female', 0), pullover=('female', 'young', .55, -.1, 1.64, 'male_casualsuit02', 'shoes06', 'short03', 'middleage_lightskinned_female', 0),
    lady=('female', 'old', .5, -.2, 1.60, 'female_elegantsuit01', 'shoes03', 'bob02', 'old_lightskinned_female', 0), stroll=('female', 'old', .3, -.2, 1.61, 'male_casualsuit01', 'shoes01', 'short03', 'old_lightskinned_female', 0),
    boy=('male', 'child', 0, 0, 1.36, 'male_casualsuit04', 'shoes06', 'short02', 'young_lightskinned_male', 0), pupil=('female', 'child', 0, 0, 1.33, 'male_casualsuit02', 'shoes05', 'ponytail01', 'young_lightskinned_female', 0))
STRIPED = {'male_casualsuit03', 'female_elegantsuit01'}; OWN = {'male_elegantsuit01'}      # both halves in the colour of the trousers
BAGS = dict(jacket=(.035, .037, .042), tee=(.05, .09, .17), girl=(.30, .05, .045), jumper=(.07, .11, .06), boy=(.04, .16, .33), pupil=(.42, .12, .25))      # who carries a backpack, and its colour
SKIN, HAIR = 10, 11; lin = lambda a: np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)
NEAR, LIGHT = dict(body2=0, body=4200, eye=60, brow=120, cloth=3600, shoe=500, hair=1300, hat=300, bag=2000), dict(body=0, body2=140, eye=0, brow=0, cloth=190, shoe=40, hair=90, hat=24, bag=40)


class Obj:
    def __init__(s, f):
        V, T, F, G = [], [], {}, None; g = ''
        for l in open(f):
            p = l.split()
            if not p: continue
            if p[0] == 'v': V.append([float(x) for x in p[1:4]])
            elif p[0] == 'vt': T.append([float(x) for x in p[1:3]])
            elif p[0] == 'g': g = p[1]
            elif p[0] == 'f':
                q = [[int(x) if x else 0 for x in (e.split('/')+['0', '0'])[:2]] for e in p[1:]]
                for i in range(1, len(q)-1): F.setdefault(g, []).append((q[0], q[i], q[i+1]))
        s.v = np.array(V); s.t = np.array(T if T else [[0, 0]]); s.f = {k: np.array(v)-1 for k, v in F.items()}; s.all = np.concatenate(list(s.f.values()))
def target(f, n):
    d = np.zeros((n, 3))
    for l in open(f):
        p = l.split()
        if len(p) == 4 and p[0].isdigit(): d[int(p[0])] = [float(x) for x in p[1:]]
    return d


class Fit:      # clothes hang on three corners of the body each
    def __init__(s, f):
        s.i, s.w, s.d, s.gone, s.sc = [], [], [], set(), {}; mode = ''
        for l in open(f, errors='replace'):
            p = l.split()
            if not p or p[0].startswith('#'): continue
            if p[0] in ('x_scale', 'y_scale', 'z_scale'): s.sc['xyz'.index(p[0][0])] = (int(p[1]), int(p[2]), float(p[3]))
            elif p[0] == 'verts': mode = 'v'
            elif p[0] == 'delete_verts': mode = 'd'
            elif not p[0].isdigit(): continue      # other keywords, in any order
            elif mode == 'v':
                if len(p) == 1: s.i.append([int(p[0])]*3); s.w.append([1, 0, 0]); s.d.append([0, 0, 0])
                else: s.i.append([int(x) for x in p[:3]]); s.w.append([float(x) for x in p[3:6]]); s.d.append([float(x) for x in p[6:9]] if len(p) > 8 else [0, 0, 0])
            elif mode == 'd':
                k = 0
                while k < len(p):
                    if k+2 < len(p) and p[k+1] == '-': s.gone.update(range(int(p[k]), int(p[k+2])+1)); k += 3
                    else: s.gone.add(int(p[k])); k += 1
        s.i, s.w, s.d = np.array(s.i), np.array(s.w), np.array(s.d)
    def place(s, v): k = np.array([abs(v[s.sc[a][0], a]-v[s.sc[a][1], a])/s.sc[a][2] if a in s.sc else 1. for a in range(3)]); return (v[s.i]*s.w[..., None]).sum(1)+s.d*k
    def share(s, w): return (w[s.i]*s.w[..., None]).sum(1)


def colours(o, png, size=256):
    """colour of each corner out of the picture (blurred, so that stripes do not turn into spots), and how solid it is there"""
    im = np.asarray(Image.open(png).convert('RGBA').resize((size, size), Image.BOX), float)/255; F = o.all.reshape(-1, 2); uv = o.t[F[:, 1]] % 1; x = np.clip((uv[:, 0]*size).astype(int), 0, size-1); y = np.clip(((1-uv[:, 1])*size).astype(int), 0, size-1); c = im[y, x]
    out = np.zeros((len(o.v), 4)); n = np.zeros(len(o.v)); np.add.at(out, F[:, 0], c); np.add.at(n, F[:, 0], 1); out /= np.maximum(n, 1)[:, None]; return np.column_stack([lin(out[:, :3]), out[:, 3]])
def used(V, F, *A): u, i = np.unique(F, return_inverse=True); return [V[u], i.reshape(-1, 3), *[a[u] for a in A]]
def thin(V, F, C, W, most, power=.35):
    """fewer triangles; edges of colour count as edges of the shape"""
    if len(F) <= most: return used(V, F, C, W)
    V, F, C, W = used(V, F, C, W); d = np.zeros(F.size, 'u4'); v = np.ascontiguousarray(V, 'f4'); a = np.ascontiguousarray(np.sqrt(np.clip(C[:, :3], 0, 1)), 'f4'); w = np.full(3, power, 'f4'); f = np.ascontiguousarray(F.ravel(), 'u4'); err = ctypes.c_float(0)
    k = _s(d.ctypes.data_as(_u), f.ctypes.data_as(_u), len(f), v.ctypes.data_as(_f), len(v), 12, a.ctypes.data_as(_f), 12, w.ctypes.data_as(_f), 3, None, int(most)*3, 1., 0, ctypes.byref(err)); return used(V, d[:k].reshape(-1, 3).astype(int), C, W)


class Maker:
    def __init__(s, R):
        s.R = R; s.b = Obj(R/'base/base.obj'); n = len(s.b.v); W = json.load(open(R/'base/default_weights.mhw'))['weights']; K = json.load(open(R/'base/default.mhskel')); s.joint = {k: K['joints'][K['bones'][b][e]] for k, b, e in (('hip', 'upperleg01.L', 'head'), ('knee', 'lowerleg01.L', 'head'), ('ankle', 'foot.L', 'head'), ('shoulder', 'upperarm01.L', 'head'), ('elbow', 'lowerarm01.L', 'head'), ('wrist', 'wrist.L', 'head'))}
        s.w = np.zeros((n, 5)); tot = np.zeros(n)      # leg, shin and foot, arm, forearm and hand, half of the shoulder
        for k, l in W.items():
            if not l: continue
            a = np.array(l); i = a[:, 0].astype(int); np.add.at(tot, i, a[:, 1])
            for c, names in enumerate((('upperleg',), ('lowerleg', 'foot', 'toe'), ('upperarm',), ('lowerarm', 'wrist', 'metacarpal', 'finger'), ('shoulder01',))):
                if k.startswith(names): np.add.at(s.w[:, c], i, a[:, 1])
        s.w /= np.maximum(tot, 1e-6)[:, None]; s.t = {}; s.hand = np.zeros(n)
        for k, l in W.items():
            if l and k.startswith(('metacarpal', 'finger')): a = np.array(l); np.add.at(s.hand, a[:, 0].astype(int), a[:, 1])
        s.hand = np.clip(s.hand/np.maximum(tot, 1e-6), 0, 1)
    def tg(s, n):
        if n not in s.t: s.t[n] = target(s.R/f'base/{n}.target', len(s.b.v))
        return s.t[n]
    def file(s, k, n, end): return next((s.R/f'dl/{k}/{n}').glob(end))
    def make(s, sex, age, heavy, tall, size, cloth, shoe, hair, skin, hat):
        b = s.b; u = f'universal-{sex}-{age}-averagemuscle-'; v = b.v+s.tg(f'caucasian-{sex}-{age}')+s.tg(u+'averageweight')
        if heavy and age != 'child': v = v+abs(heavy)*s.tg(u+('maxweight' if heavy > 0 else 'minweight'))
        if tall: v = v+abs(tall)*s.tg(f'height/{sex}-{age}-averagemuscle-averageweight-{"max" if tall > 0 else "min"}height'.split('/')[1])
        J = {k: v[i].mean(0) for k, i in s.joint.items()}; P = []; gone = set(); brim = 1e9; w = s.w.copy(); w[b.v[:, 1] > 5.6, :2] = 0
        for kind, n in (('cloth', cloth), ('shoe', shoe), ('hat', 'fedora01' if hat else None), ('hair', hair)):
            if not n: continue
            d = 'hair' if kind == 'hair' else 'clothes'; o = Obj(s.file(d, n, '*.obj')); f = Fit(s.file(d, n, '*.mhclo')); gone |= f.gone; c = colours(o, s.file(d, n, '*diffuse*.png'), 32 if n in STRIPED else 256); F = o.all[:, :, 0]; x = f.place(v); W = f.share(w)
            if kind == 'hair': F = F[c[F, 3].mean(1) > .45]; W[:] = 0; F = F[x[F, 1].mean(1) < brim]
            if kind == 'shoe' and 'female_elegant' not in cloth: F = F[x[F, 1].min(1) < x[np.unique(F), 1].min()+.95]      # no socks under trousers
            if kind == 'hat': W[:] = 0; brim = np.quantile(x[np.unique(F), 1], .2)
            role = np.zeros((len(x), 2)); role[:, 0] = 1.
            if kind == 'cloth':
                g = connected_components(coo_matrix((np.ones(len(F)*2), (F[:, :2].ravel(), F[:, 1:].ravel())), (len(x), len(x))), directed=False)[1]; hip = J['hip'][1]
                area = np.bincount(g[F[:, 0]], minlength=g.max()+1)
                for q in range(g.max()+1):
                    m = g == q; y = x[m, 1]
                    if area[q] < 90: continue      # buttons, belts, ties keep their colour
                    top = y.max() > hip+2.2; role[m, 0] = .25 if cloth in OWN or not top else np.where(y < hip+.9, .25, 0.) if y.min() < hip-3 else 0.; l = c[m, :3]@[.3, .59, .11]; c[m, :3] = np.clip(np.sqrt(l/np.median(l))*.5, .12, 1)[:, None]
            if kind == 'hair': role[:, 1] = HAIR; l = c[:, :3]@[.3, .59, .11]; c[:, :3] = np.clip(l/np.median(l[np.unique(F)])*.5, .15, 1)[:, None]
            P.append((kind, x, F, np.column_stack([c[:, :3], role]), W[:, :5]))
        if s.bag: P += backpack(np.concatenate([x[np.unique(F)] for k, x, F, _, _ in P if k == 'cloth']), J, s.bag)
        c = colours(b, s.file('skins', f'{ {"young": "young", "middleage": "middleage", "old": "old"}[skin.split("_")[0]] }_{"caucasian" if "light" in skin else "african"}_{sex}', '*diffuse.png'), 1024); F = b.f['body'][:, :, 0]; hid = np.zeros(len(v), bool); hid[[i for i in gone if i < len(v)]] = True; hid &= v[:, 1] < J['shoulder'][1]; F = F[~hid[F].all(1)]
        nb = np.zeros_like(v); fn = np.cross(v[b.f['body'][:, 1, 0]]-v[b.f['body'][:, 0, 0]], v[b.f['body'][:, 2, 0]]-v[b.f['body'][:, 0, 0]]); [np.add.at(nb, b.f['body'][:, j, 0], fn) for j in range(3)]; nb /= np.maximum(np.linalg.norm(nb, axis=1), 1e-9)[:, None]
        cv = np.concatenate([x[np.unique(f)] for k, x, f, _, _ in P if k in ('cloth', 'shoe')]); dist, near = cKDTree(cv).query(v, k=6); out = ((cv[near]-v[:, None])*nb[:, None]).sum(-1); cover = (dist[:, 0] < .55) & ((out > -.03).sum(1) >= 5); full = cover & (v[:, 1] < J['shoulder'][1]-.6)
        cover &= v[:, 1] < J['shoulder'][1]-.15
        for ring in range(3): bare = np.zeros(len(v), bool); g = b.f['body'][:, :, 0]; bare[g[~cover[g].all(1)]] = True; cover &= ~bare      # a strip under the hems stays
        F = F[~cover[F].all(1)]; hv = [x[np.unique(f)] for k, x, f, _, _ in P if k == 'hair' and len(f)]; role = np.full(len(v), float(SKIN)); scalp = (cKDTree(np.concatenate(hv)).query(v)[0] < .16) & (v[:, 1] > J['shoulder'][1]+1.) & ((v-v[np.unique(b.f['helper-l-eye'][:, :, 0])].mean(0))[:, 2] < -.25) if hv else np.zeros(len(v), bool); c[scalp, :3] = .42; role[scalp] = HAIR
        P.append(('body', v, F, np.column_stack([c[:, :3], np.ones(len(v)), role]), w)); P.append(('body2', v, F[~full[F].any(1)], P[-1][3], w))
        o = Obj(s.file('eyebrows', 'eyebrow001', '*.obj')); x = Fit(s.file('eyebrows', 'eyebrow001', '*.mhclo')).place(v); F = o.all[:, :, 0]; x = x+[0, 0, .015]
        P.append(('brow', x, F, np.column_stack([np.full((len(x), 3), .4), np.ones(len(x)), np.full(len(x), float(HAIR))]), np.zeros((len(x), 5))))
        for side in (-1, 1):      # the spread fingers are drawn together: a hand at rest
            m = (s.hand > .02) & (np.sign(v[:, 0]) == side); wrist = J['wrist']*[side*np.sign(J['wrist'][0]), 1, 1]; axis = v[m].mean(0)-wrist; axis /= np.linalg.norm(axis); d = v[m]-wrist; along = d@axis; off = d-along[:, None]*axis
            k = s.hand[m]*np.clip(along/along.max()*1.6, 0, 1); v[m] = wrist+along[:, None]*axis+off*(1-.42*k)[:, None]
        for e in ('helper-l-eye', 'helper-r-eye'):      # the ball of the eye: white, a dark ring, the pupil
            F = b.f[e][:, :, 0]; i = np.unique(F); m = v[i].mean(0); q = (v-m)/np.linalg.norm(v[i]-m, axis=1).mean(); r = np.hypot(q[:, 0], q[:, 1]); c = np.where((q[:, 2] > 0)[:, None] & (r < .62)[:, None], [.045, .035, .03], [.62, .60, .57]); P.append(('eye', v, F, np.column_stack([c, np.ones(len(v)), np.zeros(len(v))]), w*0))
        # lower the arms: each corner turns by its share in the arm
        sh, wr = J['shoulder'], J['wrist']; now = np.arctan2(wr[0]-sh[0], sh[1]-wr[1]); turn = now-np.radians(9 if heavy < .4 else 13); Q = []
        hp, an = J['hip'], J['ankle']; close = np.arctan2(an[0]-hp[0]*.72, hp[1]-an[1])
        def rot(x, m, a): d = x[:, :2]-m; c, s_ = np.cos(a), np.sin(a); y = x.copy(); y[:, 0] = m[:, 0]+c*d[:, 0]-s_*d[:, 1]; y[:, 1] = m[:, 1]+s_*d[:, 0]+c*d[:, 1]; return y
        def lower(x, W):
            k = np.clip(W[:, 2]+W[:, 3]+.45*W[:, 4], 0, 1); a = -turn*k*np.sign(x[:, 0]); m = np.column_stack([np.sign(x[:, 0])*sh[0], np.full(len(x), sh[1])]); y = rot(x, m, a); a = -close*np.clip(W[:, 0]+W[:, 1], 0, 1)*np.sign(x[:, 0])*np.clip(np.abs(x[:, 0])/.4, 0, 1); return rot(y, np.column_stack([np.sign(x[:, 0])*hp[0], np.full(len(x), hp[1])]), a)
        J2 = {k: lower(p[None], np.array([[float(k in ('knee', 'ankle')), 0, float(k in ('elbow', 'wrist')), 0, 0]]))[0] for k, p in J.items()}; low = min(x[np.unique(F), 1].min() for k, x, F, _, _ in P if k == 'shoe'); high = v[np.unique(b.f['body'][:, :, 0]), 1].max(); z = J['hip'][2]; sc = size/(high-low)
        for kind, x, F, C, W in P: x = (lower(x, W)-[0, low, z])*sc; W = np.column_stack([W[:, 0]+W[:, 1], W[:, 1], W[:, 2]+W[:, 3], W[:, 3]]); W[:, :2] *= np.clip(np.abs(x[:, 0])/.05, 0, 1)[:, None]**.5; Q.append((kind, x, F, C, np.clip(W, 0, 1)))
        return Q, {k: [round(float(e), 4) for e in (p-[0, low, z])*sc] for k, p in J2.items()}


def backpack(cv, J, colour):
    """a soft box on the back and two straps over the shoulders, laid on the clothes `cv` (decimetres, front towards +z)"""
    hip, sh = J['hip'][1], J['shoulder'][1]; half = abs(J['shoulder'][0]); k = (sh-hip)/5.; mid = hip+.62*(sh-hip)
    def skin(x, y, side): m = (np.abs(cv[:, 0]-x) < .45*k) & (np.abs(cv[:, 1]-y) < .45*k); return (cv[m, 2].max() if side > 0 else cv[m, 2].min()) if m.any() else J['shoulder'][2]
    size = np.array([1.3*k, 1.75*k, .68*k]); back = min(skin(x, y, -1) for x in (-.8*k, 0, .8*k) for y in (mid-1.1*k, mid, mid+1.1*k)); centre = np.array([0, mid, back-size[2]*.72])
    V, F = [], []; nu, nv = 24, 14; e = lambda a, p: np.sign(a)*np.abs(a)**p
    for j in range(nv+1):
        t = -np.pi/2+np.pi*j/nv
        for i in range(nu): u = 2*np.pi*i/nu; V.append(centre+size*[e(np.cos(t), .45)*e(np.cos(u), .45), e(np.sin(t), .55), e(np.cos(t), .45)*e(np.sin(u), .45)])
    for j in range(nv):
        for i in range(nu): a, c = j*nu+i, j*nu+(i+1) % nu; F += [(a, a+nu, c), (c, a+nu, c+nu)]
    shade = [1.]*len(V); n0 = len(V); pocket = centre+[0, -.42*size[1], -size[2]*.9]
    for j in range(nv+1):
        t = -np.pi/2+np.pi*j/nv
        for i in range(nu): u = 2*np.pi*i/nu; V.append(pocket+size*[.72, .46, .42]*np.array([e(np.cos(t), .4)*e(np.cos(u), .4), e(np.sin(t), .4), e(np.cos(t), .4)*e(np.sin(u), .4)])); shade.append(.72)
    F += [(a+n0, b+n0, c+n0) for a, b, c in F]
    for sx in (-1, 1):
        x = sx*half*.52; top = cv[(np.abs(cv[:, 0]-x) < .3*k) & (cv[:, 1] < sh+1.5*k), 1].max()
        path = [(x, mid+1.4*k, centre[2]+size[2]*.4)]+[(x, y, skin(x, y, -1)-.09) for y in (top-.9*k, top-.3*k)]+[(x, top+.09, (skin(x, top-.2*k, -1)+skin(x, top-.2*k, 1))/2)]+[(x*(1+.12*n/4), y, skin(x, y, 1)+.11) for n, y in enumerate(np.linspace(top-.35*k, mid-1.1*k, 5))]+[(x*1.35, mid-1.7*k, J['shoulder'][2]), (x*.8, mid-1.45*k, centre[2]+size[2]*.3)]
        n0 = len(V)
        for q in path: V += [np.array(q)+[-.2*k, 0, 0], np.array(q)+[.2*k, 0, 0]]; shade += [.55, .55]
        for i in range(len(path)-1): a = n0+2*i; F += [(a, a+1, a+2), (a+1, a+3, a+2)] if sx else []
        n1 = len(V); V += [v.copy() for v in V[n0:n1]]; shade += shade[n0:n1]      # the other side of the ribbon, on corners of its own
        for i in range(len(path)-1): a = n1+2*i; F += [(a, a+2, a+1), (a+1, a+2, a+3)]
    V = np.array(V); C = np.column_stack([np.array(colour)*np.array(shade)[:, None], np.ones(len(V)), np.zeros(len(V))])
    return [('bag', V, np.array(F), C, np.zeros((len(V), 5)))]


def level(Q, most):
    V, F, C, W, n = [], [], [], [], 0
    for kind, x, f, c, w in Q:
        m = most[kind]
        if not m: continue
        if most is LIGHT and kind == 'body2': c = c.copy(); k = c[:, 4] == SKIN; c[k, :3] = np.median(c[np.unique(f)][c[np.unique(f), 4] == SKIN][:, :3], 0)
        x, f, c, w = thin(x, f, c, w, m, 0.9 if kind == 'body' else .25); V.append(x); F.append(f+n); C.append(c); W.append(w); n += len(x)
    return [np.concatenate(a) for a in (V, F, C, W)]
def pack(V, F, C, W):
    N = normals(V, F, .35).reshape(-1, 3); i = F.ravel(); q = np.round(np.column_stack([V[i]*1e4, N*127, np.clip(C[i, :3], 0, 1)**.5*255, C[i, 3]*255, C[i, 4], W[i]*255])).astype(int); u, k = np.unique(q, axis=0, return_inverse=True); k = k.ravel(); assert len(u) < 65536
    return u, k, u[:, :3].astype('<i2').tobytes()+u[:, 3:6].astype('i1').tobytes()+u[:, 6:].astype('u1').tobytes()+k.astype('<u2').tobytes()


def picture(M, file, H=620):
    """all people side by side, from the front and from behind, to have a look"""
    PAINT, TROUSERS, w = np.array([.16, .20, .30]), np.array([.05, .06, .09]), 250; im = np.zeros((H*2, w*len(M), 3))+.62; sun = np.array([.4, .6, .7])/np.linalg.norm([.4, .6, .7])
    for col, (name, (V, F, C, W)) in enumerate(M.items()):
        N = normals(V, F, .35)
        for row, s in enumerate((1, -1)):
            P = V[F]*[s, 1, s]; n = N*[s, 1, s]; q = np.stack([P[..., 0]*H/1.98+w/2, H-12-P[..., 1]*H/1.98, P[..., 2]], -1); Z = np.full((H, w), -9.); I = im[row*H:(row+1)*H, col*w:(col+1)*w]
            base = C[F]; c = np.where(base[..., 3:4] < .1, base[..., :3]*2*PAINT, np.where(base[..., 3:4] < .5, base[..., :3]*2*TROUSERS, np.where(base[..., 4:5] == HAIR, base[..., :3]*2*[.09, .05, .025], base[..., :3]))); c = c*(.45+.75*np.clip(n@sun, 0, 1)+.12*n[..., 1])[..., None]
            for t in range(len(F)):
                (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = q[t]; d = (y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
                if abs(d) < 1e-6: continue
                a, b = int(max(min(x0, x1, x2), 0)), int(min(max(x0, x1, x2)+1, w-1)); e, g = int(max(min(y0, y1, y2), 0)), int(min(max(y0, y1, y2)+1, H-1))
                if b < a or g < e: continue
                gx = np.arange(a, b+1); gy = np.arange(e, g+1)[:, None]; u = ((y1-y2)*(gx-x2)+(x2-x1)*(gy-y2))/d; k = ((y2-y0)*(gx-x2)+(x0-x2)*(gy-y2))/d; r = 1-u-k; z = u*z0+k*z1+r*z2; S = np.s_[e:g+1, a:b+1]; o = (u >= -.01) & (k >= -.01) & (r >= -.01) & (z > Z[S]); Z[S][o] = z[o]; I[S][o] = (u[..., None]*c[t, 0]+k[..., None]*c[t, 1]+r[..., None]*c[t, 2])[o]
    Image.fromarray((np.clip(im, 0, 1)**(1/2.2)*255).astype('u1')).save(file)


if __name__ == '__main__':
    R = Path(sys.argv[1]); K = Maker(R); book, body, M = {}, b'', {}
    for k, a in WHO.items():
        K.bag = BAGS.get(k); Q, J = K.make(*a); e = dict(joints=J, height=a[4], sex=a[0], age=a[1], lod=[])
        for m in (NEAR, LIGHT): L = level(Q, m); u, i, b = pack(*L); e['lod'].append([len(body), len(u), len(i)]); body += b+b'\0'*(-len(b) % 4); M.setdefault(m is NEAR, {})[k] = L
        book[k] = e; print(k, [x[2]//3 for x in e['lod']], J['hip'][1], J['knee'][1], J['shoulder'][1])
    h = json.dumps(book).encode(); h += b' '*(-len(h) % 4); out = Path(__file__).resolve().parents[2]/'assets/budapest/people.bin'; out.write_bytes(struct.pack('<I', len(h))+h+body); print(out.stat().st_size//1024, 'KB')
    if len(sys.argv) > 2: picture(M[True], sys.argv[2]); picture(M[False], sys.argv[2].replace('.png', '_light.png'))

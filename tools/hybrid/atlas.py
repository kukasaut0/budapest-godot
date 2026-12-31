"""Solves where each photograph of a sight was taken from and packs the photographs into one atlas.
tools/hybrid/<sight>.json -> data/skins/<sight>.png, .atlas.json, _sky.png. Photographs: ../budapest_source/photos/<sight>/. See README.md."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; SKINS = ROOT/'data/skins'


def config(sight): return json.loads((HERE/f'{sight}.json').read_text())
def photos(sight): return ROOT.parent/'budapest_source/photos'/sight


class Frame:
    """a sight's own axes in its model's coordinates: s along the front, e out of it, h up (the model's y)"""
    def __init__(self, q):
        self.o = np.array(q['origin'], float); self.along = np.array(q['along'], float); self.east = np.array(q['east'], float)

    def place(self, s, e, h): q = self.o+self.along*s+self.east*e; return (q[0], h, q[1])

    def mirror(self, X):
        """the same points at the other end of the house (s -> -s)"""
        d = X[..., [0, 2]]-self.o; X = X.copy(); X[..., [0, 2]] -= 2*(d@self.along)[..., None]*self.along
        return X

    def project(self, cam, X):
        """cam: {eye (s, e, h), ang (yaw, pitch, roll), f, shift, look (s, e), size}; returns pixels and depth"""
        eye = np.array(self.place(*cam['eye'])); ls, le = cam['look']
        fw = self.along*ls+self.east*le; rt = np.array((-fw[1], fw[0]))
        M = np.array(((rt[0], 0, rt[1]), (0, 1, 0), (fw[0], 0, fw[1])))
        q = Rotation.from_euler('yxz', cam['ang']).apply((np.asarray(X, float).reshape(-1, 3)-eye)@M.T)
        w, h = cam['size']
        return np.stack([w/2+cam['shift'][0]+cam['f']*q[:, 0]/q[:, 2], h/2+cam['shift'][1]-cam['f']*q[:, 1]/q[:, 2]], 1), q[:, 2]


def straight(F, view, im, u0, u1, h0, h1, depth, ppm, ends=False):
    """a piece of the photograph as a flat drawing: one pixel is 1/ppm metres on the upright plane e = depth (s = depth with ends)"""
    w, h = int(round((u1-u0)*ppm)), int(round((h1-h0)*ppm)); U = u0+(np.arange(w)+.5)/w*(u1-u0); H = h1-(np.arange(h)+.5)/h*(h1-h0); U, H = np.meshgrid(U, H)
    s, e = (np.full(U.shape, depth), U) if ends else (U, np.full(U.shape, depth)); q = F.o+F.along*s[..., None]+F.east*e[..., None]
    px, _ = F.project(view['cam'], np.stack([q[..., 0], H, q[..., 1]], -1)); a = np.asarray(im, float)
    return Image.fromarray(np.clip(np.stack([ndimage.map_coordinates(a[..., c], [px[:, 1]-.5, px[:, 0]-.5], order=1, mode='nearest') for c in range(3)], -1), 0, 255).astype(np.uint8).reshape(h, w, 3))


def solve(F, name, q, size):
    H0 = q.get('heights', {}); keys = list(H0); pts = q['points']
    def cam(p): return dict(eye=p[:3], ang=p[3:6], f=p[6], shift=p[7:9], look=q['look'], size=size)
    def world(p):
        H = dict(zip(keys, p[9:])); return [F.place(s, e, H.get(h, h)) for u, v, s, e, h in pts]
    def res(p):
        px, _ = F.project(cam(p), world(p)); r = []
        for (u, v, *_), (a, b) in zip(pts, px):
            if u is not None and v is not None: r += [(a-u)/8, (b-v)/8]
            else: r.append((a-u)/15 if v is None else (b-v)/15)
        r.append((p[2]-q['eye'][2])/6)
        if q.get('level'): r += [p[4]*600, p[5]*200]      # a picture whose verticals are upright: the camera looks level
        if 'near' in q: r += [(p[0]-q['eye'][0])/q['near'], (p[1]-q['eye'][1])/q['near']]; r.append(p[5]*200)
        sx, sy = q.get('shift_free', (150, 400)); r += [p[7]/sx, p[8]/sy, p[4]*30]      # raised for a picture that was cropped or had its verticals straightened
        r += [(p[9+i]-H0[k][0])/H0[k][1] for i, k in enumerate(keys)]
        return r
    p0 = [*q['eye'], 0, 0, 0, q['f'], *q.get('shift0', (0, 0))]+[H0[k][0] for k in keys]
    o = least_squares(res, p0, loss='soft_l1', x_scale=[10, 50, 3, .02, .02, .01, 200, 50, 100]+[3]*len(keys))
    px, _ = F.project(cam(o.x), world(o.x))
    err = [np.hypot(a-u, b-v) for (u, v, *_), (a, b) in zip(pts, px) if u is not None and v is not None]
    print(name, 'eye', o.x[:3].round(1), 'f', round(o.x[6]), 'error px mean %.1f max %.1f' % (np.mean(err), max(err)),
          {k: round(float(v), 1) for k, v in zip(keys, o.x[9:])})
    c = cam(o.x); return {k: (np.round(v, 6).tolist() if k != 'size' else v) for k, v in c.items()}


def sky_of(im):
    """the sky: blue, or bright without detail (clouds), and reached from the top edge"""
    a = np.array(im).astype(np.int16); r, b, s = a[..., 0], a[..., 2], a.sum(2)
    smooth = ndimage.gaussian_gradient_magnitude(s/3.0, 1.5) < 4
    lab, _ = ndimage.label(ndimage.binary_opening(((b-r > 8) & (s > 300)) | (smooth & (s > 420))))
    top = np.unique(lab[0]); sky = np.isin(lab, top[top > 0])
    return ndimage.binary_dilation(sky, iterations=3)


def no_sky(im, sky):
    """the sky round the outline is filled with the nearest stone or tile, for the edges of what is painted"""
    a = np.array(im)
    i = ndimage.distance_transform_edt(sky, return_distances=False, return_indices=True)
    return Image.fromarray(a[i[0], i[1]])


def stone(im, rect):
    """the colour of the lit stone in a patch of wall"""
    a = np.asarray(im.crop(rect), float).reshape(-1, 3); s = a.sum(1)
    return np.median(a[s > np.percentile(s, 50)], 0)


def build_sheets(sight):
    """solves the cameras and packs the straightened drawings ("sheets") of a sight whose model names them"""
    Q = config(sight); F = Frame(Q['frame']); P = photos(sight); SIZE = Q.get('size', 4096); ims, views = {}, {}; SKINS.mkdir(parents=True, exist_ok=True)
    for name, q in Q['views'].items():
        im = Image.open(P/q['file']).convert('RGB'); views[name] = dict(cam=solve(F, name, q, im.size))
        for sx0, sy0, sx1, sy1, dx, flip in q.get('patch', []): piece = im.crop((sx0, sy0, sx1, sy1)); im.paste(piece.transpose(Image.FLIP_LEFT_RIGHT) if flip else piece, (dx, sy0))
        ims[name] = im
    def cut(q):
        if 'file' in q:      # a picture taken head-on is a drawing already: origin (pixel of u=0, h=0) and pixels per metre
            (ox, oy), k = q['origin'], q['scale']; (u0, u1), (h0, h1) = q['u'], q['h']; kx, ky = k if isinstance(k, list) else (k, k)      # [across, up] if the straightening stretched it
            a = Image.open(P/q['file']).convert('RGB').crop((int(ox+u0*kx), int(oy-h1*ky), int(ox+u1*kx), int(oy-h0*ky))).resize((int(round((u1-u0)*q['ppm'])), int(round((h1-h0)*q['ppm']))), Image.LANCZOS)
            if q.get('sky'): a = no_sky(a, sky_of(a))
        else: a = straight(F, views[q['view']], ims[q['view']], *q['u'], *q['h'], q['depth'], q['ppm'], q.get('ends', False)); a = no_sky(a, sky_of(a)) if q.get('sky', True) else a
        for x0, x1, h0, h1, to, *flip in q.get('cover', []):      # something in front, covered with another place of the same drawing (metres)
            X = lambda u: int(round((u-q['u'][0])*q['ppm'])); Y = lambda h: int(round((q['h'][1]-h)*q['ppm'])); piece = a.crop((X(x0), Y(h1), X(x1), Y(h0))); a.paste(piece.transpose(Image.FLIP_LEFT_RIGHT) if flip else piece, (X(to), Y(h1)))
        p = np.asarray(a, float)
        if 'chroma' in q: l = p.mean(2, keepdims=True); p = l+(p-l)*q['chroma']      # calms an over-coloured photograph
        if q.get('raw'): return Image.fromarray(np.clip(p*np.array(q.get('gain', 1.0)), 0, 255).astype(np.uint8))      # the photograph's own colours
        f = p.reshape(-1, 3); f = f[np.ptp(f, 1) < 60] if 'target' not in q else f; lum = f.sum(1); ref = np.median(f[lum > np.percentile(lum, 55)], 0)      # the lit stone of this drawing
        return Image.fromarray(np.clip(np.array(q.get('target', Q['stone']))*(p/ref)**q.get('soft', .9), 0, 255).astype(np.uint8))      # soft < 1 lightens hard shadows
    todo = [('sheets', n, cut(q), q) for n, q in Q['sheets'].items()]+[('tiles', n, cut({**q['sheet'], 'sky': False}), q['sheet']) for n, q in Q['tiles'].items()]
    sheet = Image.new('RGB', (SIZE, SIZE), tuple(int(c) for c in Q['stone'])); out = dict(size=SIZE, views=views, sheets={}, tiles={}); x = y = row = 0; G = 16
    for kind, n, a, q in sorted(todo, key=lambda t: -t[2].height):
        if x+a.width+2*G > SIZE: x, y, row = 0, y+row, 0
        assert y+a.height+2*G <= SIZE, 'atlas full: lower ppm'
        wide = Image.fromarray(np.pad(np.asarray(a), ((G, G), (G, G), (0, 0)), 'edge')); sheet.paste(wide, (x, y)); row = max(row, wide.height)
        if kind == 'sheets': out[kind][n] = dict(rect=[x+G, y+G, a.width, a.height], u=q['u'], h=q['h'])
        else: out[kind][n] = dict(rect=[x+G, y+G, a.width, a.height], metres=[q['u'][1]-q['u'][0], q['h'][1]-q['h'][0]], h0=0)
        x += wide.width
    sheet.save(SKINS/f'{sight}.png'); (SKINS/f'{sight}.atlas.json').write_text(json.dumps(out)); print(sight, 'atlas used to row', y+row, 'of', SIZE)


def build(sight):
    if 'sheets' in config(sight): return build_sheets(sight)
    Q = config(sight); F = Frame(Q['frame']); P = photos(sight); SIZE = Q.get('size', 4096); V = Q['views']
    SKINS.mkdir(parents=True, exist_ok=True)
    atlas = Image.new('RGB', (SIZE, SIZE), (170, 162, 150)); skies = Image.new('L', (SIZE, SIZE)); out = {'size': SIZE, 'views': {}}; cams = {}; bottom = 0
    for name, q in V.items():
        im = Image.open(P/q['file']).convert('RGB'); own = q
        if 'like' in q: q = {**V[q['like']], **q}
        else: cams[name] = solve(F, name, q, im.size)
        cam = cams[q.get('like', name)]
        for sx0, sy0, sx1, sy1, dx, flip in q.get('patch', []):      # something standing in front, covered with a neighbouring bay
            piece = im.crop((sx0, sy0, sx1, sy1)); im.paste(piece.transpose(Image.FLIP_LEFT_RIGHT) if flip else piece, (dx, sy0))
        gain = np.array(Q['stone'])/stone(im, q['stone'])
        x0, y0, x1, y1 = q['crop']; k = min(q['width']/(x1-x0), 1.0); at = q['at']
        if 'like' not in own or 'at' in own:
            part = im.crop((x0, y0, x1, y1)); sky = sky_of(part); size = (int((x1-x0)*k), int((y1-y0)*k))
            a = Image.fromarray(np.clip(np.asarray(no_sky(part, sky))*gain, 0, 255).astype(np.uint8)).resize(size, Image.LANCZOS); skies.paste(Image.fromarray(sky).resize(size), tuple(at))
            atlas.paste(a, tuple(at)); bottom = max(bottom, at[1]+a.height)
        out['views'][name] = dict(cam=cam, crop=q['crop'], k=k, at=at, mirror=q.get('mirror', False), prio=q.get('prio', 1.0), skip=q.get('skip', []))
    x = 0; out['tiles'] = {}
    for name, q in Q.get('tiles', {}).items():      # pieces repeated where no photo looks
        src = Image.open(P/q['file']).convert('RGB'); g = np.array(Q['stone'])/stone(src, V[q['stone_view']]['stone'])
        t = Image.fromarray(np.clip(np.asarray(src.crop(q['crop']))*g, 0, 255).astype(np.uint8))
        atlas.paste(t, (x+4, SIZE-t.height-4))
        out['tiles'][name] = dict(rect=[x+4, SIZE-t.height-4, t.width, t.height], metres=q['metres'], h0=q['h0']); x += t.width+8
    atlas.save(SKINS/f'{sight}.png'); skies.save(SKINS/f'{sight}_sky.png')
    (SKINS/f'{sight}.atlas.json').write_text(json.dumps(out))
    print(sight, 'atlas used to row', bottom, 'of', SIZE)

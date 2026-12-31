"""Lays a sight's photographs on its model: models/<sight>.npz + data/skins/<sight>.atlas.json -> data/skins/<sight>.bin/.json.
Each triangle takes the photograph that sees it best; what none sees gets a repeated piece of wall or roof, or its own colour.
UV2.x: 0 photograph, 1 wall piece, 2 roof piece, 3 glass, 4 plain. landmarks.py calls build() where it would have placed the model."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.append(str(Path(__file__).resolve().parents[1]/'budapest')); sys.path.append(str(Path(__file__).resolve().parent))
import meshio
import atlas

EDGE = 4.0       # longer triangles are cut, so that a photo's edge or a shadow of the z-buffer takes only a part
ZRES = .5        # z-buffer pixels per photo pixel


def cut(t, c):
    """splits the longest edge until none is longer than EDGE"""
    T, C = [], []
    while len(t):
        e = np.linalg.norm(t-np.roll(t, -1, 1), axis=2); long = (e.max(1) > EDGE) & (np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1) > 4)
        T.append(t[~long]); C.append(c[~long]); t, c, e = t[long], c[long], e[long]
        r = (e.argmax(1)[:, None]+np.arange(3)) % 3; t = np.take_along_axis(t, r[:, :, None], 1); m = (t[:, 0]+t[:, 1])/2      # longest edge first
        t = np.concatenate([np.stack([t[:, 0], m, t[:, 2]], 1), np.stack([m, t[:, 1], t[:, 2]], 1)]); c = np.concatenate([c, c])
    return np.concatenate(T), np.concatenate(C)


def zbuffer(px, z, size):
    """nearest depth per cell; px: (n, 3, 2) in cells, z: (n, 3)"""
    w, h = size; Z = np.full((h, w), np.inf)
    lo = np.clip(np.floor(px.min(1)).astype(int), 0, (w, h)); hi = np.clip(np.ceil(px.max(1)).astype(int), 0, (w, h))
    for (a, b, c), d, (x0, y0), (x1, y1) in zip(px, z, lo, hi):
        if x1 <= x0 or y1 <= y0: continue
        u, v = b-a, c-a; det = u[0]*v[1]-u[1]*v[0]
        if abs(det) < 1e-9: continue
        X = np.arange(x0, x1)+.5-a[0]; Y = (np.arange(y0, y1)+.5-a[1])[:, None]
        s = (X*v[1]-Y*v[0])/det; r = (Y*u[0]-X*u[1])/det; inside = (s >= 0) & (r >= 0) & (s+r <= 1)
        if inside.any(): q = Z[y0:y1, x0:x1]; np.minimum(q, np.where(inside, d[0]+s*(d[1]-d[0])+r*(d[2]-d[0]), np.inf), out=q)
    return Z


def linear(c): return np.where(c < .04045, c/12.92, ((c+.055)/1.055)**2.4)


def model(sight):
    q = np.load(Path(__file__).resolve().parents[1]/'budapest/models'/f'{sight}.npz'); return q['v'].astype(float)[q['f']], q['c'].astype(int)


def build_sheets(sight, q, at, f, cell):
    """a model that says itself which drawing each triangle shows (sheet_kit.py)"""
    from sheet_kit import STONE, ROOF, GLASS, LIGHT
    A = json.loads((atlas.SKINS/f'{sight}.atlas.json').read_text()); Q = atlas.config(sight); t = q['v'].astype(float)[q['f']]; kind = q['kind']; n = len(t); uv = np.zeros((n, 3, 2)); mode = np.full(n, 4.); col = np.ones((n, 3))
    for i, name in enumerate(q['names']):
        s = kind == i; r = A['sheets'][str(name)]; (x, y, w, h), (u0, u1), (h0, h1) = r['rect'], r['u'], r['h']; p = q['uv'][s].astype(float)
        uv[s, :, 0] = (x+np.clip((p[..., 0]-u0)/(u1-u0)*w, .5, w-.5))/A['size']; uv[s, :, 1] = (y+np.clip((h1-p[..., 1])/(h1-h0)*h, .5, h-.5))/A['size']; mode[s] = 0
    nrm = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); nrm /= np.maximum(np.linalg.norm(nrm, axis=1), 1e-9)[:, None]; flat = np.abs(nrm[:, 1]) > .85
    tang = np.stack([-nrm[:, 2], nrm[:, 0]], 1); tang /= np.maximum(np.linalg.norm(tang, axis=1), 1e-9)[:, None]; tang[flat] = (1, 0); tang[(tang[:, 0]+tang[:, 1]*.37) < 0] *= -1
    for k, name, m in ((STONE, 'wall', 1), (ROOF, 'roof', 2)):
        s = kind == k; W, H = A['tiles'][name]['metres']; mode[s] = m; uv[s, :, 0] = (t[s][:, :, [0, 2]]*tang[s][:, None]).sum(2)/W
        up = np.where(flat[s][:, None], t[s][:, :, 2], t[s][:, :, 1]/np.maximum(np.sqrt(1-nrm[s, 1]**2), .3)[:, None]); uv[s, :, 1] = -up/H
        uv[s] -= np.floor(uv[s].min(1))[:, None]
    p = kind == STONE; col[p] = np.round(q['c'][p]/255./np.array(LIGHT), 2)
    mode[kind == GLASS] = 3; p = mode >= 3; col[p] = linear(q['c'][p]/255.); a = np.zeros((n, 3, 8)); a[:, :, :2] = uv; a[:, :, 2] = mode[:, None]; a[:, :, 4:7] = col[:, None]; a[:, :, 7] = 1
    placed = t[..., :1]*(f[0], 0, f[1])+t[..., 1:2]*(0, 1, 0)+t[..., 2:]*(-f[1], 0, f[0])+at
    meshio.save_pack(atlas.SKINS, sight, placed, a, cell); area = np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1); print(f'{sight} skin: {n} triangles, by area: photo {area[mode == 0].sum()/area.sum():.0%}, stone {area[mode == 1].sum()/area.sum():.0%}, roof {area[mode == 2].sum()/area.sum():.0%}')


def build(sight, at=(0, 0, 0), f=(1., 0.), cell=500.0):
    """at, f: where landmarks.py puts the model (see its model()); the photographs are solved in the model's own coordinates"""
    q = np.load(Path(__file__).resolve().parents[1]/'budapest/models'/f'{sight}.npz')
    if 'kind' in q: return build_sheets(sight, q, at, f, cell)
    Q = atlas.config(sight); F = atlas.Frame(Q['frame']); A = json.loads((atlas.SKINS/f'{sight}.atlas.json').read_text()); SIZE = A['size']
    t, c = cut(*model(sight)); n = len(t)
    nrm = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); area = np.linalg.norm(nrm, axis=1); nrm /= np.maximum(area, 1e-9)[:, None]; mid = t.mean(1)
    glass = (c[:, 0] < 40) & (c[:, 2] > 20); red = (c[:, 0] > 70) & (c[:, 0] > c[:, 1]*1.7); lead = (np.abs(c[:, 0]-c[:, 2]) < 12) & (c[:, 0] < 90); gilt = (c[:, 0] > 150) & (c[:, 2] < 90)
    samples = np.concatenate([mid[:, None], t*.6+mid[:, None]*.4], 1)      # (n, 4, 3)
    sky = np.asarray(Image.open(atlas.SKINS/f'{sight}_sky.png'))
    best = np.zeros(n); uv = np.zeros((n, 3, 2)); mode = np.full(n, 4.)
    for v in A['views'].values():
        cam = v['cam']; m = F.mirror if v['mirror'] else (lambda X: X); px, z = F.project(cam, m(t)); px = px.reshape(n, 3, 2); z = z.reshape(n, 3); w, h = cam['size']
        Z = zbuffer(px*ZRES, z, (int(w*ZRES), int(h*ZRES)))
        sp, sz = F.project(cam, m(samples)); at_z = np.clip((sp*ZRES).astype(int), 0, (Z.shape[1]-1, Z.shape[0]-1))
        seen = (sz <= Z[at_z[:, 1], at_z[:, 0]]+1.5).reshape(n, 4).sum(1) >= 2
        d = m(mid)-np.array(F.place(*cam['eye'])); d /= np.linalg.norm(d, axis=1)[:, None]; facing = np.abs((d*(m(mid+nrm)-m(mid))).sum(1))
        x0, y0, x1, y1 = v['crop']
        for p in (px, sp): p[..., 1] = np.where((p[..., 1] > y1) & (p[..., 1] < y1+80), y1-2, p[..., 1])      # feet of the walls, just under the picture
        inside = ((px >= (x0, y0)) & (px <= (x1, y1))).all((1, 2))
        for bx0, by0, bx1, by1 in v['skip']: inside &= ~((px >= (bx0, by0)) & (px <= (bx1, by1))).all(2).any(1)      # a pole in front
        smp = np.clip((np.array(v['at'])+(sp-(x0, y0))*v['k']).astype(int), 0, SIZE-1); inside &= (sky[smp[:, 1], smp[:, 0]] > 127).reshape(n, 4).sum(1) < 2
        take = seen & inside & (facing > .2) & (facing*v['prio'] > best) & ~glass
        best[take] = facing[take]*v['prio']; uv[take] = (np.array(v['at'])+(px[take]-(x0, y0))*v['k'])/SIZE; mode[take] = 0
    base = np.array(Q.get('base_stone', (222, 215, 196)))/255.      # STONE of tools/blender/stone.py
    stone = linear(np.array(Q['stone'])/255.)
    if 'wall' in A['tiles']:
        x, y, w, h = A['tiles']['wall']['rect']; wall = np.asarray(Image.open(atlas.SKINS/f'{sight}.png').convert('RGB').crop((x, y, x+w, y+h)), float).reshape(-1, 3)/255
        stone = linear(np.median(wall[wall.sum(1) > np.percentile(wall.sum(1), 50)], 0))
    col = linear(c/255.)*(stone/linear(base))*Q.get('plain', .72)      # plain stone as dark as a photographed wall on average
    col[red | lead | gilt | glass] = linear(c[red | lead | gilt | glass]/255.)
    flat = np.abs(nrm[:, 1]) > .85
    wallstone = (np.abs(c-Q.get('wall_colour', (212, 204, 184))).max(1) <= 9) & (area > 2)      # plain wall, not trim
    rest = mode != 0
    tang = np.stack([-nrm[:, 2], nrm[:, 0]], 1); tang /= np.maximum(np.linalg.norm(tang, axis=1), 1e-9)[:, None]
    tang[(tang[:, 0]+tang[:, 1]*.37) < 0] *= -1      # one direction whatever the winding
    for m, name, sel in ((1, 'wall', rest & wallstone & ~flat), (2, 'roof', rest & red & ~flat)):
        if name not in A['tiles']: continue
        T = A['tiles'][name]; W, H = T['metres']; mode[sel] = m
        uv[sel, :, 0] = (t[sel][:, :, [0, 2]]*tang[sel][:, None]).sum(2)/W; uv[sel, :, 1] = -(t[sel][:, :, 1]-T['h0'])/H
    mode[glass] = 3; col[(mode == 0) | (mode == 1) | (mode == 2)] = 1.0
    a = np.zeros((n, 3, 8)); a[:, :, :2] = uv; a[:, :, 2] = mode[:, None]; a[:, :, 4:7] = col[:, None]; a[:, :, 7] = 1
    placed = t[..., :1]*(f[0], 0, f[1])+t[..., 1:2]*(0, 1, 0)+t[..., 2:]*(-f[1], 0, f[0])+at
    meshio.save_pack(atlas.SKINS, sight, placed, a, cell)
    print(f'{sight} skin: {n} triangles, photo {np.mean(mode == 0):.0%}, wall piece {np.mean(mode == 1):.0%}, roof piece {np.mean(mode == 2):.0%}, plain {np.mean(mode == 4):.0%}')

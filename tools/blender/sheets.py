"""Photographed sheets laid on a Blender model: panels are listed here and written to models/<sight>_panels.npz; tools/hybrid/joined.py puts them together with the plain model.
A wall f is a museum.F whose u runs from left to right as seen from outside."""
import math
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from museum import F
from stone import quad, jit

V, UV, K, NAMES = [], [], [], []
REVEAL = (.42, .39, .33)


def wall(p, q):
    """from the left to the right end as seen from outside, in the world's (x, z)"""
    f = F.__new__(F); f.a = np.array(p, float); b = np.array(q, float); f.L = float(np.linalg.norm(b-f.a)); f.d = (b-f.a)/f.L; f.o = np.array((-f.d[1], f.d[0])); return f


def opening(s, w, h):
    """(foot, top) of a rectangle or (foot, spring, tip) of an arch"""
    if len(h) == 2: return [(s-w/2, h[0]), (s+w/2, h[0]), (s+w/2, h[1]), (s-w/2, h[1])]
    n = 12; return [(s-w/2, h[0]), (s+w/2, h[0])]+[(s+w/2*math.cos(math.pi*i/n), h[1]+(h[2]-h[1])*math.sin(math.pi*i/n)) for i in range(n+1)]


def poly(name, f, ring, sheet, e=0., holes=(), reveal=REVEAL):
    """ring: outline (u, h) on the wall; sheet: (u, h) -> place on the sheet; holes: (ring in (u, h), depth, shows the photo at the back)"""
    if name not in NAMES: NAMES.append(name)
    def tris(loops, e):
        pts = [p for l in loops for p in l]
        for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in l] for l in loops]):
            a, b, c = (pts[i] for i in t); s = (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
            if abs(s) < 1e-7: continue
            if s > 0: b, c = c, b
            V.append([f(*p, e) for p in (a, b, c)]); UV.append([sheet(*p) for p in (a, b, c)]); K.append(NAMES.index(name))
    tris([list(ring)]+[list(h[0]) for h in holes], e)
    for r, deep, back in holes:
        if back: tris([list(r)], e-deep)
        cx, cy = np.mean(r, axis=0)
        for (a, b), (c, d) in zip(r, list(r[1:])+[r[0]]):
            n = np.array((cx-(a+c)/2, cy-(b+d)/2)); quad(f(a, b, e), f(c, d, e), f(c, d, e-deep), f(a, b, e-deep), jit(reveal, .03), (f.d[0]*n[0], n[1], f.d[1]*n[0]))


def pane(name, f, u0, u1, h0, h1, s0, s1, k0, k1, e=0., holes=()):
    """a rectangle that shows s0..s1, k0..k1; holes on the sheet: (s, w, h, depth[, back])"""
    a, b = (u1-u0)/(s1-s0), (h1-h0)/(k1-k0); inside = [q for q in holes if min(s0, s1)+.02 < q[0]-q[1]/2 and q[0]+q[1]/2 < max(s0, s1)-.02 and k0+.02 < q[2][0] and q[2][-1] < k1-.02]
    H = [([(u0+(s-s0)*a, h0+(k-k0)*b) for s, k in opening(*q[:3])], q[3], q[4] if len(q) > 4 else True) for q in inside]
    poly(name, f, [(u0, h0), (u1, h0), (u1, h1), (u0, h1)], lambda u, h: (s0+(u-u0)/a, k0+(h-h0)/b), e, H)


def save_panels(sight):
    np.savez_compressed(Path(__file__).resolve().parents[1]/f'budapest/models/{sight}_panels.npz', v=np.array(V, np.float32), uv=np.array(UV, np.float32), k=np.array(K), names=np.array(NAMES)); print(len(K), 'photographed triangles')

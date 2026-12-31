"""The Opera House: long sides and roofs of tools/blender/opera.py (opera_base.npz) moved to the measured heights, with photographed stone; the front with its
loggia, the porch, the two wings beside the front and the flanks from one photograph straightened by opera_flat.py. s along the front to the right, e out of it."""
from pathlib import Path
import math, runpy
import numpy as np
import atlas
from sheet_kit import Model, STONE, PLAIN, GLASS, LIGHT, SHADE

HERE = Path(__file__).resolve().parent; MODELS = HERE.parents[1]/'tools/budapest/models'; runpy.run_path(str(HERE/'opera_flat.py'))
Q = atlas.config('opera'); F = atlas.Frame(Q['frame']); M = Model(F, Q['sheets']); C = .3; PALE, DIM, WOOD = (.60, .55, .46), (.26, .23, .19), (.30, .17, .10)

z = np.load(MODELS/'opera_base.npz'); v = z['v'].astype(float)[z['f']]; c = z['c'].astype(int)
v[..., 1] = np.interp(v[..., 1], [-9, 0, 9.8, 10.85, 20.2, 21.95, 23.2, 60], [-9, 0, 9.05, 9.6, 18.85, 21.2, 22.25, 59.4])      # drawn heights to measured ones
wall = (c[:, 0] > 200) & (c[:, 1] < 60) & (c[:, 2] > 200); glass = (c.max(1) < 75) & (c[:, 2] > c[:, 0]+8)
kind = np.where(wall, STONE, np.where(glass, GLASS, PLAIN)); pale = (c.min(1) > 90) & ~wall & (c[:, 0] > c[:, 2]+12); c[pale] = c[pale]*(.80, .79, .78); c[wall] = np.array(LIGHT)*255


def proud(name, a, b, u0, u1, lo, hi, y0, y1, t):
    """a pilaster: the strip lo..hi of the drawing, standing t before the face"""
    a, b = np.array(a, float), np.array(b, float); w = M.outward(a, b); p = lambda u: a+(b-a)*(u-u0)/(u1-u0); K = M.names.index(name); l, r = (lo, hi) if u0 < u1 else (hi, lo); P, R = p(l), p(r)
    M.quad((*(P+w*t), y0), (*(R+w*t), y0), (*(R+w*t), y1), (*(P+w*t), y1), LIGHT, K, ((l, y0), (r, y0), (r, y1), (l, y1)))
    for q in (P, R): M.quad((*q, y0), (*(q+w*t), y0), (*(q+w*t), y1), (*q, y1)); 
    M.quad((*P, y1), (*(P+w*t), y1), (*(R+w*t), y1), (*R, y1), PALE, PLAIN)


def base(a, b):
    a, b = np.array(a, float), np.array(b, float); w = M.outward(a, b); L = np.hypot(*(b-a)); M.box((a+b)/2+w*.1, b-a, -2, .95, L+.2, .3, PALE, PLAIN)


def niche_bay(a, b, flip=False):      # the end bay with the statue: 4.45 m of the drawing
    u0, u1 = (-10.55, -14.95) if not flip else (-14.95, -10.55)
    M.panel('front', a, b, u0, u1, .35, 20.1)
    for lo, hi in ((-14.92, -13.95), (-11.6, -10.72)): proud('front', a, b, u0, u1, lo, hi, 11.3, 18.72, .22)
    base(a, b); a, b = np.array(a, float), np.array(b, float); w = M.outward(a, b); d = (b-a)/np.hypot(*(b-a)); m = a+(b-a)*(-12.66-u0)/(u1-u0)
    M.box(m+w*.18, d, 7.0, 7.16, 2.3, .45, PALE, PLAIN); M.box(m+w*.14, d, 4.85, 4.98, 1.3, .3, PALE, PLAIN); M.box(m+w*.25, d, 12.2, 12.42, 1.8, .5, PALE, PLAIN); M.box((a+b)/2+w*.12, d, 11.2, 11.34, np.hypot(*(b-a)), .3, PALE, PLAIN)


def rail(m, d, w, y, L):      # a balcony with its balusters
    M.box(m+w*.3, d, y-.22, y, L+.3, .75, PALE, PLAIN); M.box(m+w*.5, d, y+.82, y+1.0, L+.1, .3, PALE, PLAIN)
    for k in (-1, 1): M.box(m+w*.5+d*k*(L/2-.2), d, y, y+.82, .4, .28, PALE, PLAIN)
    n = int((L-.9)/.27)
    for i in range(n): p = m+w*.5+d*((i+.5)/n-.5)*(L-.9); M.lathe(p, [(.05, y), (.095, y+.25), (.045, y+.55), (.07, y+.82)], 6, PALE, PLAIN)


def wing_bay(a, b, flip=False):      # the arch over the door: 9.2 m of the drawing
    u0, u1 = (-15.0, -24.0) if not flip else (-24.0, -15.0); M.panel('wing', a, b, u0, u1, 1.02, 20.1); base(a, b)
    a, b = np.array(a, float), np.array(b, float); w = M.outward(a, b); d = (b-a)/np.hypot(*(b-a)); at = lambda u: a+(b-a)*(u-u0)/(u1-u0)
    for lo, hi in ((-22.4, -21.55), (-17.5, -16.65)): proud('wing', a, b, u0, u1, lo, hi, 11.3, 18.9, .2)
    rail(at(-19.5), d, w, 11.75, 3.0); m = at(-19.45)
    for s in (-1, 1): p, q = m+d*s*2.45+w*.3, m+w*.3; M.bar((*p, 6.35), (*q, 7.5), .22, PALE)
    M.box(m+w*.28, d, 6.05, 6.3, 4.9, .6, PALE, PLAIN); M.box(m+w*.7, d, -1, 1.04, 3.4, 1.4, PALE, PLAIN)
    for i in range(4): M.box(m+w*(1.55+.32*i), d, -1, .86-.2*i, 4.0+.4*i, .34, PALE, PLAIN)


L_, R_ = -15.1, 15.7; HALF = 11.25
niche_bay((R_, -.5), (C+HALF, -.5), True); niche_bay((C-HALF, -.5), (L_, -.5))
# ---- the loggia: five equal bays, their arches .6 behind the columns
KF = M.names.index('front'); FACE, COL = -1.1, 2.6
for k in range(-2, 3):
    m = C+4.5*k; M.panel('front', (m+2.25, FACE), (m-2.25, FACE), 2.35, -2.15, 11.32, 18.75); rail(np.array((m, FACE+.1)), np.array((1., 0)), np.array((0, 1.)), 11.35, 2.75)
    M.quad((m+2.25, -.5, 18.72), (m-2.25, -.5, 18.72), (m-2.25, -.5, 20.1), (m+2.25, -.5, 20.1), LIGHT, KF, ((2.35, 18.8), (-2.15, 18.8), (-2.15, 20.1), (2.35, 20.1)))
    M.quad((m+2.25, -.5, 9.4), (m-2.25, -.5, 9.4), (m-2.25, -.5, 11.33), (m+2.25, -.5, 11.33), LIGHT, KF, ((-10.6, 9.45), (-14.9, 9.45), (-14.9, 11.25), (-10.6, 11.25)))
M.quad((C+HALF, FACE, 18.72), (C-HALF, FACE, 18.72), (C-HALF, -.5, 18.72), (C+HALF, -.5, 18.72), DIM, PLAIN); M.quad((C-HALF, FACE, 11.33), (C+HALF, FACE, 11.33), (C+HALF, -.2, 11.33), (C-HALF, -.2, 11.33), PALE, PLAIN)
for s in (-1, 1): x = C+s*HALF; M.quad((x, -.5, 11.3), (x, FACE, 11.3), (x, FACE, 18.75), (x, -.5, 18.75))
for k in range(-2, 2):
    x = C+4.5*(k+.5); M.box((x, -.45), (1, 0), 9.4, 11.45, 1.35, .75, PALE, PLAIN)
    M.lathe((x, -.45), [(.57, 11.45), (.57, 11.6), (.44, 11.85), (.44, 13.5), (.39, 17.6), (.42, 17.7), (.56, 18.55), (.60, 18.72)], 20, LIGHT, KF, sheet=('front', COL))
PE, PW = 5.6, 7.5
# ---- the ground floor behind the porch, with its three doors
for x0, x1, col in ((C+HALF, C+PW, LIGHT), (C+PW, C-PW, (.46, .43, .37)), (C-PW, C-HALF, LIGHT)): M.quad((x0, -.5, -2), (x1, -.5, -2), (x1, -.5, 9.45), (x0, -.5, 9.45), col)
for k in (-1, 0, 1):
    x = C+4.5*k; M.box((x, -.42), (1, 0), .6, 4.6, 2.5, .3, PALE, PLAIN); M.box((x, -.36), (1, 0), .62, 4.3, 2.0, .3, WOOD, PLAIN); M.box((x, -.3), (1, 0), .62, 3.2, .05, .22, DIM, PLAIN); M.box((x, -.3), (1, 0), 4.6, 4.85, 2.9, .6, PALE, PLAIN)
# ---- the porch
KP = M.names.index('porch'); TOP = 8.25
def pbay(a, b): M.panel('porch', a, b, 2.65, -1.85, .64, TOP)
for k in (-1, 0, 1): m = C+4.5*k; pbay((m+2.25, PE), (m-2.25, PE)); M.quad((m+2.25, PE-1.0, .64), (m+1.35, PE-1.0, .64), (m+1.35, PE-1.0, 6.6), (m+2.25, PE-1.0, 6.6)); M.quad((m-1.35, PE-1.0, .64), (m-2.25, PE-1.0, .64), (m-2.25, PE-1.0, 6.6), (m-1.35, PE-1.0, 6.6))
for s in (-1, 1):
    x = C+s*(PW-.05); y0, y1 = .55, 5.05; a, b = ((x, y0), (x, y1)) if s > 0 else ((x, y1), (x, y0)); pbay(a, b)
    for lo, hi in ((-.5, y0), (y1, PE)): a, b = ((x, lo), (x, hi)) if s > 0 else ((x, hi), (x, lo)); M.quad((*a, .6), (*b, .6), (*b, TOP), (*a, TOP))
    M.box((C+s*(6.75+.36), PE-.02), (1, 0), .6, TOP, .8, .1, LIGHT, STONE)
M.box((C, 2.65), (1, 0), 8.2, 8.75, 2*PW+1.1, PE+1.0, PALE, PLAIN); M.quad((C-PW-.55, -.5, 8.2), (C+PW+.55, -.5, 8.2), (C+PW+.55, PE+.6, 8.2), (C-PW-.55, PE+.6, 8.2), DIM, PLAIN)
M.quad((C-PW, -.5, 6.7), (C+PW, -.5, 6.7), (C+PW, PE-.9, 6.7), (C-PW, PE-.9, 6.7), DIM, PLAIN)
for k in range(4):
    x = C+4.5*(k-1.5); M.box((x, PE+.12), (1, 0), -1, 1.18, 1.25, 1.0, PALE, PLAIN)
    M.lathe((x, PE+.2), [(.55, 1.18), (.55, 1.32), (.44, 1.5), (.43, 3.0), (.39, 6.15), (.47, 6.35), (.52, 6.6)], 20, LIGHT, KP, sheet=('porch', 2.78)); M.box((x, PE+.2), (1, 0), 6.58, 6.72, 1.2, 1.1, PALE, PLAIN)
    M.quad((x+.5, PE+.5, 6.72), (x-.5, PE+.5, 6.72), (x-.5, PE+.5, TOP+.1), (x+.5, PE+.5, TOP+.1), LIGHT, KP, ((3.25, 6.7), (2.25, 6.7), (2.25, 8.2), (3.25, 8.2)))
    for s in (-1, 1): q = ((x+s*.5, PE, 6.72), (x+s*.5, PE+.5, 6.72), (x+s*.5, PE+.5, TOP+.1), (x+s*.5, PE, TOP+.1)); M.quad(*(q if s > 0 else q[::-1]), DIM, PLAIN)
# ---- the wings beside the front and the flanks between
wing_bay((-15.1, -14.1), (-24.3, -14.1)); wing_bay((25.0, -14.2), (15.7, -14.2), True)
niche_bay((L_, -.5), (L_, -4.95), True); wing_bay((L_, -4.95), (L_, -14.1)); niche_bay((R_, -4.95), (R_, -.5)); wing_bay((R_, -14.2), (R_, -4.95), True)

n = len(c); V = np.concatenate([v.reshape(-1, 3), np.array(M.v, float).reshape(-1, 3)]).astype(np.float32)
np.savez_compressed(MODELS/'opera.npz', v=V, f=np.arange(len(V), dtype=np.int32).reshape(-1, 3), c=np.concatenate([c, (np.clip(M.c, 0, 1)*255+.5).astype(int)]).astype(np.uint8),
                    kind=np.concatenate([kind, M.k]).astype(np.int16), uv=np.concatenate([np.zeros((n, 3, 2)), np.array(M.uv, float)]).astype(np.float32), names=np.array(M.names))
print('opera', len(V)//3, 'triangles, top', V[:, 1].max().round(1))

"""Fácán Fogadó (József Hild's hotel of 1856), Zugliget: see measures/facan.json. Extras: the entrance portico with stairs and terrace,
the curved and the bracketed balcony with the colonnade over the garages, garage leaves, fanlight tracery, chimneys and the siren"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
import stone
h = House('facan', 268366596); h.build()
T = h.style['trim']; W = h.style['wall']; IRON = (.14, .19, .17); WHITE = (.66, .66, .61); STONE_ = (.58, .57, .53)


def squeeze(f, start, keep, k):
    """draws what was added since start closer to the wall beyond keep, so that nothing stands out too far"""
    o = np.array(f(0, 0, 0)); n = np.array(f.O)
    for i in range(start, len(stone.V)):
        e = float(np.dot(np.array(stone.V[i])-o, n))
        if e > keep: stone.V[i] = tuple(np.array(stone.V[i])-n*(e-keep)*(1-k))
def side(f, u): return (u*f.d[0], 0, u*f.d[1])
def block(f, u0, u1, h0, h1, col, e0, e1):
    """a free standing block, all sides"""
    f.bar(u0, u1, h0, h1, col, e1, e0)
    quad(f(u0, h0, e0), f(u1, h0, e0), f(u1, h1, e0), f(u0, h1, e0), col, (-f.O[0], 0, -f.O[2]))
def column(f, u, e, h0, h1, r, col):
    p = f(u, 0, e); lathe((p[0], p[2]), [(r*1.3, h0), (r*1.3, h0+.15), (r, h0+.28), (r*.85, h1-.35), (r*1.0, h1-.3), (r*1.3, h1-.12)], 14, col); box((p[0], p[2]), f.d, h1-.12, h1, r*2.8, r*2.8, col)
def rail(f, P, h0, hh=1.0):
    """an iron railing along the points (u, e)"""
    for (u0, e0), (u1, e1) in zip(P, P[1:]):
        for y0, y1 in ((h0+.08, h0+.12), (h0+hh-.17, h0+hh-.14), (h0+hh-.05, h0+hh)):
            for g in (1, -1): quad(f(u0, y0, e0), f(u1, y0, e1), f(u1, y1, e1), f(u0, y1, e0), IRON, (g*f.O[0], 0, g*f.O[2]))
        n = max(1, round(math.hypot(u1-u0, e1-e0)/.15))
        for i in range(n):
            t = i/n; p = f(u0+(u1-u0)*t, 0, e0+(e1-e0)*t); box((p[0], p[2]), f.d, h0, h0+hh, .025, .025, IRON, False)
def slab(f, P, h0, h1, col, e0=0.):
    """a floor slab whose outer edge runs along the points (u, e)"""
    for (u0, a), (u1, b) in zip(P, P[1:]):
        quad(f(u0, h0, a), f(u1, h0, b), f(u1, h1, b), f(u0, h1, a), col, f.O)
        for y, g in ((h0, -1), (h1, 1)): quad(f(u0, y, e0), f(u1, y, e0), f(u1, y, b), f(u0, y, a), col, (0, g, 0))
    for (u, a), g in ((P[0], -1), (P[-1], 1)): quad(f(u, h0, e0), f(u, h0, a), f(u, h1, a), f(u, h1, e0), col, side(f, g))
def fan(f, u, w, top, e, col=WHITE):
    """the tracery of the fanlight: two rings, spokes and a row of small arches round the edge"""
    a = w/2; sp = top-a; g = e-.18+.11
    def at(t, r): return f(u-a*r*math.cos(t), sp+a*r*math.sin(t), g)
    def seg(t0, r0, t1, r1, th=.022):
        p = np.array((-a*r0*math.cos(t0), a*r0*math.sin(t0))); q = np.array((-a*r1*math.cos(t1), a*r1*math.sin(t1))); d = q-p; n = np.array((-d[1], d[0]))*th/max(np.linalg.norm(d), 1e-9)
        quad(*(f(u+x, sp+y, g) for x, y in (p+n, q+n, q-n, p-n)), col, f.O)
    for r in (.36, .66, .97):
        for j in range(14): seg(math.pi*j/14, r, math.pi*(j+1)/14, r)
    for j in range(1, 8): seg(math.pi*j/8, .14, math.pi*j/8, .66)
    for j in range(8):
        c = math.pi*(j+.5)/8; C = np.array((-.81*math.cos(c), .81*math.sin(c))); K = [C+.15*np.array((math.cos(q), math.sin(q))) for q in np.linspace(0, 2*math.pi, 9)]
        for p, q in zip(K, K[1:]): seg(math.atan2(p[1], -p[0]), np.hypot(*p), math.atan2(q[1], -q[0]), np.hypot(*q), .016)
    f.bar(u-a, u+a, sp-.07, sp+.02, col, g+.015, g-.05)
def chimney(f, u, e, top):
    block(f, u-.35, u+.35, h.H, top, (.62, .48, .36), e-.3, e+.3); block(f, u-.42, u+.42, top, top+.14, (.5, .42, .34), e-.37, e+.37)


# north-west end: stairs up to the recessed door, a deep porch on two pillars and two columns, the terrace over it
f = h.front['0']; STAIN = (.68, .62, .48); start = len(stone.V)
n = 16
for i in range(n):      # the flight
    y = 3.23*(i+1)/n; e = 1.97-1.35*i/n
    f.bar(5.7, 14.45, y-3.23/n, y, jit(STONE_, .05), e, 0.)
f.bar(5.7, 14.45, -1.5, 0, STONE_, 1.97, 0.)
for u0, u1 in ((4.45, 5.55), (14.55, 15.65)):
    block(f, u0-.1, u1+.1, -1.5, 3.23, T, 0., 1.93); block(f, u0, u1, 3.23, 7.35, T, .95, 1.88)
    for k in range(8): f.bar(u0-.005, u1+.005, 3.7+k*.46, 3.73+k*.46, mix(T, .75), 1.9, 1.87)
for u in (5.5, 14.5): block(f, u-.18, u+.18, -1.5, 1.0, WHITE, 1.93, 1.99)
for u in (7.75, 12.35): column(f, u, .75, 3.23, 7.35, .29, T)
block(f, 4.4, 15.7, 7.35, 7.55, T, 0., 1.9); block(f, 4.4, 15.7, 7.55, 8.25, STAIN, 0., 1.86)
for u0, u1 in ((5.2, 6.4), (8.9, 9.7), (13.1, 14.3)): f.bar(u0, u1, 7.65, 8.05, jit((.66, .55, .32), .08), 1.89, 1.86)
block(f, 4.3, 15.8, 8.25, 8.4, (.42, .45, .45), 0., 1.97)
rail(f, [(4.5, .05), (4.5, 1.85), (14.5, 1.85)], 8.4)
block(f, 14.55, 15.6, 8.4, 9.75, T, 1.0, 1.86); block(f, 14.47, 15.68, 9.75, 9.92, T, .95, 1.92)
for u in (5.0, 8.6, 11.6, 14.3): block(f, u-.06, u+.06, 8.4, 9.8, (.33, .28, .22), .9, 1.02)
block(f, 4.5, 14.6, 9.8, 9.93, (.22, .22, .21), 0., 1.25)
for k in range(13): u = 4.7+k*.78; f.bar(u, u+.5, 9.62+.08*(k % 3), 9.8, jit((.27, .27, .25), .15), 1.27, 1.2)
fan(f, 10.05, 2.6, 6.1, 0.)
for k in range(12): u = 4.2+k*1.05; f.bar(u, u+.5, 10.08, 10.3, mix(T, .9), .47, .45)
p = f(6.85, 0, -1.6)      # the siren on the roof
lathe((p[0], p[2]), [(.09, 10.4), (.07, 14.0), (.2, 14.05), (.45, 14.15), (.45, 14.25), (.2, 14.3), (.38, 14.4), (.3, 14.55), (0, 14.62)], 10, (.62, .64, .65))

squeeze(f, start, 0., .85)

# north-east side: two balconies, the colonnade, the garage leaves
f = h.front['1']; GREEN = (.17, .30, .28); RED = (.40, .24, .20); start = len(stone.V)
P = [(9.5+5.7*i/24, .75+.7*abs(math.sin(math.pi*i/12))**.6) for i in range(25)]
slab(f, P, 4.85, 5.15, T); rail(f, [(9.5, .02)]+P+[(15.2, .02)], 5.15)
slab(f, [(15.3, 1.9), (29.5, 1.9)], 4.85, 5.15, T, .6); rail(f, [(15.3, .62), (15.3, 1.85), (29.45, 1.85), (29.45, .62)], 5.15)
def bracket(u, e0, e1):
    for s in (-.2, .2): quad(f(u+s, 3.4, e0), f(u+s, 4.55, e1), f(u+s, 4.85, e1), f(u+s, 4.85, e0), T, side(f, s))
    quad(f(u-.2, 3.4, e0), f(u+.2, 3.4, e0), f(u+.2, 4.55, e1), f(u-.2, 4.55, e1), mix(T, .92), f.O)
    block(f, u-.24, u+.24, 4.55, 4.85, T, e0, e1+.03)
for u in (15.75, 19.2, 22.4, 25.6, 29.0): bracket(u, .6, 1.78)
bracket(9.9, 0., .85)
block(f, 15.55, 16.15, 5.15, 8.6, T, 1.0, 1.6)
for u in (19.2, 22.4, 25.6, 28.95): column(f, u, 1.35, 5.15, 8.6, .23, T)
block(f, 15.35, 29.4, 8.6, 9.25, T, .6, 1.7); block(f, 15.25, 29.5, 9.25, 9.45, T, .6, 1.95)
for u in (17.6, 20.8, 24.0, 27.2):
    e = f.out(u); g = e-.18
    for k in (-1, 1):
        x0, x1 = sorted((u+k*.02, u+k*1.19)); f.bar(x0, x1, 0, 2.85, jit(GREEN, .08), g+.11, g)
        for y0, y1 in ((.25, 1.05), (1.25, 2.6)): f.bar(x0+.18, x1-.18, y0, y1, mix(GREEN, 1.3), g+.13, g+.11)
for u in (19.2, 22.4, 25.6): f.bar(u-.3, u+.3, 0, 1.05, jit(RED, .06), f.out(u)+.17, f.out(u))

squeeze(f, start, .6, .8)

# south-east side and the courtyard: the fanlights
f = h.front['2']
for u in (5.3, 8.25, 11.2): fan(f, u, 1.7, 4.6, f.out(u))
f = h.front['5']
for u in (2.2, 4.6, 7.0, 9.4, 11.8, 14.2): fan(f, u, 1.6, 4.3, 0.)
for k, us in (('5', (3.6, 12.4)), ('3', (6.0,)), ('7', (7.0,)), ('1', (8.0, 33.0))):
    for u in us: chimney(h.front[k], u, -3.0, 13.6)
# inner corners: the kit's end caps and mitred band ends are seen from behind by the neighbouring wall; turn them round
flip = set()
for f in h.front.values():
    for g, t in enumerate(f.turn):
        if t >= 0: continue
        o = np.array(f(0, 0, 0)); d = np.array((f.d[0], 0, f.d[1])); n = np.array(f.O); x = f.ends(0.)[g]
        for i in range(0, len(stone.V), 3):
            q = np.array(stone.V[i:i+3])-o; u = q @ d; e = q @ n
            cap = np.all(abs(u-x) < .02) and np.all(e < .02) and np.all(e > -F-.02)
            mitre = np.all(e > -F-.05) and np.all(e < 1.) and all(abs(a-f.ends(b)[g]) < .025 for a, b in zip(u, e))
            if cap or mitre: flip.add(i)
for i in flip: stone.V[i+1], stone.V[i+2] = stone.V[i+2], stone.V[i+1]
# the sides of frames and jambs near the inner corners are looked at from behind by the wall round the corner: give them a back
for k in '456':
    f = h.front[k]; o = np.array(f(0, 0, 0)); d = np.array((f.d[0], 0, f.d[1])); n = np.array(f.O)
    for i in range(0, len(stone.C)*3, 3):
        a, b, c = (np.array(v) for v in stone.V[i:i+3]); m = np.cross(b-a, c-a); e = (np.array((a, b, c))-o) @ n; u = (np.array((a, b, c))-o) @ d
        if abs(m @ d) > .2*np.linalg.norm(m) > 0 and e.min() > -F-.08 and e.max() < .7 and u.min() > -.5 and u.max() < f.L+.5: stone.tri(*(tuple(v+m/np.linalg.norm(m)*.002) for v in (a, c, b)), stone.C[i//3])      # 2 mm out, so that the back is in front
h.save()

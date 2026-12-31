"""The Parliament from straightened photographs: python tools/hybrid/parliament_model.py -> tools/budapest/models/parliament.npz
Places are (s, e, h): s south along the river, e towards Kossuth ter, h over the river terrace; the square lies about 2 m higher.
Outline: mapped. Heights, bays, roofs, dome and towers: measured on the drawings of "hybrid.py measure"."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.append(str(Path(__file__).resolve().parent))
import atlas
from sheet_kit import *

Q = atlas.config('parliament'); M = Model(atlas.Frame(Q['frame']), Q['sheets'])
G = -2.0      # foot of the walls, under the ground


def both(f):
    """the north half as given, the south half mirrored"""
    for k in (1, -1): f(k)


def W(k, name, a, b, u0, u1, y0, y1, bays=(), **o):
    """a wall of the north half (k = 1) or its mirror picture; a to b with the outside on the right"""
    if k > 0: M.wall(name, a, b, u0, u1, y0, y1, bays, **o)
    else: M.wall(name, (-b[0], b[1]), (-a[0], a[1]), u1, u0, y0, y1, bays, **o)


def rep(k, name, a, b, u0, u1, n, y0, y1, bays=(), **o):
    """the same piece of drawing n times along a wall"""
    a, b = np.array(a, float), np.array(b, float)
    for i in range(n): W(k, name, a+(b-a)*i/n, a+(b-a)*(i+1)/n, u0, u1, y0, y1, bays, **o)


# ------------------------------------------------------------ walls
PB = dict(butt=(1.0, 1.1), pin=4.2, rail=2.5); F = (12.45, 17.1, 21.7, 26.35, 31.3); GB = ((28.6, 2.0, 25.6, 30.5),)
def pavilion(k):
    def front(a, b):      # a gabled bay at each end, three between
        a, b = np.array(a, float), np.array(b, float); c, d = a+(b-a)*.21, a+(b-a)*.79
        W(k, 'flank', a, c, 31.7, 26.35, G, 26, F[4:], gables=GB, **PB); W(k, 'flank', c, d, 26.35, 12.45, G, 26, F[:4], **PB); W(k, 'flank', d, b, 26.35, 31.7, G, 26, F[4:], gables=GB, **PB)
    front((-126.6, -33.3), (-102.7, -33.3)); front((-102.7, 31.5), (-126.7, 31.5))
    W(k, 'flank', (-102.7, -33.3), (-102.7, -23.6), 26.35, 17.1, G, 26, F[2:3], **PB); W(k, 'flank', (-102.7, 21.8), (-102.7, 31.5), 26.35, 17.1, G, 26, F[2:3], **PB)
    W(k, 'flank', (-126.7, 31.5), (-126.7, 6.6), 31.7, 9.6, G, 26, F, gables=GB, **PB); W(k, 'flank', (-126.7, -8.3), (-126.7, -33.3), 9.6, 31.7, G, 26, F, gables=GB, **PB)
    W(k, 'flank', (-126.7, 6.6), (-132.8, 6.6), 12.45, 17.1, G, 27.8, rail=2.5); W(k, 'flank', (-132.8, -8.3), (-126.7, -8.3), 12.45, 17.1, G, 27.8, rail=2.5)
    W(k, 'gable', (-132.8, 6.6), (-132.8, -8.3), 9.0, -9.0, G, 28.0, (8.4, -8.4), butt=(1.3, 1.2), pin=8.0, gables=((0, 7.0, 28.0, 40.2),))
    # roofs: a steep mansard over each half with corner turrets, a ridge behind the gable
    s0, s1 = (-126.2, -103.2) if k > 0 else (103.2, 126.2)
    for e0, e1 in ((-32.8, -9.0), (7.4, 31.0)): M.mansard(s0, s1, e0, e1, 25.0, 33.4, (3.6, 3.6))
    M.mansard(*sorted((-126.2*k, -114.4*k)), -9.6, 8.0, 25.0, 33.4, (3.6, 0)); M.gabled((-132.4*k, -.85), (-121*k, -.85), 7.0, 27.6, 39.4)
    for s in (-123.8, -105.6):
        for e in (-30.4, 28.6): turret(s*k, e, 2.9, 25.4, 1.45, 34.6, 44)


def turret(s, e, r0, y0, r1, y1, tip):
    """a steep red roof cut short, a green lantern and its needle"""
    M.mansard(s-r0, s+r0, e-r0, e+r0, y0, y1, (r0-r1, r0-r1), band=.0, rail=False); c = (s, e); h = tip-y1
    M.box(c, (1, 0), y1-.1, y1+h*.06, r1*2+.5, r1*2+.5, GREEN, PLAIN); M.railing([(s-r1, e-r1), (s+r1, e-r1), (s+r1, e+r1), (s-r1, e+r1)], y1+h*.06-.4)
    M.lathe(c, [(r1*.72, y1), (r1*.66, y1+h*.27), (r1*.86, y1+h*.29), (r1*.6, y1+h*.33), (.05, tip-.3)], 8, GREEN, PLAIN)
    for i in range(4): a = math.pi/4+i*math.pi/2; M.lathe((s+r1*math.cos(a)*1.25, e+r1*math.sin(a)*1.25), [(.14, y1), (.12, y1+h*.26), (.01, y1+h*.42)], 4, GREEN, PLAIN)


WB = dict(butt=(.62, .8), pin=3.6)
def river_wing(k):
    e = -23.6; B = (-91.75, -86.5, -81.35, -75.9, -69.75, -64.0, -58.75, -53.3)
    W(k, 'wing', (-102.7, e), (-97.2, e), -97.0, -91.75, G, 23.2, rail=1.5, **WB)
    W(k, 'wing', (-97.2, e), (-47.9, e), -97.0, -47.4, G, 23.2, (-96.95, *B), rail=1.5, gables=((-72.55, 2.6, 23.2, 29.6), (-50.05, 2.6, 23.2, 29.6)), **WB)
    W(k, 'wing', (-47.9, e), (-25.6, e), -97.0, -76.2, G, 23.2, (-96.95, *B[:3]), rail=1.5, **WB)


SB = dict(butt=(.6, .6), pin=3.4, rail=1.4)
def square_wing(k):
    e = 21.8; x = lambda a, b, n, m=1: rep(k, 'square', (b, e), (a, e), -77.25, -82.62, n, G, 23.3, (-82.55,), **SB)
    gab = lambda a, b: W(k, 'square', (b, e), (a, e), -70.5, -77.35, G, 23.3, (-77.2, -70.65), gables=((-73.6, 2.6, 23.0, 28.6),), **SB)
    x(-102.7, -77.0, 5); gab(-77.0, -69.0); x(-69.0, -54.6, 3); gab(-54.6, -46.5); x(-46.5, -36.0, 2)
    W(k, 'square', (-36, 26.4), (-36, 21.8), -77.25, -82.62, G, 23.3, **SB); W(k, 'square', (-32.2, 26.4), (-36, 26.4), -77.35, -81.2, G, 23.3, **SB)


BB = dict(butt=(.9, .9), pin=3.6, rail=2.3); BU = (17.6, 21.95, 26.15, 30.4)
def square_block(k):
    W(k, 'block', (-14.5, 75.1), (-38.7, 75.1), 15.9, 38.0, G, 25.4, (*BU, 37.5), **BB)
    rep(k, 'block', (-38.7, 75.1), (-38.7, 59.6), 17.6, 30.4, 1, G, 25.4, BU[1:3], **BB); W(k, 'block', (-38.7, 59.6), (-32.3, 59.6), 17.6, 21.95, G, 25.4, **BB)
    rep(k, 'block', (-32.3, 59.6), (-32.3, 26.4), 17.6, 26.15, 3, G, 25.4, BU[1:3], **BB)
    W(k, 'block', (-14.5, 80.6), (-14.5, 75.1), 21.95, 26.15, G, 25.4, **{**BB, 'pin': 0}); M.quad(*[(-14.5*k, e, h) for e, h in ((80.6, 25.4), (65.9, 25.4), (65.9, 28.8), (80.6, 28.8))])
    M.mansard(*sorted((-38.2*k, -14.6*k)), 60.2, 74.7, 24.6, 28.4, (1.6, 2.2)); M.mansard(*sorted((-38.4*k, -31.0*k)), 60.0, 74.8, 24.8, 32.6, (2.7, 3.4)); M.mansard(*sorted((-14.2*k, -8.4*k)), 66, 80.2, 28.6, 39.4, (1.9, 2.4))


both(pavilion); both(river_wing); both(square_wing); both(square_block)
P5 = tuple((u, 2.1, 28.9, 33.8) for u in (-10.1, -4.9, 0, 4.95, 10.15))
M.wall('portal', (14.4, 80.6), (-14.4, 80.6), 14.0, -14.0, G, 28.9, (-13.3, -7.9, -2.55, 2.55, 7.9, 13.3), butt=(.8, .7), pin=4.6, rail=1.3, gables=P5)
M.mansard(-9, 9, 66.5, 80.0, 28.6, 33.8, (.2, 2.2)); M.quad((-14.5, 65.9, 24), (14.5, 65.9, 24), (14.5, 65.9, 28.8), (-14.5, 65.9, 28.8)); M.gabled((0, 27), (0, 66), 8.5, 25.4, 33.0)
both(lambda k: M.quad(*[(8.5*k, e, h) for e, h in ((27, 20), (66, 20), (66, 25.4), (27, 25.4))]))
C7 = [(5.13*(i-3), 2.2, 27.7, 31.6) for i in range(7)]
M.wall('centre', (-17.6, -37.8), (17.6, -37.8), -17.9, 17.9, G, 27.8, [5.13*(i-2.5) for i in range(6)], butt=(.55, .5), pin=3.6, rail=2.2, gables=C7)
for i in range(7): M.gabled((5.05*(i-3), -37.4), (5.05*(i-3), -25), 2.3, 27.4, 31.6)


def white_tower(k):
    s0, s1, e0, e1 = -26.6, -17.4, -38.6, -29.2; c = (-22.0*k, -33.9); B = dict(butt=(1.15, 1.0), pin=0)
    for a, b in (((s0, e0), (s1, e0)), ((s0, e1), (s0, e0)), ((s1, e1), (s0, e1)), ((s1, e0), (s1, e1))): W(k, 'white', a, b, -27.2, -17.6, G, 28.2, (-26.5, -18.6), rail=2.4, **B)
    M.quad(*[(c[0]+x*4.7, c[1]+y*4.7, 26.2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], LEAD, PLAIN)
    W(k, 'wing', (-25.6, -29.2), (-25.6, -23.6), -97.0, -91.75, G, 23.3, rail=1.5)
    M.lathe(c, [(3.15, 26.2), (3.15, 37.3), (3.7, 37.9), (3.7, 39.4), (2.75, 39.4), (2.75, 43.1), (3.1, 43.6), (3.1, 44.9), (2.15, 44.9), (2.15, 50.2), (2.5, 50.6), (2.35, 53.2), (1.8, 53.4), (1.15, 59.5), (.25, 66.4)], 8, sheet=('spire', -22.2))
    M.lathe(c, [(.16, 66.2), (.34, 66.9), (.38, 67.8), (.2, 68.7), (.05, 69.2), (.03, 71)], 6, DARK, PLAIN)
    for i in range(4):
        a = math.pi/4+i*math.pi/2; x, y = math.cos(a), math.sin(a); at = lambda r: (c[0]+x*r*1.414, c[1]+y*r*1.414)
        M.box(at(4.0), (1, 0), 26, 32, .95, .95); M.spire(at(4.0), 32, .8, 6.2); M.spire(at(3.05), 38.0, .6, 5.0); M.spire(at(2.6), 43.6, .55, 5.4); M.spire(at(1.85), 50.2, .4, 4.4)
        M.bar((*at(4.0), 31), (*at(2.3), 34.5), .55, LIGHT, STONE)
        a = i*math.pi/2; M.spire((c[0]+2.05*math.cos(a), c[1]+2.05*math.sin(a)), 50.6, .35, 3.6)


both(white_tower)


# ------------------------------------------------------------ the two halls
def hall(k):
    s0, s1, e0, e1 = -75.3, -45.6, -15.0, 14.8; t = 6.3; H = (-69.1, -63.65, -58.2, -52.7); hb = dict(butt=(.6, .45), pin=2.6, rail=2.7, gables=((-66.2, 1.55, 35.6, 39.4), (-60.75, 1.55, 35.6, 39.4), (-55.35, 1.55, 35.6, 39.4)))
    for a, b in (((s0+t, e0+.6), (s1-t, e0+.6)), ((s1-.6, e0+t), (s1-.6, e1-t)), ((s1-t, e1-.6), (s0+t, e1-.6)), ((s0+.6, e1-t), (s0+.6, e0+t))): W(k, 'hall', a, b, H[0], H[3], 21, 35.8, H[1:3], **hb)
    for cs in (s0+t/2, s1-t/2):
        for ce in (e0+t/2, e1-t/2):
            r = t/2; K = [(cs-r, ce-r), (cs+r, ce-r), (cs+r, ce+r), (cs-r, ce+r)]
            for i in range(4): W(k, 'turret', K[i], K[(i+1) % 4], -74.8, -69.0, 21, 38.9, rail=2.2, gables=((-71.9, .95, 38.9, 42.8),))
            for x, y in K: M.spire((x*k, y), 36.4, .7, 5.6)
            turret(cs*k, ce, 2.7, 37.2, 1.15, 48.6, 61.5)
    M.mansard(*sorted((-74.2*k, -46.6*k)), -13.9, 13.7, 34.6, 45.6, (5.2, 5.2), band=1.3)
both(hall)


# ------------------------------------------------------------ small roofs, courts, flat roof
def roofs(k):
    for a, b, n in ((-102.7, -77.0, 5), (-69.6, -54.4, 3), (-46.6, -25.2, 4)):
        for e0, e1, m in ((-23.0, -10.8, n), (9.0, 21.2, n if a != -46.6 else 2)):
            b1 = b if not (a == -46.6 and e0 > 0) else -36.0
            for i in range(m):
                w = (b1-a)/m; t0, t1 = a+w*i+.35, a+w*(i+1)-.35; f0, f1 = e0, e1
                if t1 > -41.4: f0, f1 = (e0, -14.9) if e0 < 0 else (14.7, e1)      # no roof over the small courtyard
                M.tent(*sorted((t0*k, t1*k)), f0, f1, 22.8, 28.2, 1.4)
    for s in (-73.7, -50.6): M.gabled((s*k, -23.4), (s*k, -15), 3.3, 23.0, 29.6)
    for s in (-73.0, -50.6): M.gabled((s*k, 21.6), (s*k, 13), 3.3, 23.0, 29.2)
    M.mansard(*sorted((-81.2*k, -75.4*k)), -9.0, 7.6, 21.5, 27.6, (1.0, 3.6)); M.mansard(*sorted((-45.4*k, -17.5*k)), -6.2, 6.0, 21, 32.4, (4.6, 5.0))
    for i in range(6): M.tent(*sorted((-31.7*k, -20.6*k)), 26.6+i*5.55, 31.6+i*5.55, 24.9, 30.0, 1.4)
    c = (-33.1*k, 23.5); M.box(c, (1, 0), 20, 25.0, 5.4, 5.4); turret(*c, 2.6, 25.0, 1.1, 32.0, 40.0)
both(roofs)
import json
part = max(json.loads((atlas.ROOT/'tools/blender/parliament_parts.json').read_text()), key=lambda p: len(p['i'])); F = M.F
se = lambda r: [tuple((np.array(p)-F.o)@np.array((F.along, F.east)).T) for p in r]
M.flat(se(part['p']), [se(h) for h in part['i']], 23.0)
for h in part['i']:
    r = np.array(se(h)); r = r if np.sum(r[:, 0]*np.roll(r[:, 1], -1)-np.roll(r[:, 0], -1)*r[:, 1]) < 0 else r[::-1]
    for a, b in zip(r, np.roll(r, -1, 0)):
        n = max(round(np.hypot(*(b-a))/5.3), 1)
        for i in range(n): M.wall('square', a+(b-a)*i/n, a+(b-a)*(i+1)/n, -82.62, -77.25, G, 23.3, rail=1.4)

# ------------------------------------------------------------ drum, flying buttresses, dome, lantern
N = 16; R = 11.9
at = lambda r, t: (r*math.cos(2*math.pi*t/N), r*math.sin(2*math.pi*t/N))
for i in range(N):
    a, b = at(R, i+.5), at(R, i-.5); M.wall('drum', b, a, -2.35, 2.35, 21, 52.4, rail=4.0)
    p = at(12.45, i+.5); d = at(1, i+.5); M.box(p, d, 21, 44.5, 1.2, .85); M.box(p, d, 44.5, 51.8, .8, .6); M.spire(p, 51.8, .52, 5.2, d); u, v = at(14.6, i+.5), at(14.6, i-.5); M.quad((*u, 21), (*v, 21), (*v, 29.5), (*u, 29.5)); M.quad((*u, 29.5), (*v, 29.5), (*b, 32.6), (*a, 32.6), RED, ROOF)
    far = at(17.3, i+.5); M.box(far, d, 21, 38.0, 1.5, .95); M.spire(far, 37.8, .75, 5.9, d)
    pts = [(np.array(far)+(np.array(p)-far)*f, 35.0+9.2*math.sin(f*math.pi/2)) for f in np.linspace(0, 1, 9)]
    for (p0, h0), (p1, h1) in zip(pts, pts[1:]): M.quad(*[(*(q+np.array((d[1], -d[0]))*.32*s), h) for q, h, s in ((p0, h0, 1), (p1, h1, 1), (p1, h1, -1), (p0, h0, -1))]); [M.quad(*[(*(q+np.array((d[1], -d[0]))*.32*s), h) for q, h in ((p0, h0), (p1, h1), (p1, h1+1.3), (p0, h0+1.3))]) for s in (1, -1)]; M.quad(*[(*(q+np.array((d[1], -d[0]))*.32*s), h+1.3) for q, h, s in ((p0, h0, 1), (p1, h1, 1), (p1, h1, -1), (p0, h0, -1))])
D = [(11.75, 49.5), (11.75, 53), (11.45, 56), (10.75, 58.8), (9.9, 61), (8.6, 63.3), (7.1, 65.3), (5.5, 67), (3.9, 68.7), (2.7, 69.9)]
M.lathe((0, 0), [(R, 48.3), (11.7, 48.4)], N, LEAD, PLAIN, a0=math.pi/N); M.lathe((0, 0), D, N, RED, ROOF, a0=math.pi/N)
for i in range(N):
    for (r0, h0), (r1, h1) in zip(D, D[1:]): M.bar((*at(r0+.08, i+.5), h0), (*at(r1+.08, i+.5), h1), .52, DARK)
    c = at(6.35, i); d = at(1, i+4); o = np.array(at(1, i)); q = np.array(c)
    M.tri([(*(q+o*.35+np.array(d)*x), h) for x, h in ((-.55, 66.0), (.55, 66.0), (0, 67.5))], DARK, PLAIN); [M.tri([(*(q+o*.35+np.array(d)*x), h) for x, h in ((.55*z, 66.0), (0, 67.5))]+[(*(q-o*.9), 67.2)], DARK, PLAIN) for z in (1, -1)]; M.lathe(tuple(q+o*.35), [(.1, 67.2), (.02, 68.6)], 4, DARK, PLAIN)
M.lathe((0, 0), [(3.0, 69.6), (3.0, 70.0), (1.6, 70.4), (1.6, 71.6), (2.15, 72.2), (2.15, 73.5), (1.2, 73.5), (1.15, 76.8), (1.4, 77.1), (1.0, 77.8), (.5, 82), (.22, 85.4), (.1, 87.3), (.26, 87.6), (.05, 88), (.03, 93)], 8, DARK, PLAIN)
for i in range(8): a = math.pi/8+i*math.pi/4; p = (1.95*math.cos(a), 1.95*math.sin(a)); M.lathe(p, [(.12, 73), (.1, 75), (.01, 76.4)], 4, DARK, PLAIN); M.bar((*p, 74), (p[0]*.5, p[1]*.5, 76.6), .14, DARK)
M.save(atlas.ROOT/'tools/budapest/models/parliament.npz')

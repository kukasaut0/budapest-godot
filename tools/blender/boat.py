"""The boats on the Danube: a sightseeing boat of 32 m and a cargo barge of 72 m. Water at height 0, bow towards front +.
Blender -b --factory-startup -P tools/blender/boat.py"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import export as E


def quads(name, lines, mats, ends=()):
    """lines of points along the boat joined to a skin; mats: one per strip between two lines, ends: caps at these stations"""
    n = len(lines[0]); V = [p for l in lines for p in l]; F, M = [], []
    for i in range(len(lines)-1):
        for j in range(n-1): F.append((i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j)); M.append(mats[i])
    for j, m in ends: F.append(tuple(i*n+j for i in range(len(lines)))); M.append(m)
    o = E.mesh(name, V, F, M)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o


def hull(S, low, high, strake, deck, step=1.0):
    """S: stations [f, half width, bottom, deck height], stern first"""
    fs = []
    for a, b in zip(S, S[1:]):
        k = max(1, round((b[0]-a[0])/step)); fs += [tuple(a[i]+(b[i]-a[i])*t/k for i in range(4)) for t in range(k)]
    fs.append(tuple(S[-1]))
    def ring(f, w, b, d): return [(0, b), (w*.72, b+.10), (w*.92, -.15), (w*.975, .32), (w, d-.20), (w+.07, d-.18), (w+.07, d-.07), (w, d), (w, d+.12), (w-.08, d+.12), (w-.08, d)]
    R = [ring(*s) for s in fs]; out = []
    for side in (1, -1):
        lines = [[(side*R[i][k][0], fs[i][0], R[i][k][1]) for i in range(len(fs))] for k in range(len(R[0]))]
        out.append(quads('hull', lines, [low, low, low, high, strake, strake, strake, high, high, high]))
    out.append(quads('deck', [[(-(w-.08), f, d) for f, w, b, d in fs], [(w-.08, f, d) for f, w, b, d in fs]], [deck]))
    for s, m in ((fs[0], low), (fs[-1], high)):      # flat stern and stem
        p = ring(*s); V = [(x, s[0], h) for x, h in p]+[(-x, s[0], h) for x, h in p[::-1][:-1]]
        out.append(E.mesh('end', V, [tuple(range(len(V)))], [high]))
    return out


def railing(path, h, post=1.6, mat='steel'):
    """posts and two rails along points (x, f, deck height)"""
    out = []
    for a, b in zip(path, path[1:]):
        L = math.dist(a, b); k = max(1, round(L/post))
        for i in range(k+1):
            p = [a[j]+(b[j]-a[j])*i/k for j in range(3)]
            out.append(E.rod('post', p, (p[0], p[1], p[2]+h), .025, mat, 6))
        for d, r in ((h, .035), (h*.55, .018)): out.append(E.rod('rail', (a[0], a[1], a[2]+d), (b[0], b[1], b[2]+d), r, mat, 6))
    return out


def buoy(x, f, h, axis='x'):
    out = []; n = 14
    for i in range(n):
        a, b = 2*math.pi*i/n, 2*math.pi*(i+1)/n
        p = lambda t: (x, f+.3*math.cos(t), h+.3*math.sin(t)) if axis == 'x' else (x+.3*math.cos(t), f, h+.3*math.sin(t))
        out.append(E.rod('buoy', p(a), p(b), .07, 'white' if i % 4 == 0 else 'red', 8))
    return out


def walls(plan, h0, sill, head, h1, mat, post=1.35):
    """a house on the deck: plan = corners (x, f) round it, windows between posts"""
    out = []; n = len(plan)
    for i in range(n):
        (x, f), (u, g) = plan[i], plan[(i+1) % n]; L = math.hypot(u-x, g-f); k = max(1, round(L/post))
        for a, b, m in ((h0, sill, mat), (sill, head, 'glass'), (head, h1, mat)):
            out.append(E.mesh('wall', [(x, f, a), (u, g, a), (u, g, b), (x, f, b)], [(0, 1, 2, 3)], [m]))
        for j in range(k):
            t = j/k; p = (x+(u-x)*t, f+(g-f)*t)
            out.append(E.rod('post', (p[0], p[1], sill), (p[0], p[1], head), .06, mat, 6))
        for h in (sill, head): out.append(E.rod('frame', (x, f, h), (u, g, h), .04, mat, 6))
    # outward faces whatever the order of the corners
    area = sum(x*g-u*f for (x, f), (u, g) in zip(plan, plan[1:]+plan[:1]))
    for o in out:
        if o.name.startswith('wall') and area < 0: o.data.flip_normals()
    return out


def lid(plan, h, t, mat):
    n = len(plan); V = [(x, f, h) for x, f in plan]+[(x, f, h+t) for x, f in plan]
    F = [tuple(range(n))[::-1], tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    o = E.mesh('lid', V, F, [mat]*len(F))
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o


def grown(plan, by):
    return [(x+math.copysign(by, x), f+math.copysign(by, f+2.5)) for x, f in plan]


def boat():
    P = hull([(-16.0, 2.4, -.3, 1.65), (-12.5, 3.0, -.8, 1.60), (0, 3.15, -.8, 1.60), (8.0, 2.85, -.8, 1.70), (12.5, 1.85, -.55, 1.88), (15.2, .85, -.1, 2.02), (16.5, .10, .25, 2.12)], 'navy', 'snow', 'black', 'teak')
    saloon = [(-2.45, -12.8), (2.45, -12.8), (2.55, 5.6), (2.0, 7.8), (.9, 8.9), (-.9, 8.9), (-2.0, 7.8), (-2.55, 5.6)]
    P += walls(saloon, 1.62, 2.30, 3.62, 3.92, 'snow')
    P.append(lid(grown(saloon, .28), 3.92, .14, 'snow')); P.append(lid(grown(saloon, .30), 3.96, .05, 'navy'))
    # sun deck: rail, benches back to back with the stern, awning posts
    top = 4.06
    P += railing([(-2.7, 3.4, top), (-2.7, -13.0, top), (2.7, -13.0, top), (2.7, 3.4, top)], .98)
    for i in range(9):
        f = -11.6+i*1.45
        for x in (-1.45, 1.45):
            P += [E.box('seat', (x, f, top+.44), (1.9, .42, .07), 'teak'), E.box('back', (x, f-.24, top+.74), (1.9, .06, .42), 'teak')]
            for u in (-.8, .8): P.append(E.box('leg', (x+u, f-.05, top+.21), (.06, .36, .40), 'iron'))
    # wheelhouse with the name on the roof edge
    house = [(-1.3, 3.8), (1.3, 3.8), (1.3, 6.2), (.7, 6.9), (-.7, 6.9), (-1.3, 6.2)]
    P += walls(house, top, top+.85, top+1.75, top+1.95, 'snow', .9)
    P.append(lid(grown(house, .2), top+1.95, .12, 'navy'))
    P.append(E.rod('mast', (0, 4.6, top+2.0), (0, 4.3, top+3.9), .05, 'white', 8)); P.append(E.rod('yard', (-.6, 4.4, top+3.2), (.6, 4.4, top+3.2), .025, 'white', 6))
    for x, m in ((-.6, 'red'), (0, 'white'), (.6, 'green')): P.append(E.box('light', (x, 4.4, top+3.28), (.09, .09, .11), m, .02))
    P.append(E.box('radar', (0, 5.6, top+2.25), (1.1, .14, .10), 'white', .03)); P.append(E.rod('stem', (0, 5.6, top+2.05), (0, 5.6, top+2.22), .05, 'plate', 6))
    P += [E.box('funnel', (0, -12.0, top+.7), (.9, 1.3, 1.4), 'snow', .12), E.box('band', (0, -12.0, top+1.2), (.93, 1.33, .28), 'red', .06), E.box('cap', (0, -12.0, top+1.46), (.7, 1.1, .14), 'black', .04)]
    # bow and stern
    P += railing([(-2.9, 8.2, 1.82), (-1.85, 12.5, 2.0), (-.85, 15.2, 2.14), (0, 16.3, 2.22), (.85, 15.2, 2.14), (1.85, 12.5, 2.0), (2.9, 8.2, 1.82)], .9, 1.2)
    P += railing([(-3.0, -12.9, 1.72), (-2.35, -15.85, 1.77), (2.35, -15.85, 1.77), (3.0, -12.9, 1.72)], .9, 1.1)
    P.append(E.rod('staff', (0, -15.8, 1.7), (0, -16.5, 3.9), .03, 'plate', 6))
    for k, m in enumerate(('red', 'white', 'green')): P.append(E.box('flag', (0, -16.8, 3.70-k*.20), (.02, .8, .20), m))
    P.append(E.box('winch', (0, 13.6, 2.2), (.7, .5, .4), 'iron', .08))
    for x in (-1.2, 1.2): P.append(E.rod('bollard', (x, 11.8, 1.85), (x, 11.8, 2.25), .11, 'iron', 8))
    for x in (-2.62, 2.62):
        for f in (-9.0, -3.0, 3.0): P += buoy(x, f, 2.05)
    for x, turn in ((-3.19, -1), (3.19, 1)):
        P.append(E.text('PANORÁMA', (x+(.03 if x > 0 else -.03), 1.0, 1.05), .55, 'navy', turn))
    return P


def barge():
    P = hull([(-35.0, 4.6, -.5, 2.45), (-30.0, 5.4, -1.2, 2.3), (26.0, 5.4, -1.2, 2.3), (32.0, 4.4, -.8, 2.6), (35.0, 2.6, -.1, 2.9), (36.2, .9, .3, 3.05)], 'antifoul', 'tar', 'rust', 'slate', 2.0)
    for i in range(5):      # hatch covers: low gable roofs on coamings
        f = 21.0-i*10.2; m = 'sage' if i % 2 else 'rust'
        P.append(E.box('coaming', (0, f, 2.65), (9.0, 9.6, .75), 'tar', .04))
        V = [(x, f+g, h) for g in (-4.75, 4.75) for x, h in ((-4.6, 3.0), (-4.6, 3.14), (0, 3.55), (4.6, 3.14), (4.6, 3.0))]
        P.append(E.mesh('hatch', V, [(0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8), (0, 4, 3, 2, 1), (5, 6, 7, 8, 9)], [m]*6))
        for k in range(6):
            g = f-4.3+k*1.72
            for a, b in (((-4.6, g, 3.16), (0, g, 3.57)), ((0, g, 3.57), (4.6, g, 3.16))): P.append(E.rod('rib', a, b, .06, m, 4))
    for side in (-1, 1):
        x = side*5.15
        for f in (-28.0, -18.0, -6.0, 6.0, 18.0, 27.0):
            for g in (-.25, .25): P.append(E.rod('bollard', (x, f+g, 2.3), (x, f+g, 2.78), .12, 'black', 8))
        for k in range(13): P.append(E.rod('fender', (side*5.52, -28.0+k*4.4, 1.7), (side*5.52, -28.0+k*4.4, .9), .22, 'rubber', 8))
    house = [(-3.9, -33.2), (3.9, -33.2), (3.9, -26.4), (-3.9, -26.4)]
    P += walls(house, 2.35, 3.55, 4.45, 5.05, 'chalky', 1.7)
    P.append(lid(grown2(house, .3), 5.05, .14, 'chalky'))
    P += railing([(-4.1, -26.2, 5.19), (-4.1, -33.4, 5.19), (4.1, -33.4, 5.19), (4.1, -26.2, 5.19), (-4.1, -26.2, 5.19)], 1.0, 1.4, 'white')
    wheel = [(-2.3, -30.2), (2.3, -30.2), (2.3, -27.6), (1.3, -26.8), (-1.3, -26.8), (-2.3, -27.6)]
    P += walls(wheel, 5.19, 6.25, 7.35, 7.6, 'chalky', 1.15)
    P.append(lid([(x*1.15, -28.5+(f+28.5)*1.2) for x, f in wheel], 7.6, .14, 'slate'))
    P.append(E.rod('mast', (0, -28.8, 7.7), (0, -29.2, 10.4), .08, 'white', 8)); P.append(E.rod('yard', (-1.0, -29.0, 9.2), (1.0, -29.0, 9.2), .04, 'white', 6))
    for x, m in ((-1.0, 'red'), (0, 'white'), (1.0, 'green')): P.append(E.box('light', (x, -29.0, 9.34), (.14, .14, .18), m, .03))
    P.append(E.rod('pipe', (2.8, -32.2, 5.1), (2.8, -32.2, 6.6), .35, 'black', 10))
    P += buoy(-3.99, -29.5, 3.2)+buoy(3.99, -29.5, 3.2)
    for k, m in enumerate(('red', 'white', 'green')): P.append(E.box('flag', (0, -35.9, 4.6-k*.28), (.02, 1.2, .28), m))
    P.append(E.rod('staff', (0, -34.6, 2.4), (0, -35.3, 4.9), .05, 'plate', 6))
    P += railing([(-4.45, 31.8, 2.72), (-2.55, 34.9, 3.02), (0, 36.0, 3.16), (2.55, 34.9, 3.02), (4.45, 31.8, 2.72)], 1.0, 1.4, 'white')
    P += [E.box('windlass', (0, 31.0, 2.95), (2.2, 1.0, .8), 'iron', .12), E.rod('drum', (-1.4, 31.0, 3.15), (1.4, 31.0, 3.15), .32, 'black', 10)]
    for side in (-1, 1):
        x = side*3.55
        P += [E.rod('shank', (x, 33.2, 2.4), (x, 33.45, 1.1), .10, 'black', 6), E.rod('fluke', (x-.5*side, 33.45, 1.35), (x, 33.5, 1.05), .09, 'black', 6), E.rod('fluke', (x, 33.5, 1.05), (x+.45*side, 33.3, 1.45), .09, 'black', 6)]
        P.append(E.text('VÁGHAJÓ 7', (side*5.50, -20.0, 1.55), .75, 'white', side))
    return P


def grown2(plan, by):
    cx = sum(x for x, f in plan)/len(plan); cf = sum(f for x, f in plan)/len(plan)
    return [(x+math.copysign(by, x-cx), f+math.copysign(by, f-cf)) for x, f in plan]


if __name__ == '__main__':
    made = {}
    for n, make in (('boat', boat), ('barge', barge)):
        E.clear(); made[n] = E.corners(make())
    E.save(made)

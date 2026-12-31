"""District XII (Hegyvidék): the Elizabeth Lookout on János-hegy, the chairlift with both stations, the church of the Sacred Heart in Városmajor with its bell tower and the small church beside it,
Hotel Novotel and the Congress Centre, MOM Park, the terminus of the old horse tram in Zugliget, St John the Baptist on Apor Vilmos tér, the main building of the art university. Everything lies in the core.
Mapped: all outlines, the heights of the four steps of the lookout, the 18 m of the church and the 55 m of its bell tower, the 20 m of MOM Park, line and masts of the chairlift. From free photographs, only looked at: the forms and colours.
Guessed: every other height, how the church in Városmajor is divided inside its outline, the arcade between the two churches, on which side of the lookout its stair is, the spacing of the chairs
(from the mapped 500 passengers an hour and 12 minutes), the walls of MOM Park bay by bay, the back of all of them."""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from kit import Front, Kit, GLASS, DARK, PALE, STONE, WHITE, GOLD, IRON
from outerpest import area, disc, frame, steps
LOOKOUT, BIGCHURCH, BELLS, SMALLCHURCH, NOVOTEL, CONGRESS, PODIUM, MOM, HORSETRAM, BAPTIST, MASTER, LOWER, UPPER = 270298735, 250716920, 375364524, 250716921, 170168546, 184081690, 1441843120, 197546072, 249898140, 250588130, 241787154, 741762142, 179310817
STEPS = {1562627686: 7.8, 1562627689: 15.4, 1562627688: 19.6, 1562627687: 22.4}      # the lookout: floor of each terrace; the mapped heights are those of the parapets
PLAIN = {BIGCHURCH, BELLS, SMALLCHURCH, NOVOTEL, CONGRESS, PODIUM, MOM, HORSETRAM, BAPTIST, MASTER, LOWER, UPPER, *STEPS}      # monuments.py leaves the fronts of these alone
FRONT = {BIGCHURCH: ((-2525.3, -943.3), (-2543.7, -929.2)), SMALLCHURCH: ((-2498.4, -951.3), (-2506.1, -945.)), CONGRESS: ((-2467.6, 1031.), (-2503.9, 994.3)), HORSETRAM: ((-5626.5, -2153.2), (-5594., -2178.7)),
         BAPTIST: ((-3201.6, 760.8), (-3204.3, 773.9)), MASTER: ((-4885.3, -2162.9), (-4942.3, -2188.5)), LOWER: ((-6061.1, -2121.6), (-6062.6, -2137.)), UPPER: ((-7094.1, -2050.6), (-7093., -2034.1))}
HILL = Point(-7197.6, -2306.5)
LIME, ROUGH, TRAV, JOINT, SLATE, TILE, GREEN, PANE, BURGUNDY = (.74, .71, .64), (.66, .58, .46), (.77, .73, .65), (.60, .57, .50), (.28, .30, .34), (.42, .29, .24), (.33, .47, .36), (.17, .24, .29), (.30, .10, .13)
BEIGE, GROOVE, CORE, CREAM, REDBRICK, OCHRE, CEMENT = (.74, .66, .49), (.55, .48, .35), (.58, .42, .29), (.86, .80, .62), (.64, .45, .40), (.80, .70, .53), (.52, .53, .52)


def pieces(g, least=2.): return [q for q in (shapely.geometry.polygon.orient(q, 1) for q in shapely.get_parts(g) if q.geom_type == 'Polygon') if q.area > least]
def novotel(P):      # four wings round a taller core
    c = shapely.box(-2383.1, 997.9, -2367.2, 1012.85); return P.intersection(c), P.difference(c.buffer(.05, join_style='mitre'))
def sacred(f):      # u0, u1, e0, e1, height: towers beside the great window, what lies between them, nave, three chapels a side, choir
    return [(3.2, 9.9, -10.8, -3.6, 18.), (13.5, 20.3, -10.8, -3.6, 18.), (9.9, 13.5, -10.8, -4.8, 15.2), (6.6, 16.6, -3.6, -1., 6.2), (3.2, 20.5, -34.8, -10.8, 14.6), *((1.6, 21.9, a, b, 12.) for a, b in ((-18.6, -14.2), (-26.4, -22.4), (-34.6, -30.))), (4., 19.6, -40.2, -34.8, 17.8), (0., 23.2, -9.9, 0., 4.4)]
APSE = ((7.2, -40.2), (7.6, -42.4), (9.4, -44.2), (13.8, -44.2), (15.6, -42.4), (16., -40.2))
def cells(f, P, boxes):      # cuts an outline into parts: the first box wins
    done = Polygon()
    for u0, u1, e0, e1, h in boxes: q = area(f, u0, u1, e0, e1); yield P.intersection(q).difference(done), h; done = done.union(q.buffer(.04, join_style='mitre'))
    yield P.difference(done), None


# ---------------------------------------------------------------- on the map
def prepare(final):
    out = []
    for it in final:
        i, t, P = it['id'], it['t'], it['g']; bare = {k: v for k, v in t.items() if k not in ('building:levels', 'height', 'roof:height', 'roof:levels', 'roof:shape', 'roof:angle', 'building:material')}
        put = lambda g, **q: [out.append({**it, 'g': s, 't': {**bare, **{k.replace('_', ':'): str(v) for k, v in q.items()}}}) for s in pieces(g)]
        if i in STEPS: put(P, height=STEPS[i], roof_shape='flat', building_colour='#bdb5a3', roof_colour='#a8a294')
        elif i == BIGCHURCH:
            f = frame(*FRONT[i]); W = dict(roof_shape='flat', building_colour='#c4baa6', roof_colour='#77756f'); g = Polygon([f(u, 0, e)[::2] for u, e in APSE]); put(g, height=14.2, **W); P = P.union(area(f, 3.4, 20.3, -40.2, -9.)).difference(g.buffer(.04))
            for q, h in cells(f, P, sacred(f)): put(q, height=h or 4.2, **W)
        elif i == BELLS: put(P, height=43.6, roof_shape='flat', building_colour='#c3b897', roof_colour='#77756f')
        elif i == SMALLCHURCH:
            f = frame(*FRONT[i]); W = dict(roof_colour='#6d4c3f', building_colour='#a49c8c')
            for q, h in cells(f, P, [(0, 9.95, -18.6, .1, 12.6), (-8.4, -3.4, -7.2, -2.2, 12.2), (-9.4, 0, -7.6, .3, 3.9), (-4., 0, -18.9, -7.6, 3.9), (-.5, 5.7, .1, 1.9, 3.)]):
                if h == 12.6: put(q, height=12.6, roof_height=8.2, roof_shape='gabled', **W)
                else: put(q, height=h or 4.2, roof_shape='flat', **W)
        elif i == NOVOTEL: a, b = novotel(P); put(a, height=60., building_levels=19, roof_shape='flat', building_colour='#966a40', roof_colour='#8d8b86'); put(b, height=53., building_levels=17, roof_shape='flat', building_colour='#bda87e', roof_colour='#8d8b86')
        elif i == PODIUM: put(P, height=8.4, building_levels=2, roof_shape='flat', building_colour='#bda87e', roof_colour='#6f8a4e')
        elif i == CONGRESS: put(P, height=11.6, building_levels=2, roof_shape='flat', building_colour='#cfc6b4', roof_colour='#98958d')
        elif i == MOM: put(P, height=t.get('height', 20), building_levels=4, roof_shape='flat', building_colour='#a79d8b', roof_colour='#8f9190')
        elif i == HORSETRAM: put(P, height=5.8, roof_shape='flat', building_colour='#a8655a', roof_colour='#4c5058')
        elif i == BAPTIST:
            f = frame(*FRONT[i]); W = dict(building_colour='#c49c62', roof_colour='#9a4f38'); T = area(f, 2.7, 10.7, -5.4, .7); put(T, height=24.5, roof_shape='flat', **W); put(P.difference(T.buffer(.05)).intersection(area(f, -9, 30, -60, .1)), height=12.6, roof_height=5., roof_shape='gabled', **W)
        elif i == MASTER:
            f = frame(*FRONT[i]); A = area(f, 4., 19., .1, 5); W = dict(building_colour='#dcdad2', roof_colour='#6b5a4d'); q = P.difference(A); long = q.intersection(area(f, -2, 64, -15.2, .2)); put(long, height=15.8, roof_height=4.2, roof_shape='hipped', **W); put(q.difference(long.buffer(.05)), height=15.2, roof_height=4., roof_shape='gabled', **W)
        elif i == LOWER:
            f = frame(*FRONT[i]); W = dict(roof_shape='flat', building_colour='#8a7a60', roof_colour='#8f9672'); m = area(f, 6., 11.5, -13., -8.5); put(m, height=10.2, **{**W, 'building_colour': '#c9b57c'}); hall = area(f, -.3, f.L+.3, -20, 1).difference(m.buffer(.05)); put(P.intersection(hall), height=4.7, **W); put(P.difference(hall.union(m).buffer(.05)), height=3.3, **W)
        elif i == UPPER: put(P, height=6.4, roof_shape='flat', building_colour='#8b9aa0', roof_colour='#8d8f8e')
        else: out.append(it)
    final[:] = out


def clear(g): f = frame(*FRONT[BIGCHURCH]); return shapely.union_all([area(f, -3, 27, -46, 12), area(frame(*FRONT[CONGRESS]), 8, 44, 0, 14), area(frame(*FRONT[MASTER]), 3, 20, 0, 22), HILL.buffer(16), area(frame(*FRONT[LOWER]), 0, 15, 0, 14), area(frame(*FRONT[BAPTIST]), 0, 13, 0, 12), area(frame(*FRONT[HORSETRAM]), -1, 43, 0, 5)])
def build(g):
    k = Kit(g); n0 = len(k.sink.v)
    for part in (lookout, lift, lower, upper, bigchurch, bells, smallchurch, hotel, congress, mompark, horsetram, baptist, master): part(k)
    print('XII: tris', (len(k.sink.v)-n0)//3)
def around(x, z, a, R, y): o = (math.cos(a), math.sin(a)); return Front((x+o[0]*R, z+o[1]*R), (-o[1], o[0]), 0, y, o)      # the place on a round wall that looks towards a; u = 0 in its middle


# ---------------------------------------------------------------- the lookout of 1910: four round steps, each smaller, with parapets, corbels and little obelisks
def lookout(k):
    base = k.one(1562627686)[1]
    if base is None: return
    for i in STEPS: [k.blank(r) for _, r in k.at[i]]
    x, z, y = HILL.x, HILL.y, base['y']; door = math.radians(125); PIN = 2*math.pi
    k.turned(x, z, y, [(9.05, -1.), (8.95, 4.2), (8.85, 4.2), (8.75, 7.2), (9.05, 7.4), (9.05, 7.8), (8.8, 7.85), (0, 7.9)], ROUGH, 40); k.turned(x, z, y, [(9.05, 3.95), (9.15, 4.05), (9.05, 4.2)], LIME, 40)
    def parapet(R, y0, y1, n, hole):      # a wall with round holes
        k.turned(x, z, y, [(R, y0), (R, y1-.12), (R+.12, y1-.12), (R+.12, y1), (R-.42, y1), (R-.42, y1-.12), (R-.3, y1-.12), (R-.3, y0)], LIME, 40)
        for j in range(n): f = around(x, z, j*PIN/n, R, y); disc(k, f, 0, (y0+y1)/2, hole, .05, (.30, .29, .27), 10); disc(k, around(x, z, j*PIN/n+math.pi, -(R-.3), y), 0, (y0+y1)/2, hole, .05, (.30, .29, .27), 10)
    parapet(8.95, 7.8, 9., 48, .19)
    for j in range(8):
        a = (j+.5)*PIN/8; f = around(x, z, a, 8.85, y); k.box(f, -.75, .75, -1, 6.6, 0, .5, ROUGH); k.box(f, -.7, .7, 6.6, 9.2, 0, .42, LIME); k.squared(f, 0, 9.2, -.1, [(.62, 0), (.62, .25), (.34, .5), (.34, 1.), (.45, 1.1), (.05, 2.4)], LIME); p = f(0, 11.5, -.1); k.turned(p[0], p[2], p[1], [(.05, 0), (.17, .14), (.05, .34)], LIME, 6)
        a = j*PIN/8; f = around(x, z, a, 8.82, y)
        if abs((a-door+math.pi) % PIN-math.pi) < .3: continue
        for u in (-1.05, 0, 1.05): k.arch(f, u, 4.75, .72, 2., GLASS, LIME, .16); k.window(f, u, 1.5, .62, 1.1, DARK, LIME, .14)
    f = around(x, z, math.pi/2+math.pi/8*.5, 8.85, y); k.arch(f, 0, 3.2, 1.7, 3.3, (.28, .17, .11), LIME, .55)
    for j in range(14): k.box(f, 1.2+j*.42, 1.2+(j+1)*.42+.02, -1, 3.2-j*.24, 0, 2.2, ROUGH)
    k.box(f, -1.6, 1.2, -1, 3.2, 0, 2.2, ROUGH); k.beam(f(1.2, 4., 2.2), f(7., .8, 2.2), .3, .75, LIME); k.box(f, -1.6, 1.2, 3.2, 4.2, 2.05, 2.35, LIME)
    k.turned(x, z, y, [(4.3, 7.8), (4.3, 8.3), (4.12, 8.4), (4.12, 13.4)], LIME, 32); k.turned(x, z, y, [(4.12, 13.4), (4.12, 14.7), (4.85, 14.75), (4.85, 15.4)], LIME, 32); k.turned(x, z, y, [(4.9, 15.3), (0, 15.45)], (.66, .63, .57), 32); parapet(4.85, 15.4, 16.95, 24, .22)
    for j in range(24):      # corbels and little arches that carry the gallery
        a = (j+.5)*PIN/24; f = around(x, z, a, 4.12, y); k.box(f, -.17, .17, 13.5, 14.75, 0, .72, LIME); k.box(f, -.15, .15, 12.9, 13.5, 0, .4, LIME); g = around(x, z, a+PIN/48, 4.75, y); k.arch(g, 0, 13.6, .82, 1.1, (.24, .23, .21), LIME, 0)
    for j in range(8):
        f = around(x, z, (j+.5)*PIN/8, 4.12, y); k.box(f, -.5, .5, 8.3, 12.9, 0, .18, LIME)
        for v, u in ((9.3, 1.55), (11.6, 1.55)): j % 2 or k.panel(f, u-.16, u+.16, v, v+.9, .1, DARK)
    f = around(x, z, 0, 4.12, y); k.arch(f, 0, 8.3, 1.1, 2.4, DARK, LIME, .25)
    k.turned(x, z, y, [(2.95, 15.4), (2.95, 18.9), (3.35, 19.3), (3.35, 19.6)], LIME, 28); k.turned(x, z, y, [(3.4, 19.55), (0, 19.65)], (.66, .63, .57), 28); parapet(3.35, 19.6, 20.95, 18, .17)
    for j in range(10): f = around(x, z, j*PIN/10, 2.95, y); k.arch(f, 0, 15.9, 1.15, 1.9, DARK, LIME, .2); disc(k, around(x, z, (j+.5)*PIN/10, 2.95, y), 0, 18.3, .24, .06, DARK, 10)
    k.turned(x, z, y, [(1.3, 19.6), (1.3, 22.2), (1.6, 22.4), (1.6, 22.75), (0, 22.8)], LIME, 16)
    for j in range(8): f = around(x, z, j*PIN/8, 1.6, y); k.box(f, -.3, .3, 22.7, 23.5, -.3, 0, LIME, True)
    for a, col in ((math.radians(60), ((.72, .16, .14), WHITE, (.20, .42, .24))), (math.radians(215), ((.80, .82, .85),)*3)):
        f = around(x, z, a, 3.35, y); k.beam(f(0, 19.6, 0), f(0, 25.4, 0), .07, .07, WHITE); [k.quad(f(.05, 24.3+i*.33, 0), f(1.5, 24.2+i*.33, .2), f(1.5, 24.53+i*.33, .2), f(.05, 24.63+i*.33, 0), c) for i, c in enumerate(col[::-1])]


# ---------------------------------------------------------------- the chairlift of 1970: green masts like a T, double chairs under bent arms
def lift(k):
    L = k.g['L']
    if len(L) < 4: return
    ground = k.ground; n = len(L); tops = [ground(*p)+(8.6 if 0 < i < n-1 else 4.2) for i, p in enumerate(L)]; total = 0.; gap = 1040/720*3600/250      # 250 double chairs an hour at 1.44 m/s
    for i, (p, yt) in enumerate(zip(L, tops)):
        q, r = L[min(i+1, n-1)], L[max(i-1, 0)]; d = np.array((q[0]-r[0], q[1]-r[1])); d /= np.hypot(*d); o = np.array((-d[1], d[0])); at = lambda s, v, e=0.: (p[0]+o[0]*s+d[0]*e, yt+v, p[1]+o[1]*s+d[1]*e); g0 = ground(*p)-1
        if 0 < i < n-1:
            for s in (-.24, .24): k.beam((p[0]+o[0]*s, g0, p[1]+o[1]*s), at(s, -.2), .16, .42, GREEN, (float(d[0]), 0., float(d[1])))
            for v in np.arange(g0+1.6, yt-.5, .62): k.beam((p[0]-o[0]*.2, v, p[1]-o[1]*.2), (p[0]+o[0]*.2, v, p[1]+o[1]*.2), .12, .3, GREEN, (float(d[0]), 0., float(d[1])))
            for m in (-1, 1): k.beam(at(0, -.15), at(m*2.3, 0), .3, .34, GREEN); k.beam(at(m*.2, -.9), at(m*1.3, -.2), .18, .2, GREEN); [k.beam(at(m*2.1, .22, e-.35), at(m*2.1, .22, e+.35), .1, .24, IRON) for e in (-.5, .5)]
            k.beam(at(0, 0), at(0, 1.9), .12, .12, GREEN); k.beam(at(-.6, 1.9), at(.6, 1.9), .16, .16, GREEN)
        if i == n-1: continue
        span = math.dist(p, q); w = np.array((q[0]-p[0], q[1]-p[1]))/span; across = np.array((-w[1], w[0])); m = max(int(span/12), 2)
        cable = lambda f, s: (p[0]+w[0]*span*f+across[0]*s*2.1, yt+.36+(tops[i+1]-yt)*f-1.3*4*f*(1-f)*min(span/90, 1), p[1]+w[1]*span*f+across[1]*s*2.1)
        for s in (-1, 1): [k.beam(cable(j/m, s), cable((j+1)/m, s), .05, .05, IRON) for j in range(m)]
        s0 = (-total) % gap
        while s0 < span:
            if 6 < s0 < span-3 or 0 < i < n-2:
                for s in (-1, 1): chair(k, cable(s0/span, s), across*s, w*s)
            s0 += gap
        total += span
def chair(k, c, o, d):      # hangs from the cable at c; o points away from the line
    p = lambda u, v, e: (c[0]+d[0]*u+o[0]*e, c[1]+v, c[2]+d[1]*u+o[1]*e); up = (float(d[0]), 0., float(d[1]))
    k.beam(p(0, .05, 0), p(0, -.3, .45), .07, .07, CEMENT); k.beam(p(0, -.3, .45), p(-.1, -1.5, .5), .07, .07, CEMENT); k.beam(p(-.1, -1.5, .5), p(-.12, -1.6, 0), .07, .07, CEMENT)
    for e in (-.56, .56): k.beam(p(-.12, -1.6, e), p(-.2, -2.5, e), .05, .05, CEMENT); k.beam(p(-.2, -2.5, e), p(.36, -2.5, e), .05, .05, CEMENT)
    k.beam(p(-.12, -1.6, -.56), p(-.12, -1.6, .56), .06, .06, CEMENT); k.beam(p(.1, -2.48, -.54), p(.1, -2.48, .54), .48, .06, (.13, .15, .15), up); k.beam(p(-.2, -2.14, -.54), p(-.2, -2.14, .54), .05, .5, (.13, .15, .15), up)


# ---------------------------------------------------------------- its two stations
def lower(k):
    if LOWER not in k.at: return
    f = frame(*FRONT[LOWER]); Q = k.at[LOWER]; f.y = min(r['y'] for _, r in Q); T = max(Q, key=lambda q: q[1]['h']); M = (.70, .77, .72)
    for P, r in Q:
        k.blank(r); y, h = r['y'], r['h']
        if r is T[1]: k.slab(P.buffer(.2).difference(P.buffer(-.2)), y+h-.15, y+h+.15, CEMENT); continue
        k.slab(P.buffer(.9, join_style='mitre').difference(P.buffer(-.3)), y+h-.55, y+h+.5, (.86, .86, .83)); inner = P.contains(Point(f(f.L/2, 0, -3)[::2]))
        for s in k.sides(Polygon(P.exterior), y, 3.):
            if inner and s.o @ f.o > .9: k.panel(s, .8, s.L-.8, .1, h-.6, .08, (.07, .08, .08)); [k.box(s, u-.2, u+.2, 0, h-.5, 0, .35, WHITE) for u in (.8, s.L*.33, s.L*.67, s.L-.8)]; continue
            n = max(round(s.L/2.4), 1); [k.window(s, (j+.5)*s.L/n, 1.1, 1.7, h-2.3, trim=WHITE, t=.08) for j in range(n)]; k.box(s, 0, s.L, 0, .9, 0, .12, (.55, .47, .38))
    p = f(14.4, 0, -6.); k.box(Front((p[0], p[2]), f.d, 1., f.y, f.o), 0, 1.3, 0, 12.4, -1.3, 0, M, True); k.beam(f(1., 5.2, -.2), f(1., 9., -.2), .1, .1, GREEN)
    c = f(f.L/2, 0, 6.); k.box(Front((c[0], c[2]), f.d, 1, f.y, f.o), -.24, .24, 0, 5.4, -.3, .3, GREEN, True); k.beam(f(f.L/2-2.6, 5.2, 6.), f(f.L/2+2.6, 5.2, 6.), .34, .4, GREEN); k.beam(f(f.L/2, 5.2, 6.), f(f.L/2, 8.6, 6.), .14, .14, GREEN); k.beam(f(f.L/2-.8, 8.6, 6.), f(f.L/2+.8, 8.6, 6.), .2, .2, GREEN)
def upper(k):
    for P, r in k.at.get(UPPER, []):
        k.blank(r); y, h = r['y'], r['h']; k.slab(P.buffer(1.3, join_style='mitre').difference(P.buffer(-.3)), y+h-.35, y+h+.75, (.84, .84, .81)); f = frame(*FRONT[UPPER], y)
        k.slab(P.buffer(1.2, join_style='mitre').difference(P.buffer(-.1)), y+h-4.25, y+h-3.65, (.84, .84, .81))
        for s in k.sides(P, y, 3.):
            k.box(s, 0, s.L, 0, h-4.2, 0, .2, (.62, .57, .48))
            if s.o @ f.o > .9 and s.L > 10: k.panel(s, 1., s.L-1., h-3.6, h-.4, .1, (.07, .08, .08)); [k.box(s, u-.15, u+.15, h-3.6, h-.3, 0, .3, WHITE) for u in np.linspace(1., s.L-1., 4)]; continue
            n = max(round(s.L/1.6), 1); [k.panel(s, j*s.L/n+.06, (j+1)*s.L/n-.06, h-2.7, h-.55, .1, PANE if j % 4 < 3 else (.50, .60, .64)) for j in range(n)]; [k.box(s, j*s.L/n-.05, j*s.L/n+.05, h-3.6, h-.3, 0, .16, WHITE) for j in range(n+1)]


# ---------------------------------------------------------------- the church of the Sacred Heart, 1933: plain blocks clad in pale stone, a strip of glass between two towers, a round choir of glass
def bigchurch(k):
    if BIGCHURCH not in k.at: return
    f = frame(*FRONT[BIGCHURCH]); f.y = min(r['y'] for _, r in k.at[BIGCHURCH]); C = 11.7; EDGE = (.36, .35, .33)
    for P, r in k.at[BIGCHURCH]:
        k.blank(r); y, h = r['y'], r['h']; top = y+h; k.walls(P, y, top-.02, TRAV, .05); k.slab(P.buffer(.22, join_style='mitre').difference(P.buffer(-.25)), top-.16, top+.12, EDGE)
        for s in k.sides(P, y, 1.2, .1): [k.panel(s, 0, s.L, v, v+.035, .065, JOINT) for v in np.arange(top-y-1.2, .8, -1.25)]
    for u0, u1 in ((10., 13.4),): k.panel(f, u0, u1, 6.3, 14.6, -4.7, PANE); k.arch(f, C, 12.9, u1-u0, 1.9, PANE, TRAV, 0, -4.66); [k.box(f, u-.05, u+.05, 6.3, 14.5, -4.7, -4.55, IRON) for u in (10.85, 11.7, 12.55)]; [k.box(f, u0, u1, v-.05, v+.05, -4.7, -4.52, IRON) for v in np.arange(7.7, 14.4, 1.35)]
    F = k.moved(f, -1.); k.arch(F, C, .8, 5.6, 4.7, (.12, .10, .08), TRAV, .55, .08, 16); [k.box(F, C+m*1.2-.95, C+m*1.2+.95, .8, 3.7, 0, .12, (.33, .21, .14)) for m in (-1, 1)]; steps(k, f, C-4.4, C+4.4, 0, .8, 2.2, -.9, STONE, 5)
    for m in (-1, 1):      # angels in relief on both sides of the arch
        u = C+m*3.9; k.figure(*(lambda p: (p[0], p[2], p[1]))(F(u-m*.3, 4.1, .1)), 1.6, tuple(F.o), LIME, n=6); k.quad(F(u-m*.3, 5.2, .18), F(u+m*1., 5.9, .14), F(u+m*1.1, 5.1, .14), F(u-m*.2, 4.7, .18), LIME)
    p = F(C, 6.2, -.3); k.cross(p[0], p[2], p[1], 2.6, F.d, IRON)
    N = Front(f(0, 0, 0)[::2], -f.o, 9.9, f.y, -f.d)      # the wall beside the porch, with a stone lattice before its window
    k.panel(N, 3., 7.8, 2.1, 3.6, .1, DARK); [k.box(N, 3.+j*.4-.05, 3.+j*.4+.05, 2.1+(.75 if j % 2 else 0), 3.6-(0 if j % 2 else .5), .08, .2, TRAV) for j in range(13)]; [k.box(N, 3., 7.8, 2.1+v-.05, 2.1+v+.05, .08, .2, TRAV) for v in (0, .5, 1., 1.5)]
    for (a, b), (c, d) in zip(APSE, APSE[1:]):      # the choir: five strips of glass
        A, B = f(a, 0, b), f(c, 0, d); s = frame(B[::2], A[::2], f.y); s = s if s.o @ -f.o > -.2 else frame(A[::2], B[::2], f.y); k.panel(s, .22, s.L-.22, 3.3, 13.5, .14, PANE); [k.box(s, u-.22, u+.22, 2.9, 14.2, 0, .42, TRAV) for u in (.0, s.L)]; [k.box(s, .2, s.L-.2, v-.04, v+.04, .12, .2, IRON) for v in np.arange(4.5, 13.4, 1.15)]; disc(k, s, s.L/2, 1.6, .5, .12, DARK, 12)
    B = Front(f(19.6, 0, -40.2)[::2], -f.d, 15.6, f.y, -f.o)
    for a, b in ((.7, 4.2), (11.4, 14.9)):      # stone lattices high up on both sides of the choir
        for i in range(3): k.panel(B, a, b, 14.7+i*.95, 15.3+i*.95, .1, DARK); [k.beam(B(a+(b-a)*j/8, 14.7+i*.95+(.6 if j % 2 else 0), .14), B(a+(b-a)*(j+1)/8, 14.7+i*.95+(0 if j % 2 else .6), .14), .09, .09, TRAV) for j in range(8)]
    ground = k.ground; a, b = np.array(f(-.1, 0, -5.2)[::2]), np.array((-2516.8, -958.9)); s = Front(a, (b-a)/np.hypot(*(b-a)), float(np.hypot(*(b-a))), 0); s.y = ground(*((a+b)/2))-.1; k.arcade(s, .4, s.L-.4, 5, 0, 2., 3.7, -.25, .25, .75, (.70, .64, .53)); k.box(s, 0, s.L, 3.7, 3.95, -.45, .45, (.60, .56, .48), True)


# ---------------------------------------------------------------- its bell tower: a plain shaft, on top a cage of concrete that narrows in steps
def bells(k):
    if BELLS not in k.at: return
    P, r = k.one(BELLS); k.blank(r); y, H = r['y'], r['h']; S = [s for s in k.sides(P, y, 5., .6)]; c = P.minimum_rotated_rectangle.centroid; f = S[0]; h = 3.42; f = Front((c.x, c.y), f.d, 0, y+H, f.o); BODY = (.76, .72, .60); k.walls(P, y, y+H, BODY, .05); k.slab(P.buffer(.12, join_style='mitre'), y+H-.1, y+H+.2, CEMENT)
    for i, s in enumerate(S):
        [k.panel(s, 1.7, 2.1, v, v+1., .1, DARK) for v in np.arange(6., H-2, 4.7)]
        if i == 0:      # a tall cross between windows
            m = s.L/2; k.box(s, m-.2, m+.2, 5., 14.5, .05, .4, IRON); k.box(s, m-1.5, m+1.5, 12., 12.4, .05, .4, IRON); [k.panel(s, m+q-.45, m+q+.45, v, v+1.5, .09, DARK) for q in (-1.1, 1.1) for v in (5., 7.6, 10., 13.)]
    def cage(half, y0, y1, bays):
        for s in k.faces(f, 0, y0, 0, half):
            for j in range(bays+1): u = -half+.26+(2*half-.52)*j/bays; k.box(s, u-.26, u+.26, 0, y1-y0, -.52, 0, CEMENT, True)
            k.box(s, -half, half, y1-y0-.5, y1-y0, -.52, .04, CEMENT, True); k.beam(s(-half, 1., -.2), s(half, 1., -.2), .05, .05, IRON)
        k.squared(f, 0, y1-.35, 0, [(half-.3, 0), (0, .02)], CEMENT)
    cage(h, .2, 5., 3); cage(h-.45, 5., 8.4, 3); cage(1.35, 8.4, 11.4, 1); x, z = c.x, c.y; k.cross(x, z, y+H+11.4, 3.4, f.d, IRON)
    for u in (-1.9, 0, 1.9): p = f(u, 1.2, 0); k.turned(p[0], p[2], p[1], [(.95, 0), (.72, .25), (.55, .9), (.3, 1.25), (0, 1.35)], (.36, .28, .16), 12); k.beam(f(u, 2.5, 0), f(u, 5., 0), .12, .12, IRON)


# ---------------------------------------------------------------- the small church of 1925: rough stone under steep tiles, an open belfry with a pointed roof
def smallchurch(k):
    if SMALLCHURCH not in k.at: return
    f = frame(*FRONT[SMALLCHURCH]); Q = k.at[SMALLCHURCH]; f.y = min(r['y'] for _, r in Q); RUBBLE, EDGE = (.57, .53, .46), (.68, .65, .58); wood = (.30, .20, .13)
    for P, r in Q:
        k.blank(r); y, h = r['y'], r['h']; k.walls(P, y, y+h-.03, RUBBLE, .06)
        for s in k.sides(P, y, 3.):
            m = s(s.L/2, 0, .5); low = h < 5
            if any(q is not P and q.dwithin(Point(m[0], m[2]), .3) for q, _ in Q) or h > 9: continue
            n = max(round(s.L/3.2), 1); [k.arch(s, (j+.5)*s.L/n, 1.5, .8, 1.6, GLASS, EDGE, .22) for j in range(n)]
    F = k.moved(f, .16); C = 4.97; k.gable(F, C, 4.4, 9.95, 8.3, (.76, .73, .66), -1., .3, TILE); k.panel(F, 0, 9.95, 3.2, 4.45, .08, (.76, .73, .66)); k.arch(F, C, 4.9, 2.6, 1.9, GLASS, EDGE, .3, bars=3); k.figure(*(lambda p: (p[0], p[2], p[1]))(F(C, 8., .1)), 1.8, tuple(F.o), EDGE, n=6)
    k.quad(f(-.4, 4.6, .1), f(6.4, 4.6, .1), f(6.4, 2.9, 3.4), f(-.4, 2.9, 3.4), TILE); [k.pillar(f, u, 0, 2.9, .28, 3., EDGE) for u in (0, 3., 6.)]; k.box(f, 1.6, 4.4, .3, 2.7, 1.9, 2.05, wood); steps(k, f, 1.2, 4.8, 0, .3, 4., 3., STONE, 2)
    A = area(f, -9.4, 0, -7.6, .3); c = f(-5.9, 12.2, -4.7); half = 2.55
    for s in k.faces(f, -5.9, 0, -4.7, half):
        k.box(s, -half, half, 8.9, 12.25, -.1, .06, RUBBLE); [k.panel(s, u-.55, u+.55, 9.6, 11.8, .1, DARK) for u in (-1.35, 0, 1.35)]; [k.box(s, u-.12, u+.12, 9.6, 11.8, 0, .2, EDGE) for u in (-2., -.68, .68, 2.)]; k.panel(s, -.25, .25, 5.6, 6.6, .1, DARK)
    k.squared(f, -5.9, 12.2, -4.7, [(half+.55, -.3), (half+.55, 0), (half-.35, 1.5), (.05, 10.2)], TILE); k.cross(c[0], c[2], c[1]+10., 1.4, f.d, IRON)
    p = f(-1.9, 0, -.7); k.turned(p[0], p[2], f.y, [(1.35, -.5), (1.35, 6.4)], RUBBLE, 14); k.turned(p[0], p[2], f.y, [(1.6, 6.3), (.05, 9.2)], TILE, 14)      # the stair
    p = f(2.8, 0, -18.5); k.turned(p[0], p[2], f.y, [(3.9, 4.1), (.1, 9.4)], TILE, 16)
    k.quad(f(0, 5.4, -8), f(0, 5.4, -18.8), f(-4.3, 3.8, -18.8), f(-4.3, 3.8, -8), TILE); k.quad(f(-9.7, 3.8, .6), f(0, 3.8, .6), f(0, 5.4, -2.2), f(-8., 5.4, -2.2), TILE)


# ---------------------------------------------------------------- the hotel of 1982 and the hall beside it, 1985: sand-coloured panels, mirrored glass, a row of high arches towards the park
def hotel(k):
    for P, r in k.at.get(NOVOTEL, []):
        k.blank(r); y, H = r['y'], r['h']; core = H > 56; col = CORE if core else BEIGE; k.walls(P, y, y+H-.02, col, .05); k.slab(P.buffer(.12, join_style='mitre').difference(P.buffer(-.4)), y+H-.1, y+H+.7, col); FH = 2.86; n = 15; low = H-n*FH-.9
        for s in k.sides(P, y, 3.):
            wide = not core and s.L > 13.; m = max(round(s.L/(1.5 if wide else 3.4)), 1); w = s.L/m
            [k.panel(s, 0, s.L, v-.04, v+.04, .07, tuple(q*.76 for q in col)) for v in np.arange(low, H, FH*(1 if wide else 2))]; [k.panel(s, j*w-.035, j*w+.035, low, H, .07, tuple(q*.76 for q in col)) for j in range(m+1)]
            if not wide: continue
            for j in range(m):
                if j % 4 in (1, 2): [k.box(s, j*w+.16, (j+1)*w-.16, low+i*FH+.3, low+(i+1)*FH-.3, .05, .16, tuple(q*1.04 for q in col)) for i in range(n)]
                else: [k.panel(s, j*w+.12, (j+1)*w-.12, low+i*FH+.55, low+(i+1)*FH-.35, .09, (.34, .46, .56) if (i*7+j*3) % 5 else (.62, .68, .70)) for i in range(n)]
        if core: c = P.centroid; [k.beam((c.x+u, y+H, c.y+v), (c.x+u, y+H+5+w, c.y+v), .12, .12, WHITE) for u, v, w in ((-5, 3, 0), (-3, 4, 1.5), (3, 4, .5), (5, -3, 1))]
    for P, r in k.at.get(PODIUM, []):
        k.blank(r); y, H = r['y'], r['h']; k.slab(P.buffer(.5, join_style='mitre').difference(P.buffer(-.6)), y+H-1.5, y+H+.5, BEIGE)
        for s in k.sides(Polygon(P.exterior), y, 2.6):
            n = max(round(s.L/3.), 1); w = s.L/n; k.panel(s, 0, s.L, .5, H-1.4, .1, (.37, .43, .46)); k.box(s, 0, s.L, 0, .6, 0, .2, BURGUNDY); [k.box(s, j*w-.06, j*w+.06, 0, H-1.4, 0, .22, BURGUNDY) for j in range(n+1)]; [k.box(s, 0, s.L, v-.05, v+.05, 0, .2, BURGUNDY) for v in (2.4, 4.6)]
        g = P.buffer(-1.5); [k.slab(q, y+H+.1, y+H+.55, (.27, .40, .17)) for q in pieces(P.buffer(-.7).difference(P.buffer(-2.6)))]      # bushes along the edge of the roof


def congress(k):
    if CONGRESS not in k.at: return
    P, r = k.one(CONGRESS); [k.blank(q) for _, q in k.at[CONGRESS]]; y, H = r['y'], r['h']; f = frame(*FRONT[CONGRESS], y); WALL = (.79, .75, .67); k.walls(P, y, y+H-.02, WALL, .05); k.slab(P.buffer(.25, join_style='mitre').difference(P.buffer(-.5)), y+H-.25, y+H+.5, (.70, .66, .58))
    for s in k.sides(P, y, 4.):
        if s.o @ f.o > .97: continue
        n = max(round(s.L/3.6), 1); [k.panel(s, j*s.L/n-.03, j*s.L/n+.03, 0, H-.3, .07, JOINT) for j in range(1, n)]; [k.panel(s, 0, s.L, v, v+.05, .07, JOINT) for v in (3.8, 7.6)]
    f.y = k.ground(*f(f.L/2, 0, 3)[::2])-.1; H = y+H-f.y; N = 8; w = f.L/N; F = k.moved(f, .05); up = min(9.6, H-1.7)      # the pavement before the arches lies higher than the back of the hall
    for j in range(N):
        u = (j+.5)*w; k.arch(F, u, .5, 5.2, up-.5, (.12, .10, .10), (.72, .68, .60), .22, sill=False, bars=3); k.box(F, j*w-.45, j*w+.45, 0, up-2.6, 0, .35, WALL)
        for v in (4.4, 7.2): k.box(F, u-2.6, u+2.6, v-.08, v+.08, .05, .28, BURGUNDY)
        if 1 < j < 6: [k.panel(F, u+q-.95, u+q+.95, 1.4, 3.9, .22, (.09, .06, .06)) for q in (-1.05, 1.05)]; k.box(F, u-2.3, u+2.3, 3.9, 4.3, 0, .9, BURGUNDY); [k.box(F, u+q-.07, u+q+.07, 1.4, 3.9, .1, .36, BURGUNDY) for q in (-2.1, 0, 2.1)]
        else: k.box(F, u-2.6, u+2.6, 0, 1.6, .05, .3, (.72, .56, .38))
    a, b = 1.6*w, 6.4*w; steps(k, f, a, b, 0, 1.4, 5.2, 1.5, STONE, 8); k.box(f, a, b, 0, 1.4, 0, 1.6, STONE); T = (.40, .47, .47)      # stairs, and over them a roof of glass on steel, hung from the wall
    k.quad(f(a, 6.5, .3), f(b, 6.5, .3), f(b, 7.1, 5.6), f(a, 7.1, 5.6), (.56, .66, .67)); k.beam(f(a, 7.1, 5.6), f(b, 7.1, 5.6), .22, .3, T); k.beam(f(a, 6.5, .4), f(b, 6.5, .4), .18, .25, T)
    for u in np.linspace(a, b, 9): k.beam(f(u, 6.45, .3), f(u, 7.05, 5.6), .12, .2, T); k.beam(f(u, 7.1, 5.), f(u, H-.8, .2), .05, .05, WHITE)
    for u in (a+.3, b-.3): p = f(u, 0, 5.); k.turned(p[0], p[2], y, [(.16, 0), (.16, 7.)], T, 10)
    for u in np.linspace(a+2.4, b-2.4, 5): k.beam(f(u, 2.3, 1.6), f(u, .9, 5.2), .06, .06, WHITE); [k.beam(f(u, h0, e), f(u, h0+.9, e), .05, .05, WHITE) for h0, e in ((1.4, 1.7), (.7, 3.4), (.1, 5.1))]


# ---------------------------------------------------------------- MOM Park, 2001: pale stone with small deep windows, between them bays of dark glass
def mompark(k):
    for P, r in k.at.get(MOM, []):
        k.blank(r); y, H = r['y'], r['h']; WALL, BAND = (.66, .61, .53), (.30, .26, .22); k.walls(P, y, y+H-.03, WALL, .05); k.slab(P.buffer(.5, join_style='mitre').difference(P.buffer(-.5)), y+H-1.1, y+H+.5, BAND); storeys = 5; h = (H-1.2)/storeys
        for s in k.sides(Polygon(P.exterior), y, 4.):
            [k.panel(s, 0, s.L, v, v+.035, .06, (.55, .50, .43)) for v in np.arange(1., H-1.2, 1.)]; n = max(round(s.L/8.4), 1); w = s.L/n
            for j in range(n):
                a = j*w
                if n > 1 and j % 3 == 1:
                    k.panel(s, a+.3, a+w-.3, .4, H-1.2, .09, (.12, .16, .19)); [k.box(s, a+.3, a+w-.3, q*h-.35, q*h+.35, .05, .2, (.17, .20, .22)) for q in range(1, storeys)]; [k.box(s, a+.3+(w-.6)*i/4-.05, a+.3+(w-.6)*i/4+.05, .4, H-1.2, .05, .24, BAND) for i in range(5)]
                    continue
                for q in range(storeys):
                    if q == 0: k.panel(s, a+.8, a+w-.8, .3, h-.7, .1, (.10, .13, .15)); [k.box(s, a+.8+(w-1.6)*i/3-.06, a+.8+(w-1.6)*i/3+.06, .3, h-.7, .05, .2, BAND) for i in range(4)]; continue
                    [k.window(s, a+w*(i+.5)/4, q*h+.9, 1.05, h-1.7, (.13, .17, .20), (.36, .32, .27), .07) for i in range(4) if s.L > 6 or i in (1, 2)]


# ---------------------------------------------------------------- the terminus of the horse tram, 1868: red brick under slate, gables full of carved boards, a hall with latticed posts
def horsetram(k):
    if HORSETRAM not in k.at: return
    f = frame(*FRONT[HORSETRAM]); P, r = k.one(HORSETRAM); [k.blank(q) for _, q in k.at[HORSETRAM]]; H = 5.8; f.y = r['y']+r['h']-H; D = -10.2      # it stands on a slope: counted from the top
    k.walls(P, r['y'], f.y+H, REDBRICK, .04); k.box(f, 12.4, 30.4, -3., .02, 0, 1.6, STONE)
    for s in k.sides(P, f.y, 3.): k.box(s, 0, s.L, -3., .9, 0, .16, STONE); k.box(s, 0, s.L, 3.95, 4.2, 0, .12, CREAM)
    def lace(s, u, y0, w, h, e):      # the carved boards of a gable
        k.gable(s, u, y0, w-.8, h-.4, REDBRICK, e-1.2, e-.9)
        for m in (-1, 1):
            a, b = np.array((u+m*(w/2+.35), y0-.35)), np.array((u, y0+h+.25)); k.beam(s(*a, e), s(*b, e), .12, .55, CREAM, (float(s.o[0]), 0., float(s.o[1]))); q = lambda t, v: s(*(a+(b-a)*t+np.array((0., -v))), e-.05)
            for t in np.arange(.06, .95, .09): k.tri(q(t, .25), q(t+.08, .25), q(t+.04, .75), CREAM)
        v = y0+h*.42; half = w/2*(1-.42); k.box(s, u-half, u+half, v-.12, v+.12, e-.14, e+.02, CREAM); k.box(s, u-.13, u+.13, v, y0+h+1.3, e-.14, e+.06, CREAM); R = half*.62; [k.beam(s(u+R*math.cos(a), v+R*math.sin(a), e-.06), s(u+R*math.cos(a+.4), v+R*math.sin(a+.4), e-.06), .1, .22, CREAM, (float(s.o[0]), 0., float(s.o[1]))) for a in np.arange(0, 3., .4)]
        for m in (-1, 1): [k.beam(s(u+m*half*i/5, v, e-.06), s(u+m*half*(i-1)/5, v+h*.58*(1-i/5)+.05, e-.06), .08, .1, CREAM) for i in range(1, 5)]
        k.arch(s, u, y0+.2, 1.3, 1.9, GLASS, CREAM, .2, e-.86); [k.beam(s(u+m*(w/2-.3), y0-1.5, .1), s(u+m*(w/2-.3), y0-.2, e-.1), .18, .18, CREAM) for m in (-1, 1)]
    for u0, u1, h in ((0, 12.4, 5.6), (30.2, 41.3, 4.6)):      # the two houses at the ends
        m = (u0+u1)/2; k.saddle(f, u0-.5, u1+.5, D-.6, 1.2, H-.05, h, SLATE, 'e', REDBRICK); lace(f, m, H, u1-u0, h, 1.2); [k.arch(f, m+q, 1.3, 1.15, 2.6, GLASS, CREAM, .22, .1, bars=1) for q in (-3.1, 0, 3.1)]
    S = Front(f(0, 0, 0)[::2], f.o*-1, 10.2, f.y, -f.d); k.saddle(f, -1.1, 6.2, D+.6, -.6, H-.05, 4.6, SLATE, 'u'); lace(S, 5.1, H, 9., 4.6, 1.1); k.arch(S, 5.1, .9, 1.5, 2.9, (.32, .22, .15), CREAM, .22, .1); [k.arch(S, q, 1.3, 1.1, 2.4, GLASS, CREAM, .2, .1, bars=1) for q in (2.2, 8.)]
    k.saddle(f, 12., 30.6, D-.4, 1.7, 5.5, 3.5, SLATE); k.panel(f, 12.6, 30., .9, 5.2, .12, (.12, .15, .16)); m = 21.3; k.saddle(f, m-2.6, m+2.6, -4., 1.8, 5.5, 2.4, SLATE, 'e', CREAM); lace(f, m, 5.5, 4.6, 2.3, 1.85)
    for j in range(9):      # posts with lattice between them, under the eaves
        u = 12.8+j*2.12; k.box(f, u-.12, u+.12, 0, 5.4, 1.2, 1.44, CREAM, True)
        if j == 8: continue
        k.box(f, u, u+2.12, 5.1, 5.35, 1.25, 1.4, CREAM, True); k.box(f, u, u+2.12, 3.9, 4., 1.28, 1.38, CREAM, True); [k.beam(f(u+.12+.31*i, 3.95, 1.33), f(u+.12+.31*(i+m2), 5.15, 1.33), .05, .06, CREAM) for i in range(1, 6) for m2 in (-1, 1)]; [k.beam(f(u+(0 if q < 0 else 2.12), 3.1, 1.33), f(u+(.8 if q < 0 else 1.32), 3.95, 1.33), .1, .1, CREAM) for q in (-1, 1)]
    p = f(8.6, 0, -6.); k.box(Front((p[0], p[2]), f.d, 1, f.y, f.o), -.45, .45, 8., 12.9, -.45, .45, (.60, .32, .24), True)


# ---------------------------------------------------------------- St John the Baptist, 1934: ochre plaster, a broad tower over the way in with four slits, corners of rough stone
def baptist(k):
    if BAPTIST not in k.at: return
    f = frame(*FRONT[BAPTIST]); Q = k.at[BAPTIST]; f.y = min(r['y'] for _, r in Q); T = max(Q, key=lambda q: q[1]['h']); H = T[1]['y']+T[1]['h']-f.y; C, W2 = 6.7, 4.; RUB = (.62, .55, .45)
    for P, r in Q:
        k.blank(r); y, h = r['y'], r['h']; k.walls(P, y, y+h-.03, OCHRE, .05)
        if r is T[1]: continue
        for s in k.sides(P, y, 4.):
            k.box(s, 0, s.L, 0, 1.1, 0, .16, RUB); k.box(s, 0, s.L, h-.35, h-.05, 0, .4, (.50, .30, .22))
            if s.o @ f.o > .9: continue
            n = max(round(s.L/4.4), 1); [k.arch(s, (j+.5)*s.L/n, 3.4, 1., 3., GLASS, OCHRE, .12) for j in range(n)]; [k.box(s, j*s.L/n-.4, j*s.L/n+.4, 0, 4.6, 0, .9, RUB) for j in range(1, n)]
    F = Front(f(C, 0, .75)[::2], f.d, 0, f.y, f.o); N = k.moved(f, .06); k.gable(N, C, 7.6, 13.4, 5.2, OCHRE, -.4, .1, (.30, .33, .30))
    for m in (-1, 1): u = C+m*7.; [k.box(f, *sorted((u-m*1.4, u+m*(1.5-i*.17))), i*.8, (i+1)*.8, -.9, .3, RUB, True) for i in range(8)]; disc(k, N, C+m*5.2, 6.6, .4, .1, GLASS, 12)
    for u in (-2.25, -.75, .75, 2.25): k.panel(F, u-.16, u+.16, 8.2, 18.6, .06, DARK); [k.box(F, u-.16, u+.16, v, v+.05, .06, .12, (.55, .56, .54)) for v in np.arange(11.2, 18.5, .32)]
    for a in np.arange(24)*math.pi/12: [k.beam(F(R*math.cos(a), 21.2+R*math.sin(a), .12), F(R*math.cos(a+.27), 21.2+R*math.sin(a+.27), .12), .07, .07, IRON) for R in (1.45, 1.02)]; k.beam(F(1.02*math.cos(a), 21.2+1.02*math.sin(a), .12), F(1.45*math.cos(a), 21.2+1.45*math.sin(a), .12), .05, .05, IRON)
    P = T[0]; k.slab(P.buffer(.55, join_style='mitre'), f.y+H-.05, f.y+H+.25, (.27, .29, .28)); k.squared(f, C, H+.25, -2.35, [(4.4, 0), (.1, 1.1)], TILE); p = f(C, H+1.1, -.4); k.cross(p[0], p[2], p[1]-.6, 2.4, f.d, IRON)
    for s in k.faces(f, C, 0, -2.35, W2, 3.05): s.o @ f.o < .9 and [k.panel(s, u-.3, u+.3, 17.6, 21., .1, DARK) for u in (-1.2, 0, 1.2)]
    p = F(0, 7.4, .15); k.figure(p[0], p[2], p[1]+1.6, 4.2, tuple(F.o), (.60, .47, .30), n=6)
    k.box(f, C-4.9, C+4.9, 5.3, 5.75, .5, 4., (.36, .38, .36), True); [k.box(f, C+m*4.1-.55, C+m*4.1+.55, 0, 5.3, 2.5, 3.6, RUB, True) for m in (-1, 1)]; k.panel(F, -2.9, 2.9, .3, 5.1, .08, (.78, .72, .58)); [k.panel(F, q-1.15, q+1.15, .3, 3.7, .12, (.16, .10, .08)) for q in (-1.4, 1.4)]; steps(k, f, C-4.4, C+4.4, 0, .3, 4.6, 3.8, STONE, 2)


# ---------------------------------------------------------------- the art university's main building, 1954: white walls, a portico of four columns on three arches
def master(k):
    if MASTER not in k.at: return
    f = frame(*FRONT[MASTER]); Q = k.at[MASTER]; W = (.87, .86, .82); P, r = max(Q, key=lambda q: q[0].area); f.y = r['y']; H = r['h']; u0, u1 = 4.6, 18.5; C = (u0+u1)/2; hd = (u1-u0)/2; g = Front(f(0, 0, 0)[::2], f.d, f.L, k.ground(*f(C, 0, 6)[::2])-.2, f.o); top = f.y+H-g.y
    for p, q in Q:
        k.blank(q); y, h = q['y'], q['h']
        for s in k.sides(p, y, 3.):
            m = s(s.L/2, 0, .5); n = max(round(s.L/3.1), 1)
            if any(a is not p and a.dwithin(Point(m[0], m[2]), .3) for a, _ in Q): continue
            k.box(s, 0, s.L, 0, .9, 0, .14, STONE); k.box(s, 0, s.L, h-.4, h, 0, .45, W); [k.window(s, (j+.5)*s.L/n, 1.3+i*(h-.5)/3, 1.25, 1.95, trim=W, t=.12) for j in range(n) for i in range(3)]
    e = 2.85; k.arcade(g, u0, u1, 3, 0, 2.6, 4.7, e-.7, e, 1.5, W); [k.box(g, u-.35, u+.35, 0, 4.7, 0, e, W, True) for u in (u0+.35, u1-.35)]; k.box(g, u0-.25, u1+.25, 4.7, 5., 0, e+.25, STONE); k.panel(g, u0+.6, u1-.6, .1, 4.6, .12, (.70, .68, .63)); [k.arch(g, C+q*4.63, .1, 2., 3.6, (.20, .16, .12), W, .2, .14) for q in (-1, 0, 1)]
    for j in range(4): u = u0+.8+(u1-u0-1.6)*j/3; k.pillar(g, u, 5., top-6.3, .52, e-.75, W, 14)
    [k.beam(g(a, 6., e-.4), g(b, 6., e-.4), .06, .08, IRON) for a, b in ((u0+1.4, C-2.6), (C-1.6, C+1.6), (C+2.6, u1-1.4))]; k.box(g, u0-.1, u1+.1, top-1.3, top, 0, e+.1, W); k.box(g, u0-.5, u1+.5, top, top+.35, 0, e+.5, W); k.gable(g, C, top+.35, 2*hd+1, 3.1, W, e-.2, e+.05, W); k.saddle(g, u0-.6, u1+.6, -5.5, e+.6, top+.35, 3.4, (.42, .35, .30), 'e'); k.box(g, u0, u1, 4.9, 5.02, 0, e, (.6, .58, .54))
    [k.window(g, C+q*4.2, v, 1.4, 2.4, trim=W, t=.15) for q in (-1, 0, 1) for v in (5.4, 9.2)]; steps(k, g, C-4.2, C+4.2, -1.6, 0, 12., e+.4, STONE, 9)

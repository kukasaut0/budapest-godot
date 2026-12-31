"""Districts XXII and XXIII: the Száraz-Rudnyánszky palace in Nagytétény and its church, in Budafok Törley's castle and mausoleum, the town hall, St Leopold, the Reformed and the Lutheran church and the quarry walls with cellar doors, the church of Baross Gábor-telep, in Soroksár Our Lady and the blue tower of Our Lady of Fatima. Only outer blocks: +2+8, +4+6, +3+6, +2+7, +7+7, +7+8.
Mapped: all outlines, the heights of the Reformed and Lutheran churches' parts and the course of the quarry walls (3 m high where the map says so).
From free photographs, only looked at: forms, colours, order of windows, domes and spires; heights measured on them against the mapped widths.
Guessed: the backs, the height of most quarry walls (from the lie of the land), every cellar door, the size of the palace's cobbled court."""
import json, math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.strtree import STRtree
from kit import Front, Kit, DARK, STONE, WHITE, GOLD, IRON
from outerpest import area, disc, frame, steps
from obuda import prism, stones
from rozsadomb import pieces, tall
from southpest import body, clock, eight, louvres, open_side, top
from eastpest import portal, shaft
from figures import man
PAL, TOR, MAU, THB, BLE, NTK, BGT, SOR, FAT = 2719059, 140010575, 140009033, 36916822, 155791258, 218432823, 306983979, 287855164, 327452802
YARDS = {893271132, 557919927, 557919928}
PLAIN = {PAL, TOR, MAU, THB, BLE, NTK, BGT, SOR, FAT}
FRONT = {PAL: ((-5092.2, 11867.4), (-5078.7, 11886.3)), TOR: ((-1515., 7534.2), (-1513.4, 7545.5)), MAU: ((-1733.3, 7356.3), (-1735.4, 7353.9)), THB: ((-1113.2, 7921.7), (-1061.5, 7912.3)), BLE: ((-1398.5, 7611.3), (-1396.6, 7626.5)), NTK: ((-5300.2, 11638.2), (-5302.6, 11632.7)),
         BGT: ((-4257.1, 10193.9), (-4261.3, 10187.7)), SOR: ((4663.3, 10927.5), (4658.5, 10904.6)), FAT: ((5789.1, 8978.), (5799.3, 8972.2))}
REAR = ((-5108.7, 11920.5), (-5131.6, 11886.3)); NORTH = ((-1537.9, 7493.1), (-1534.5, 7517.2))      # back of the palace; east front of the castle's northern half
PANE, SLATE, SHUT = (.15, .18, .21), (.22, .23, .25), (.13, .20, .15)


# ---------------------------------------------------------------- on the map
def prepare(final):
    out = []
    for it in final:
        i, t, P = it['id'], it['t'], it['g']
        if i in YARDS: it['t'] = {**t, 'building': 'public', 'height': '8.4', 'roof:height': '3.4', 'roof:shape': 'gabled', 'building:colour': '#cfae72', 'roof:colour': '#665c56'}
        if i not in FRONT: out.append(it); continue
        f = frame(*FRONT[i]); bare = {k: v for k, v in t.items() if not k.startswith(('building:l', 'height', 'roof:', 'building:m', 'building:c'))}; left = P
        def put(a, wall, roof=0, shape='flat', kind='church', **q):
            nonlocal left
            g = left.intersection(a) if a is not None else left; left = left.difference(a.buffer(.03)) if a is not None else Polygon()
            for s in pieces(g): out.append({**it, 'g': s, 'part': False, 't': {**bare, 'building': kind, 'height': str(wall+roof), 'roof:height': str(roof), 'roof:shape': shape, **{k.replace('_', ':'): v for k, v in q.items()}}})
        if i == PAL:
            W = dict(kind='public', building_colour='#cfa95c', roof_colour='#5c534d'); r = frame(*REAR); put(area(r, -.1, 8.5, -8.5, .1), 9.6, **W); put(area(r, r.L-8.5, r.L+.1, -8.5, .1), 9.6, **W); put(area(f, 5.1, 17.85, -7, 4.5), 9.8, 5.4, 'hipped', **W); put(area(f, -1.5, 24.6, -13.4, .1), 7.6, 4.8, 'gabled', **W)
            put(area(r, 8.4, r.L-8.4, -14, .1), 7.4, 4.4, 'gabled', **{**W, 'roof_colour': '#9a5a44'}); put(None, 7.6, 5.6, 'gabled', **W)
        elif i == TOR:
            W = dict(kind='public', building_colour='#d6cdb0', roof_colour='#6f6f6c'); n = frame(*NORTH); put(area(f, -.2, 11.7, -11.5, .2), 14.4, 9.2, 'pyramidal', **W); put(area(n, -.2, 9.4, -9.6, .2), 13.2, 9.4, 'pyramidal', **{**W, 'roof_colour': '#7c8388'}); put(area(n, -12, .5, -30, -15), 14.6, **W); put(area(n, 13., 24.4, -9, .2), 12.2, 5., 'pyramidal', **W); put(None, 12.2, **W)
        elif i == MAU: put(None, 6.2, kind='chapel', building_colour='#d9d5ca')
        elif i == THB: W = dict(kind='public', building_colour='#cdb67c', roof_colour='#96543f'); put(area(f, 15.6, 37.15, -20.5, -3.8), 11.2, 5.8, 'hipped', **W); put(area(f, 12.5, 39.8, -20.5, -6.9), 8.4, 5., 'gabled', **W); put(None, 7.9, 6.4, 'hipped', **W)
        elif i == BLE: W = dict(building_colour='#d8bf85', roof_colour='#8a4c38'); put(area(f, 4.6, 10.7, -6., .2), 27.5, **W); put(area(f, -.2, 15.5, -14.7, .2), 12.4, 6.2, 'gabled', **W); put(area(f, -6, 21, -23.4, -14.6), 12.4, 6.2, 'hipped', **W); put(None, 11.2, 5., 'hipped', **W)
        elif i == NTK: W = dict(building_colour='#dedbd1', roof_colour='#84463a'); put(area(f, -.2, 6.2, -5.1, .2), 27., **W); put(area(f, -8, 14, -24.6, -6.95), 9.8, 6.6, 'gabled', **W); put(area(f, -8, 14, -7., 0), 11.6, 2.4, 'hipped', **W); put(None, 8.4, 4.4, 'hipped', **W)
        elif i == BGT: W = dict(building_colour='#d6cbac', roof_colour='#a34a38'); put(area(f, -.2, 7.7, -5.75, .2), 21., **W); put(area(f, -6, 14, -30, -5.7), 7.4, 4.4, 'gabled', **W); put(None, 5.4, 3., 'hipped', **W)
        elif i == SOR: W = dict(building_colour='#dcc987', roof_colour='#94503c'); put(area(f, 8.15, 15.25, -7.1, .2), 39., **W); put(area(f, -1, 24.5, -27.9, .2), 17., 7., 'hipped', **W); put(None, 14.2, 5.4, 'hipped', **W)
        elif i == FAT: put(None, 6.6, 3.6, 'hipped', building_colour='#dedbd2', roof_colour='#33507c')
    final[:] = out


def quarries():      # the old quarry walls of Budafok: (points with the low side on the left, mapped height)
    from blocks import MAP, proj
    for e in json.loads((MAP/'u.json').read_text())['elements']:
        t = e.get('tags') or {}
        if t.get('natural') != 'cliff' or not e.get('geometry'): continue
        q = [proj(a['lat'], a['lon']) for a in e['geometry'] if a]
        if len(q) > 1 and -2900 < q[0][0] < -1100 and 6400 < q[0][1] < 8200: yield LineString(q[::-1]).simplify(.4), float(t.get('height', 0)), e['id']
def clear(g):
    F = {i: frame(*FRONT[i]) for i in FRONT}; f = F[PAL]
    return shapely.union_all([area(f, -7, 30, 0, 62), area(F[THB], -1, 54, 0, 6), area(F[BLE], 2, 13, 0, 12), area(F[NTK], -2, 8, 0, 12), area(F[SOR], 0, 23.4, 0, 14), area(F[BGT], -1, 8, 0, 6), Point(-1727, 7349).buffer(14), area(F[TOR], -4, 16, 0, 7), *[l.buffer(4.5) for l, _, _ in quarries()]])
def build(g):
    k = Kit(g); n0 = len(k.sink.v)
    for part in (palace, castle, mausoleum, townhall, leopold, reformed, lutheran, tetenyi, baross, soroksar, fatima, cellars): part(k)
    if len(k.sink.v) > n0: print('XXII, XXIII: tris', (len(k.sink.v)-n0)//3)
def mine(e): t = e.get('tags') or {}; g = e.get('geometry'); return t.get('natural') == 'cliff' and t.get('barrier') == 'wall' and bool(g and g[0]) and 47.42 < g[0]['lat'] < 47.441 and 19.016 < g[0]['lon'] < 19.041      # drawn here as a quarry face
def seen(k, i, u):
    if i not in k.at: return None
    f = frame(*FRONT[i]); f.y = k.ground(*f(u, 0, 2.5)[::2])-.1; return f
def shutters(k, s, u, y, w, h, col=SHUT): [k.box(s, *sorted((u+m*(w/2+.06), u+m*(w+.02))), y-.05, y+h+.02, 0, .1, col) for m in (-1, 1)]
def rows(k, s, P, i, R, W, T, step=3.1, end=1.6, closed=True, skip=lambda u: False):      # rows of windows (y, w, h) along a free wall
    if open_side(k, i, s, P) > 3: return
    n = int((s.L-2*end)/step)+1
    if s.L < 2*end: return
    for j in range(n):
        u = s.L/2+(j-(n-1)/2)*((s.L-2*end)/max(n-1, 1) if n > 1 else 0)
        if skip(u): continue
        for y, w, h in R: k.window(s, u, y, w, h, PANE, T, .14, .06); closed and shutters(k, s, u, y, w, h)


# ---------------------------------------------------------------- Nagytétény: the baroque palace of 1743-66 with its curved gables, green shutters and two bell-roofed towers at the back
def pieces_of(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > .02]
def palace(k):
    f = seen(k, PAL, 11.5)
    if f is None: return
    Y, T, F = (.71, .575, .32), (.70, .675, .60), (.56, .53, .46); C = 11.47; r = frame(*REAR)
    for P, q in tall(k, PAL):
        k.blank(q); y, h = q['y'], q['h']; k.walls(P, y, y+h-.02, Y, .04); k.walls(P, y, f.y+.75, F, .1); k.cornice(P, y+h-.4, .4, .4, T); c = P.centroid; mid = P.contains(Point(f(C, 0, 1)[::2]))
        for s in k.sides(P, f.y, 3., .1):
            if mid: 
                if abs(s.o @ f.o) < .4 and s(s.L/2, 0, 0) and s.L > 3: continue
                if s.o @ f.o > .8: continue
            rows(k, s, P, PAL, ((1.15, 1., 1.15), (4.15, 1.15, 2.15)), Y, T); open_side(k, PAL, s, P) > 3 or k.box(s, 0, s.L, 3.35, 3.55, 0, .13, T)
    for m, u0, u1, e in ((-1, -15.4, -1.4, 13.9), (1, 23.95, 37.7, 16.2)):      # the curved gables of the two wings
        P = next((P for P, q in k.at[PAL] if P.contains(Point(f((u0+u1)/2, 0, e-2.5)[::2]))), None)
        if P is None: continue
        s = k.side(P, f.o, f.y, .1); g = Front(s(s.L/2, 0, 0)[::2], s.d, 0, f.y+7.6, s.o); O = [(4.75, 0), (4.7, 1.9), (4.5, 2.5)]+[(4.35*math.cos(t), 2.6+3.5*math.sin(t)) for t in np.linspace(.1, math.pi/2, 9)]; O = O+[(-u, y) for u, y in O[-2::-1]]; prism(k, g, O, -.55, .12, Y)
        [k.beam(g(*a, -.2), g(*b, -.2), .8, .26, T, (float(g.o[0]), 0, float(g.o[1]))) for a, b in zip(O[2:-2], O[3:-2])]; disc(k, g, 0, 2.7, .85, .16, T, 20); disc(k, g, 0, 2.7, .62, .2, PANE, 20)
        for v in (-1, 1):
            V = [(4.75, 0), (6.9, 0), (6.75, .55), (6.1, .7), (5.4, 1.1), (4.95, 2.)]; prism(k, g, [(v*a, b) for a, b in V], -.35, .1, T); p = g(v*6.5, .6, -.1); k.turned(p[0], p[2], p[1], [(.2, 0), (.32, .35), (.38, .7), (.2, 1.), (.1, 1.3)], T, 8)
        p = g(0, 6.1, -.2); k.turned(p[0], p[2], p[1], [(.45, 0), (.3, .4), (.25, .8), (.5, 1.2), (.45, 1.6), (.12, 1.9), (.1, 2.3)], T, 8); [k.box(s, *sorted((s.L/2+v*(s.L/2), s.L/2+v*(s.L/2-.9))), .7, 7.2, 0, .14, T) for v in (-1, 1)]
    g = k.moved(f, 4.32)      # the middle: columns, a balcony, three tall windows, a gable with a coat of arms
    k.arch(g, C, .3, 2.5, 3.5, DARK, T, .4, .06, 12, sill=False); [k.window(g, C+m*4.05, 1.7, 1.25, 1.35, DARK, T, .2) for m in (-1, 1)]
    for m in (-1, 1): [k.pillar(g, C+m*u, 0, 4.35, .24, .75, T) for u in (2.05, 2.75, 5.35, 6.05)]; [k.box(g, *sorted((C+m*a, C+m*b)), 4.2, 4.55, 0, 1.15, T) for a, b in ((1.75, 3.05), (5.05, 6.35))]
    k.box(g, C-6.6, C+6.6, 4.5, 4.8, 0, 1.55, T); k.balustrade(g, C-6.5, C+6.5, 4.8, 1.4, .95, T, .42); [k.arch(g, C+u, 4.95, 1.45, 3.75, SHUT, T, .16, .08, 10, sill=False) or k.panel(g, C+u-.62, C+u+.62, 5., 7.2, .2, (.50, .54, .54)) or shutters(k, g, C+u, 4.95, 1.45, 2.4) for u in (-3.1, 0, 3.1)]
    [k.box(g, C+u-.38, C+u+.38, 4.8, 9.3, 0, .16, (.74, .605, .35)) or k.box(g, C+u-.5, C+u+.5, 8.85, 9.35, 0, .3, T) for u in (-5.8, -1.55, 1.55, 5.8)]; O = [(6.5, 0), (4.6, .95), (3.3, 1.35), (2.6, 2.3), (1.4, 2.95), (0, 3.15)]; O = O+[(-u, y) for u, y in O[-2::-1]]; a = Front(g(C, 9.8, 0)[::2], g.d, 0, f.y+9.8, g.o)
    prism(k, a, O, -.5, .12, Y); [k.beam(a(*p, .1), a(*q, .1), .7, .28, T, (float(a.o[0]), 0, float(a.o[1]))) for p, q in zip(O, O[1:])]; disc(k, a, 0, 1.25, .8, .24, T, 14); [disc(k, a, u, .95, .5, .2, T, 9) for u in (-1.5, 1.5, -2.5, 2.5)]
    for u, y, h in ((-5.6, .4, 1.3), (5.6, .4, 1.3), (-2.4, 2.3, .9), (2.4, 2.3, .9), (0, 3.2, 1.3)): p = a(u, y, -.2); k.figure(p[0], p[2], p[1], h, a.o, T)
    for m in (-1, 1): [k.arch(f, C+m*u, .3, 1.7, 2.9, DARK, T, .25, .06, 10, sill=False) for u in (8.1, 10.6)]; k.box(f, *sorted((C+m*6.3, C+m*12.6)), 4.5, 4.75, 0, 1.3, T); k.balustrade(f, *sorted((C+m*6.5, C+m*12.5)), 4.75, 1.15, .95, T, .42)
    p = f(C, 14.6, -1.3); k.turned(p[0], p[2], p[1], [(2.2, -.3), (1.5, .3), (1.15, .7), (1.15, 1.), (.85, 1.05), (.85, 2.7), (1.2, 2.8), (1., 3.2), (.5, 3.7), (.4, 4.3), (.55, 4.6), (.12, 5.1), (.03, 6.2)], (.24, .40, .33), 8); [k.panel(s, -.28, .28, 1.3, 2.5, .03, DARK) for s in k.faces(f, C, 14.6, -1.3, .82)]
    for u in (4.25, r.L-4.25):      # the towers at the back under bells of sheet metal
        P = next((P for P, q in k.at[PAL] if P.contains(Point(r(u, 0, -4.2)[::2])) and q['h'] < 12.5 and P.area < 90), None)
        if P is None: continue
        c = P.centroid; k.turned(c.x, c.y, f.y+9.6, [(6.4, 0), (6.1, .35), (4.4, 1.1), (3.5, 2.2), (3.1, 3.4), (2.4, 4.3), (1.3, 4.8), (1.2, 5.6), (1.45, 5.7), (.7, 6.3), (.15, 6.8), (.04, 7.6)], (.36, .37, .39), 4, math.atan2(r.d[1], r.d[0])+math.pi/4)
    B = [Polygon([(-5053.9, 11843.7), (-5047.1, 11845.4), (-5043.4, 11850.), (-5042.3, 11856.3), (-5061.7, 11869.6), (-5068., 11864.6), (-5071.4, 11857.6)]), area(f, C-16.5, C-12.6, 23, 47), area(f, C+12.6, C+16.5, 23, 47)]
    yard = shapely.union_all([area(f, C-20.5, C+20.5, 13.5, 51), area(f, C-13.2, C+12.8, 0, 14)]).difference(shapely.union_all(B+[P for P, q in k.at[PAL]])); rng = np.random.default_rng(52)      # the cobbled court
    for u in np.arange(C-21, C+21, 2.):
        for e in np.arange(0, 52, 2.):
            for q in pieces_of(area(f, u, u+2, e, e+2).intersection(yard)):
                v = rng.uniform(.9, 1.1); R = [(x, k.ground(x, z)+.08, z) for x, z in shapely.geometry.polygon.orient(q).exterior.coords[:-1]]; [k.tri(R[0], a, b, (.40*v, .385*v, .36*v)) for a, b in zip(R[1:], R[2:])]
    H = (.21, .285, .12)      # clipped hedges of the front court
    for Q in B: y = min(k.ground(*q) for q in Q.exterior.coords); k.slab(Q.buffer(.6).difference(Q.buffer(-.55)), y-.3, y+.85, H)


# ---------------------------------------------------------------- Budafok: Törley's castle, two pavilions with steep roofs and corner turrets, a round tower behind, battlements
def castle(k):
    f = seen(k, TOR, 5.6)
    if f is None: return
    W, T, B, n = (.69, .655, .545), (.75, .725, .64), (.50, .49, .45), frame(*NORTH); n.y = f.y; Q = tall(k, TOR)
    for P, r in Q:
        k.blank(r); y, h = r['y'], r['h']; k.walls(P, y, y+h-.02, W, .04); k.walls(P, y, f.y+1.3, B, .1); flat = P.area > 200 or P.distance(Point(n(-5, 0, -20)[::2])) < 1; t = y+h-f.y; k.cornice(P, y+h-1.1, .3, .35, T); k.cornice(P, y+h-.3, .3, .3, T)
        for s in k.sides(P, f.y, 2.2, .1):
            o = open_side(k, TOR, s, P)
            if o > t-1.5: continue
            m = max(int(s.L/.75), 2); [k.box(s, s.L*(i+.5)/m-.12, s.L*(i+.5)/m+.12, t-1.05, t-.45, .05, .32, T) for i in range(m)]      # little brackets under the cornice
            if P.area > 200 or P.area < 90: [k.box(s, s.L*(i+.5)/m2-.42, s.L*(i+.5)/m2+.42, t, t+.95, -.35, .2, W, True) for m2 in (max(int(s.L/1.45), 1),) for i in range(m2)]
            if o > 3: continue
            c = max(int((s.L-1.4)/2.9), 1); [k.window(s, s.L*(i+.5)/c, v, 1.2, w, PANE, T, .2, .06, hood=v > 5) for i in range(c) for v, w in ((t-2.9, 1.5), (t-6.7, 2.5), (t-10.4, 2.1), (t-14.1, 2.1)) if v > max(y-f.y, k.ground(*s(s.L/2, 0, 1.5)[::2])-f.y)+.7]
            for v in (t-3.5, t-7.4): k.box(s, 0, s.L, v, v+.22, 0, .14, T)
    for g, L, H, u, e in ((f, f.L, 14.4, (0, f.L), 0), (n, 9.2, 13.2, (), 0)):
        for v in u: p = g(v, 0, 0); k.turned(p[0], p[2], f.y, [(.1, 9.6), (.95, 11.), (.95, 17.4), (1.12, 17.5), (1.12, 17.9), (.95, 17.95), (.4, 20.2), (.08, 22.2), (.03, 23.4)], W, 10); k.turned(p[0], p[2], f.y, [(1.0, 17.96), (.42, 20.3), (.1, 22.3), (.04, 23.4)], (.48, .36, .24), 10)
    for a, z in ((f(5.7, 0, -5.7), 23.4), (n(4.6, 0, -4.7), 22.4), (n(18.6, 0, -4.4), 17.)): k.spike(a[0], a[2], f.y+z-.2, 2.6, IRON, .16)
    k.dormer(f, 5.65, 16.1, -1.6, 1.5, 1.9, SLATE, W); p = n(-3.4, 0, -19.5); k.turned(p[0], p[2], f.y, [(1.95, 0), (1.95, 19.4), (2.4, 20.3), (2.4, 21.9), (2.1, 21.9)], W, 16); [k.box(s, -.36, .36, 21.9, 22.8, -.3, 0, W, True) for s in (Front((p[0]+2.4*math.cos(a), p[2]+2.4*math.sin(a)), (-math.sin(a), math.cos(a)), 0, f.y, (math.cos(a), math.sin(a))) for a in np.arange(10)*math.pi/5)]
    k.turned(p[0], p[2], f.y, [(1.55, 21.9), (1.55, 23.6), (1.8, 23.7), (.9, 27.), (.12, 30.6), (.03, 32.)], (.30, .32, .35), 14); [k.panel(Front((p[0]+1.97*math.cos(a), p[2]+1.97*math.sin(a)), (-math.sin(a), math.cos(a)), 0, f.y, (math.cos(a), math.sin(a))), -.25, .25, v, v+1.3, 0, DARK) for a in (-.3, 1., 2.4, 4.) for v in (8.5, 15.5)]
# the mausoleum of 1909: white stone, a low dome over a drum of small openings, a tapering tower with a lantern
def mausoleum(k):
    f = seen(k, MAU, 1.6)
    if f is None: return
    P, r = k.one(MAU); k.blank(r); S, D, J = (.67, .655, .61), (.59, .575, .53), (.53, .515, .47); C = 1.55; H = r['y']+r['h']-f.y; k.walls(P, r['y'], f.y+H, S, .04); k.walls(P, r['y'], f.y+.8, D, .16); k.cornice(P, f.y+H-.35, .35, .3, D)
    for y in np.arange(1.5, H-.5, .75): k.walls(P, f.y+y, f.y+y+.04, J, .055)
    def drum(e, R, y0, y1, n=28):
        p = f(C, 0, e); k.turned(p[0], p[2], f.y, [(R, 0), (R, y0), (R+.25, y0+.05), (R+.25, y0+.45), (R*.92, y0+.5), (R*.92, y1), (R*1.04, y1+.05), (R*1.04, y1+.4), (R*.95, y1+.45), (R*.86, y1+1.5), (R*.66, y1+2.6), (R*.36, y1+3.35), (R*.1, y1+3.6), (.02, y1+3.65)], S, n)
        for a in np.arange(20)*math.pi/10: s = Front((p[0]+R*.92*math.cos(a), p[2]+R*.92*math.sin(a)), (-math.sin(a), math.cos(a)), 0, f.y, (math.cos(a), math.sin(a))); y1-y0 > 1.4 and k.panel(s, -.34, .34, y0+.6, y1-.1, .06, DARK)
        for a in np.arange(16)*math.pi/8: q = lambda t, y: (p[0]+R*t*math.cos(a), f.y+y, p[2]+R*t*math.sin(a)); [k.beam(q(*u), q(*v), .14, .1, D) for u, v in (((.96, y1+.5), (.87, y1+1.52)), ((.87, y1+1.52), (.67, y1+2.63)), ((.67, y1+2.63), (.37, y1+3.38)))]
    drum(-11.6, 4.15, 6.2, 8.2); drum(-15.6, 3.7, 4.6, 5.0)
    k.squared(f, C, 0, -1.6, [(1.85, -.5), (1.85, .5), (1.6, .55), (1.42, 13.2), (1.62, 13.3), (1.62, 13.7), (1.35, 13.75), (1.35, 14.1)], S); [k.box(s, -1.62+y*.012, 1.62-y*.012, y, y+.04, -.02, .012-y*.013+.03, J) for s in k.faces(f, C, 0, -1.6, 1.6) for y in np.arange(1.2, 13, .8)]
    p = f(C, 14.1, -1.6); k.turned(p[0], p[2], p[1], [(.95, 0), (.95, 1.7)], DARK, 8); [k.turned(p[0]+1.12*math.cos(a), p[2]+1.12*math.sin(a), p[1], [(.17, 0), (.15, 1.7)], S, 6) for a in np.arange(8)*math.pi/4+.2]; k.turned(p[0], p[2], p[1]+1.7, [(1.4, 0), (1.42, .35), (1.3, .4), (1.18, 1.1), (.85, 1.75), (.4, 2.1), (.25, 2.15), (.22, 2.6)], S, 16); k.figure(p[0], p[2], p[1]+4.3, 1.5, f.o, D); portal(k, f, 1.15, 2.6, D, (.20, .22, .20), y=.5)


# ---------------------------------------------------------------- the town hall, once a distillery: white pointed caps on two round corner towers, pointed arches with rubble round them
def townhall(k):
    f = seen(k, THB, 26)
    if f is None: return
    Y, T, F, R = (.72, .635, .43), (.70, .68, .62), (.46, .44, .39), (.42, .235, .17); C = 26.35; g = k.moved(f, -3.98)
    for P, r in tall(k, THB):
        k.blank(r); y, h = r['y'], r['h']; k.walls(P, y, y+h-.02, Y, .04); k.walls(P, y, f.y+.9, F, .1); mid = P.contains(Point(g(C, 0, -3)[::2])); k.cornice(P, y+h-.35, .35, .55, (.13, .19, .16) if mid else T)
        for s in k.sides(P, f.y, 3., .1): (mid and s.o @ f.o > .8) or rows(k, s, P, THB, ((1.5, 1.1, 1.75), (5.1, 1.1, 1.75)), Y, T, 2.7, 1.5, False)
    for m in (-1, 1):
        p = g(C+m*9.5, 0, -.2); a0 = math.atan2(g.o[1], g.o[0]); k.turned(p[0], p[2], f.y, [(1.95, 0), (1.95, .9), (1.8, .95), (1.8, 11.4), (2.05, 11.6), (2.1, 12.1)], Y, 16); k.turned(p[0], p[2], f.y, [(2.1, 12.1), (2.15, 13.3), (1.85, 13.6), (1.45, 15.2), (.95, 17.), (.55, 18.4), (.3, 19.4), (.05, 19.9)], (.74, .73, .70), 16)
        for i, a in enumerate(np.linspace(-1.25, 1.25, 4)): s = Front((p[0]+1.8*math.cos(a0+a), p[2]+1.8*math.sin(a0+a)), (-math.sin(a0+a), math.cos(a0+a)), 0, f.y, (math.cos(a0+a), math.sin(a0+a))); k.arch(s, 0, 5.8, .62, 3.4, PANE, T, .12, .06, 8, True); k.window(s, 0, 1.6, .62, 1.7, PANE, T, .1, .05); k.arch(Front(s(0, 0, .3)[::2], s.d, 0, f.y, s.o), 0, 12.35, .5, .8, DARK, T, 0, .06, 8, sill=False)
    for u in (-2.55, 0, 2.55): k.arch(g, C+u, .1, 1.75, 3.7, DARK, F, .36, .06, 10, True, sill=False, stripes=(.55, .52, .46))
    for u in (-6.4, 6.4): k.window(g, C+u, 1.6, 1.3, 1.8, PANE, T, .14)
    [k.arch(g, C+u, 5.7, 1.15, 3.6, PANE, T, .15, .06, 10, True, bars=1) for u in np.linspace(-6.9, 6.9, 8)]; k.box(g, C-2.5, C+2.5, 4.85, 5.1, 0, 1.15, T); k.balustrade(g, C-2.45, C+2.45, 5.1, 1.05, .95, T, .32)
    O = [(4.4, 0), (4.1, 1.1), (3.2, 1.5), (1.6, 2.9), (.7, 3.2)]; O = O+[(-u, y) for u, y in O[::-1]]; a = Front(g(C, 11.2, 0)[::2], g.d, 0, f.y+11.1, g.o); prism(k, a, O, -1.2, .12, Y); [k.beam(a(*p, .1), a(*q, .1), .4, .2, T, (float(a.o[0]), 0, float(a.o[1]))) for p, q in zip(O[1:], O[2:-1])]; disc(k, a, 0, 1.6, .42, .16, T, 12); [k.box(g, *sorted((C+m*4.4, C+m*7.6)), 10.6, 11.35, 0, .95, (.13, .19, .16)) for m in (-1, 1)]
    p = g(C, 16.4, -8.2); k.turned(p[0], p[2], p[1], [(1.1, -.6), (.8, .5), (.8, 1.2), (1.25, 1.4), (1.05, 2.), (.5, 2.3), (.45, 2.6)], (.21, .20, .19), 10)


# ---------------------------------------------------------------- churches
def leopold(k):      # St Leopold in Budafok, 1756: yellow, with a double onion
    f = seen(k, BLE, 7.65)
    if f is None: return
    Y, T, F, D = (.74, .665, .485), (.71, .67, .575), (.55, .53, .47), (.17, .175, .18); C, h = 7.65, 3.0; Q = body(k, BLE, f, Y, T, F, 1.35, 5., skip={1, 2}); H = top(f, Q[0])
    for s, front, lo in shaft(k, f, C, -h, h, H, T, (12.4, 18.6), 17.5, T):
        louvres(k, s, 0, 20.6, 1.6, 3.6, T); clock(k, s, 26.3, .92, T); lo or louvres(k, s, 0, 14.4, 1.2, 2.2, T); [k.quad(*[s(r*math.cos(t), 26.3+r*math.sin(t), .3) for r, t in ((1.05, a), (1.4, a), (1.4, b), (1.05, b))], T) for a, b in zip(np.linspace(0, math.pi, 10), np.linspace(0, math.pi, 10)[1:])]
        if front: portal(k, s, 1.7, 3.5, T, y=.5, wide=2.4); k.window(s, 0, 6.6, 1.5, 3.2, PANE, T, .2, .08, hood=True)
    for m in (-1, 1):
        g = Front(f(C+m*3, 12.4, 0)[::2], f.d*m, 0, f.y+12.4, f.o); O = [(0, 0), (4.6, 0), (4.6, 1.5), (3.9, 1.6), (2.6, 1.9), (1.3, 2.9), (.5, 4.5), (0, 5.4)]; prism(k, g, O, -.5, .08, Y); [k.beam(g(*a, 0), g(*b, 0), .7, .22, T, (float(g.o[0]), 0, float(g.o[1]))) for a, b in zip(O[2:], O[3:])]; p = g(4.2, 1.5, -.2); k.turned(p[0], p[2], p[1], [(.3, 0), (.42, .5), (.2, 1.1), (.1, 1.5)], T, 8)
        [k.box(f, C+m*u-.32, C+m*u+.32, .9, 11.6, 0, .17, T) for u in (3.7, 7.1)]; k.arch(f, C+m*5.4, 6.4, 1.1, 2.6, F, T, .18, .06); man(k, f(C+m*5.4, 6.45, .1), 1.9, tuple(f.o), T, coat=.05, n=6)
    k.box(f, -.1, f.L+.1, 11.7, 12.5, 0, .5, T); k.squared(f, C, H, -h, [(h+.35, 0), (h+.35, .25)], T); p = f(C, H, -h); a = math.atan2(f.d[1], f.d[0])+math.pi/8; k.turned(p[0], p[2], p[1], [(3.5, .2), (2.7, .9), (2.5, 1.2), (3.2, 1.9), (3.35, 2.6), (2.9, 3.4), (1.9, 4.1), (1.55, 4.5), (1.45, 7.6), (1.8, 7.8), (1.75, 8.1), (1.1, 8.4), (1.0, 8.6), (1.35, 9.1), (1.3, 9.6), (.8, 10.2), (.4, 10.6), (.35, 11.4), (.5, 11.7), (.12, 12.3)], D, 8, a); k.cross(p[0], p[2], p[1]+12.2, 2.3, f.d, IRON); [k.panel(s, -.42, .42, 5., 7.2, .04, (.10, .10, .105)) for s in k.faces(f, C, H, -h, 1.36)]
def free(k, ids, s, P): return not any(q.contains(Point(s(s.L/2, 0, .4)[::2])) for i in ids for q, r in k.at.get(i, []) if q is not P and s.y+4 < r['y']+r['h'])
def reformed(k):      # the Reformed church of 1927, mapped in parts with their heights: white, red lines round arches, one tall and one low eight-sided tower
    if 932104912 not in k.at: return
    ids = [932104911, 932104912, 932104913, 932104914, 932104915, 932104916, 932104917, 932104918, 932660408, 932660409, 932660410]; f = frame((-1276.2, 7475.4), (-1276.7, 7467.1)); f.y = k.ground(*f(4, 0, 2.5)[::2])-.1; W, R, T, C = (.74, .73, .69), (.45, .235, .19), (.66, .645, .60), 4.15
    for i in ids:
        for P, r in k.at.get(i, []):
            k.blank(r)
            for s in k.sides(P, f.y, 2.4, .05):
                if i in (932104911, 932104912) or not free(k, ids, s, P) or abs(s.o @ f.o) > .7 and i in (932104913, 932660410): continue
                h = r['y']+r['h']-f.y; m = max(int(s.L/3.2), 1); [k.arch(s, s.L*(j+.5)/m, 2.6, 1.1, min(h-4.2, 4.), PANE, R, .16, .08, 10, True) for j in range(m)]; k.box(s, 0, s.L, 0, .9, 0, .12, (.50, .48, .44))
    for i, L in ((932104912, ((8.8, 9.3), (16.2, 16.6), (21.3, 21.9))), (932104911, ((9.6, 10.2),))):
        P, r = k.one(i); c = P.centroid; big = i == 932104912
        for s in k.sides(P, f.y, .9, .05):
            for a, b in L: k.box(s, -.12, s.L+.12, a, b, 0, .22, T)
            if P.buffer(.1).exterior.distance(Point(-1277, c.y)) > 4.4 and s.o @ f.o < -.3: continue
            u = s.L/2
            if big: k.arch(s, u, 2.4, 1.15, 3.6, PANE, R, .16, .08, 10, True); k.arch(s, u, 10.6, .85, 2.3, PANE, R, .16, .08); disc(k, s, u, 14.6, .62, .1, R, 16); disc(k, s, u, 14.6, .4, .14, T, 16); [k.arch(s, u+m*.42, 17.1, .55, 2.3, DARK, T, .1, .08, 8) for m in (-1, 1)]; k.box(s, u-.22, u+.22, 20.2, 20.7, 0, .08, DARK)
            else: k.arch(s, u, 3., .9, 3., PANE, R, .16, .08, 10, True)
        k.spike(c.x, c.y, r['y']+r['h']+(7. if big else 3.)-.3, 1.6, IRON, .12)
    k.box(f, C-2.2, C+2.2, 3.85, 4.05, 0, 1.1, T)
    g = Front(f(C, 0, 0)[::2], f.d, 0, f.y, f.o); portal(k, g, 1.7, 3., R, (.34, .22, .15), True, .5, 1.6); k.balustrade(g, -2.15, 2.15, 4.05, .95, .9, T, .3); k.arch(g, 0, 4.3, 2., 2.4, PANE, T, .2, .08, bars=2); disc(k, g, 0, 8.2, .6, .1, R, 16); disc(k, g, 0, 8.2, .42, .14, PANE, 16)
    [k.quad(*[g(r*math.cos(t), 6.1+r*math.sin(t), .16) for r, t in ((3., a), (3.45, a), (3.45, b), (3., b))], R) for a, b in zip(np.linspace(0, math.pi, 17), np.linspace(0, math.pi, 17)[1:])]
def lutheran(k):      # the Lutheran church of 1935, mapped in parts with their heights: brown rubble, a rendered belfry, a helmet in four steps
    if 933080513 not in k.at: return
    ids = [933080511, 933080513, 933080514, 933080515, 933080516]; f = frame((-1153.7, 7669.8), (-1165., 7671.6)); f.y = k.ground(*f(5.7, 0, 2.5)[::2])-.1; B = [(.46, .39, .30), (.41, .345, .265), (.50, .43, .335), (.375, .315, .245)]; T, D, C = (.58, .50, .385), (.17, .165, .16), 5.7
    for i in ids:
        for P, r in k.at.get(i, []):
            k.blank(r); h = r['y']+r['h']-f.y
            for s in k.sides(P, f.y, .8, .05):
                if not free(k, ids, s, P) and i != 933080513: continue
                stones(k, s, 0, s.L, 0, h, .06, i % 1000+int(20*s.L), B, 1.05, .52); side = abs(s.o @ f.o) < .4; m = max(int(s.L/4.2), 1)
                if i == 933080511 and side: [k.arch(s, s.L*(j+.5)/m, 6.6, 1.35, 2.6, PANE, T, .2, .1) for j in range(m)]; [k.box(s, s.L*j/m-.35, s.L*j/m+.35, 0, h-.6, 0, .55, B[1]) for j in range(m+1)]
                if i in (933080515, 933080514) and s.L > 4 and s.o @ f.o < .8: [k.arch(s, s.L*(j+.5)/m+v, 2., .5, 1.3, PANE, T, .14, .1) for j in range(m) for v in (-.5, .5)]
                if i == 933080513: k.arch(s, s.L/2, 14.6, .8, 2., PANE, T, .16, .1)
    g = Front(f(C, 0, 0)[::2], f.d, 0, f.y, f.o); k.gable(g, 0, 10., 9.9, 5.45, B[0], -.3, .1); [k.beam(g(m*5.05, 9.9, 0), g(0, 15.5, 0), .5, .25, T, (float(g.o[0]), 0, float(g.o[1]))) for m in (-1, 1)]; disc(k, g, 0, 11.2, .75, .16, T, 16); disc(k, g, 0, 11.2, .55, .2, PANE, 16); q = k.moved(g, 1.0); k.gable(q, 0, 5.9, 4., 2.35, B[2], -.4, .06, T); portal(k, q, 2., 3.7, T, (.28, .18, .12), y=.4)
    P, r = k.one(933080513); c = P.centroid; k.blank(k.one(933080512)[1]) if 933080512 in k.at else None; t = r['y']+r['h']-f.y; a = math.atan2(f.d[1], f.d[0])
    for s in k.faces(Front((c.x, c.y), f.d, 0, f.y, f.o), 0, t, 0, 1.92): k.box(s, -1.92, 1.92, 0, 2.7, -.3, .02, (.66, .575, .42)); [k.arch(s, u, .5, .62, 1.6, DARK, T, .1, .06, 8) for u in (-.95, 0, .95)]; k.box(s, -2.05, 2.05, -.2, 0, 0, .2, T); [k.box(s, u-.32, u+.32, 2.6, 3.4, -.3, .06, (.66, .575, .42), True) for u in (-1.6, 1.6)]
    k.turned(c.x, c.y, f.y+t+2.6, [(2.3, 0), (2.25, .25), (1.62, 2.3), (1.9, 2.25), (1.3, 4.3), (1.55, 4.25), (1., 6.2), (1.2, 6.15), (.7, 7.9), (.3, 9.2), (.08, 10.8)], D, 8, a+math.pi/8); k.cross(c.x, c.y, f.y+t+13.2, 1.7, f.d, IRON)
def tetenyi(k):      # Our Lady in Nagytétény: a white tower of the Middle Ages, dressed in baroque
    f = seen(k, NTK, 3)
    if f is None: return
    W, T, F, D = (.72, .71, .67), (.66, .645, .595), (.52, .50, .45), (.15, .16, .165); C, h = 3.0, 3.0; Q = body(k, NTK, f, W, T, F, 1., 4.4); H = top(f, Q[0])
    for s, front, lo in shaft(k, f, C, -2.5, h, H, T, (15.2, 20.6), 14.):
        louvres(k, s, 0, 21.4, 1.35, 2.5, T); clock(k, s, 25.2, .72, T); [k.arch(s, 0, y, .55, 1.4, DARK, T, .14, .1, 8, True) for y in ((17.2, 11.4, 6.4) if not lo else (17.2,))]; k.box(s, -1.25, 1.25, 26.05, 26.2, 0, .3, T)
        if front: portal(k, s, 1.7, 3.6, T, (.13, .12, .11), y=.4); [k.beam(s(m*1.35, 4.6, .3), s(0, 5.3, .3), .28, .4, T) for m in (-1, 1)]
    k.squared(f, C, H, -2.5, [(h+.7, 0), (h+.75, .2), (h+.3, .5), (1.8, 1.)], D); p = f(C, H, -2.5); a = math.atan2(f.d[1], f.d[0])+math.pi/8; k.turned(p[0], p[2], p[1], [(1.75, .9), (1.75, 1.4), (1.6, 1.5), (1.6, 3.2), (1.95, 3.4), (1.9, 3.7), (1.15, 4.3), (.75, 5.), (.4, 6.4), (.08, 7.6)], D, 8, a); [k.panel(Front((p[0]+1.5*math.cos(b), p[2]+1.5*math.sin(b)), (-math.sin(b), math.cos(b)), 0, p[1], (math.cos(b), math.sin(b))), -.3, .3, 1.7, 3., .03, (.07, .07, .075)) for b in a+math.pi/8+np.arange(8)*math.pi/4]; k.cross(p[0], p[2], p[1]+7.4, 1.6, f.d, IRON)
def baross(k):      # Sacred Heart in Baross Gábor-telep, 1939: a plain tower whose top swings up to the corners, a thin green spire
    f = seen(k, BGT, 3.7)
    if f is None: return
    W, T, F, G = (.64, .59, .465), (.60, .55, .43), (.50, .47, .40), (.36, .44, .40); C, h = 3.72, 3.75; Q = body(k, BGT, f, W, T, F, .9, 3.6); H = top(f, Q[0])
    for s in k.faces(f, C, 0, -2.85, h, 2.85):
        w = s.L/2; q = [(u, .1+1.9*(abs(u)/w)**2.4) for u in np.linspace(-w, w, 11)]; [k.quad(s(a[0], H-.05, .03), s(b[0], H-.05, .03), s(b[0], H+b[1], .03), s(a[0], H+a[1], .03), W) for a, b in zip(q, q[1:])]; [k.beam(s(a[0], H+a[1], -.05), s(b[0], H+b[1], -.05), .5, .16, G) for a, b in zip(q, q[1:])]; p = s(0, H+.1, -2.4)
        [k.quad(s(a[0], H+a[1], 0), s(b[0], H+b[1], 0), (p[0], f.y+H+.9, p[2]), (p[0], f.y+H+.9, p[2]), G) for a, b in zip(q, q[1:])]; back = s.o @ f.o < -.8
        for u in (-.85, 0, .85): k.box(s, u-.2, u+.2, 11.5 if back else 9.5, 18., 0, .14, DARK); [k.box(s, u-.24, u+.24, y, y+.12, 0, .2, T) for y in np.arange(12 if back else 10, 18, .8)]
        if s.o @ f.o > .8: portal(k, s, 1.9, 3.1, T, y=.3)
    p = f(C, H+.6, -2.85); k.turned(p[0], p[2], p[1], [(1.7, -.4), (1.25, .8), (.75, 4.6), (.2, 9.), (.22, 9.3), (.03, 9.6)], G, 8, math.atan2(f.d[1], f.d[0])+math.pi/8); k.cross(p[0], p[2], p[1]+9.4, 1.7, f.d, IRON)
def soroksar(k):      # Our Lady in Soroksár, 1762-1828: white and yellow, one slender tower out of a swung gable
    f = seen(k, SOR, 11.7)
    if f is None: return
    W, Y, F, D = (.73, .715, .66), (.71, .585, .33), (.58, .56, .50), (.14, .14, .145); C, h = 11.7, 3.5; Q = body(k, SOR, f, Y, W, F, 1.7, 5.4, skip={1}); H = top(f, Q[0])
    k.box(f, -.05, f.L+.05, 0, 3.4, 0, .1, W); k.box(f, -.1, f.L+.1, 3.4, 3.7, 0, .3, W); k.box(f, -.25, f.L+.25, 15.2, 15.5, 0, .3, W); k.box(f, -.3, f.L+.3, 16.4, 17.2, 0, .75, W); k.box(f, 0, f.L, 15.5, 16.4, 0, .12, W); k.box(f, C-3.6, C+3.6, .2, 15.4, 0, .22, W)
    for m in (-1, 1):
        [k.box(f, C+m*u-.45, C+m*u+.45, 3.7, 14.4, 0, .28, W) or k.box(f, C+m*u-.6, C+m*u+.6, 14.4, 15.2, 0, .42, W) for u in (3.4, 5., 9.4, 10.9)]; k.arch(f, C+m*7.2, 8.4, 1.7, 3.8, F, W, .22, .08); man(k, f(C+m*7.2, 8.5, .2), 2.6, tuple(f.o), W, coat=.05, n=6); k.box(f, C+m*7.2-1.3, C+m*7.2+1.3, 5.4, 7.4, 0, .16, W); disc(k, f, C+m*7.2, 2.6, .85, .16, W, 16); disc(k, f, C+m*7.2, 2.6, .62, .2, DARK, 16)
        g = Front(f(C+m*3.4, 17.2, 0)[::2], f.d*m, 0, f.y+17.2, f.o); O = [(0, 0), (8.2, 0), (8.2, 3.2), (6.8, 3.3), (5., 3.5), (2.8, 4.5), (1.2, 6.4), (.3, 8.6), (0, 9.4)]; prism(k, g, O, -.6, .1, W); [k.beam(g(*a, 0), g(*b, 0), .9, .26, F, (float(g.o[0]), 0, float(g.o[1]))) for a, b in zip(O[2:], O[3:])]; p = g(7.6, 3.2, -.2); k.turned(p[0], p[2], p[1], [(.45, 0), (.35, .5), (.6, 1.1), (.55, 1.6), (.2, 2.), (.12, 2.6)], W, 8)
    [k.arch(f, C, .3, 2., 4.6, (.16, .12, .09), W, .4, .2, 12, sill=False), k.arch(f, C, 7.6, 2.1, 5.2, PANE, W, .3, .24, bars=2), steps(k, f, C-3, C+3, 0, .3, 1.8, .1, STONE, 2)]
    for s, front, lo in shaft(k, f, C, -h, h, H, W, (22.6, 26.4, 34.4), 24.4, W, .95): lo or [k.box(s, -.75, .75, 19.6, 21.4, 0, .1, DARK), k.box(s, -2.2, 2.2, 23.2, 25.8, 0, .1, (.70, .575, .32))]; k.arch(s, 0, 27.8, 1.8, 5.2, DARK, W, .3, .12); clock(k, s, 36.6, 1.15, W)
    k.squared(f, C, H, -h, [(h+.5, 0), (h+.55, .35)], W); p = f(C, H, -h); a = math.atan2(f.d[1], f.d[0])+math.pi/8; k.turned(p[0], p[2], p[1], [(4.1, .3), (4., .8), (3.1, 1.5), (2.4, 2.5), (1.9, 3.3), (1.85, 4.3), (2.35, 4.7), (2.3, 5.), (1.5, 5.6), (1.3, 6.3), (1.3, 9.3), (1.7, 9.6), (1.6, 9.9), (.95, 10.5), (.6, 11.6), (.4, 13.), (.5, 13.3), (.1, 14.2)], D, 8, a); k.spike(p[0], p[2], p[1]+14., 1.4, GOLD, .28); k.cross(p[0], p[2], p[1]+15., 2., f.d, GOLD)
def fatima(k):      # Our Lady of Fatima, 2002: white walls under a swinging blue roof, a six-sided blue tower with a golden figure
    f = seen(k, FAT, 5)
    if f is None: return
    P, r = k.one(FAT); k.blank(r); W, B, Tr = (.70, .69, .65), (.12, .21, .37), (.36, .24, .15); y, h = r['y'], r['h']; k.walls(P, y, y+h-.02, W, .04); k.walls(P, y, f.y+.9, (.52, .50, .46), .1); t = y+h; R = np.array(P.buffer(1.).simplify(.3).exterior.coords)[:-1]; l = LineString(np.vstack([R, R[:1]])); n = 72; c = P.centroid
    E = [np.array(l.interpolate(i/n, True).coords[0]) for i in range(n)]; Z = [t+.25+.85*math.sin(i*2*math.pi*7/n) for i in range(n)]      # eaves in waves
    for i in range(n):
        j = (i+1) % n; a, b = E[i], E[j]; m = lambda q: (q[0]*.78+c.x*.22, t+1.5, q[1]*.78+c.y*.22); k.quad((a[0], Z[i], a[1]), (b[0], Z[j], b[1]), m(b), m(a), B); k.quad((a[0], Z[i]-.32, a[1]), (b[0], Z[j]-.32, b[1]), (b[0], Z[j], b[1]), (a[0], Z[i], a[1]), Tr); w = lambda q: (q[0]*.955+c.x*.045, q[1]*.955+c.y*.045); wa, wb = w(a), w(b); k.quad((wa[0], t-1.2, wa[1]), (wb[0], t-1.2, wb[1]), (b[0], Z[j]-.3, b[1]), (a[0], Z[i]-.3, a[1]), W)
    for s in k.sides(P, f.y, 3.5, .1): k.arch(s, s.L/2, 1.8, 1.2, 2.6, PANE, Tr, .16, .06, 8)
    k.turned(c.x, c.y, f.y, [(4.1, 7.5), (3.6, 13.), (1.95, 30.4)], B, 6); k.turned(c.x, c.y, f.y, [(2.2, 30.4), (2.2, 31.)], W, 6); q = lambda a, u, v: (c.x+u*math.cos(a), f.y+v, c.y+u*math.sin(a))
    for a in np.arange(6)*math.pi/3: k.beam(q(a, 4.12, 7.5), q(a, 3.62, 13.), .3, .3, W); k.beam(q(a, 3.62, 13.), q(a, 1.97, 30.4), .24, .24, (.24, .33, .47)); k.tri(q(a-.5, 2.1, 31.), q(a+.5, 2.1, 31.), q(a, 2.35, 32.8), W); s = Front(q(a+math.pi/6, 0, 0)[::2], (-math.sin(a+math.pi/6), math.cos(a+math.pi/6)), 0, f.y, (math.cos(a+math.pi/6), math.sin(a+math.pi/6))); [k.box(s, u-.32, u+.32, 23.2, 25., 2.2, 2.42, (.62, .52, .30)) for u in (-.45, .45)]
    k.figure(c.x, c.y, f.y+31., 3.4, (float(f.o[0]), float(f.o[1])), GOLD)


# ---------------------------------------------------------------- the quarry walls: sawn soft limestone, below them the doors of the wine cellars
def cellars(k):
    g = k.g; W = g['WORLD'].buffer(-3); H = STRtree([q for q in g['kept_g']]) if 'kept_g' in g else STRtree([it['g'] for it in g['kept']]); C = [(.60, .545, .43), (.55, .50, .39), (.63, .575, .46), (.50, .455, .36)]; n = d = 0
    for l, h0, i in quarries():
        if not W.intersects(l): continue
        L = l.length; m = max(int(L/4), 1); P = [np.array(l.interpolate(v, True).coords[0]) for v in np.linspace(0, 1, m+1)]; N = []
        for j in range(m+1): t = P[min(j+1, m)]-P[max(j-1, 0)]; t = t/max(np.hypot(*t), 1e-6); N.append(np.array((t[1], -t[0])))      # towards the low side
        lo = [min(k.ground(*(p+o*v)) for v in (.4, 2.)) for p, o in zip(P, N)]; hi = [k.ground(*(p-o*4.)) for p, o in zip(P, N)]; T = [b+(h0 or min(max(a-b+.3, 2.7), 7.)) for a, b in zip(hi, lo)]; T = [min(t, 7+b) for t, b in zip(np.convolve(np.pad(T, 1, mode='edge'), (.25, .5, .25), 'valid'), lo)]
        for j in range(m):
            a, b = P[j], P[j+1]; s = Front(a, (b-a)/max(np.hypot(*(b-a)), 1e-6), float(np.hypot(*(b-a))), 0., None); s.o = np.array((s.d[1], -s.d[0])); s.y = min(lo[j], lo[j+1])-.4
            if not W.contains(LineString([a, b])) or len(H.query(LineString([a, b]).buffer(.5), predicate='intersects')): continue
            t = max(T[j], T[j+1])-s.y; stones(k, s, 0, s.L, 0, t, .02, abs(i+j) % 100000, C, 1.3, .46); n += 1; back = [min(max((T[q]-hi[q])/.5, 1.2), 7.) for q in (j, j+1)]; strip = Polygon([tuple(a), tuple(b), tuple(b-N[j+1]*back[1]), tuple(a-N[j]*back[0])])
            if len(H.query(strip, predicate='intersects')): back = [.5, .5]
            A, B = (a[0], s.y+t, a[1]), (b[0], s.y+t, b[1]); ea, eb = a-N[j]*back[0], b-N[j+1]*back[1]; Ya, Yb = (k.ground(*e)-.1 if back[0] > .6 else s.y for e in (ea, eb)); k.quad(A, B, (eb[0], Yb, eb[1]), (ea[0], Ya, ea[1]), (.25, .30, .12) if back[0] > .6 else C[1])
            for p, y, e, q in ((A, lo[j], ea, Ya), (B, lo[j+1], eb, Yb)): k.tri(p, (p[0], y-.4, p[2]), (e[0], q, e[1]), C[3]); k.tri((e[0], q, e[1]), (p[0], y-.4, p[2]), (e[0], y-.4, e[1]), C[3])
            if j % 3 == 1 and t > 2.7 and s.L > 2.6:
                y = max(lo[j], lo[j+1])-s.y; k.arch(s, s.L/2, y, 1.6, 2.15, (.20, .15, .10) if (i+j) % 2 else (.15, .19, .16), (.66, .61, .50), .24, .1, 8, sill=False); k.box(s, s.L/2-.03, s.L/2+.03, y, y+1.9, .1, .2, DARK); d += 1
    if n: print('quarry walls: pieces', n, 'cellar doors', d)

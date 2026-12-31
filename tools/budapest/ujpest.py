"""Újpest, Rákospalota, Pestújhely, Újpalota, Káposztásmegyer: town hall, water tower, synagogue, Queen of Heaven, Reformed church and market of Újpest; the great Catholic church, the Lutheran church with its dome and the synagogue of Rákospalota; the churches of Pestújhely, Újpalota and Káposztásmegyer; the water-tower house. Only outer blocks: +5-2, +6-2, +6-3, +7-1, +7-2.
Mapped: all outlines; Queen of Heaven: tower 54 m with a roof of 15 m, nave 32 m; Pestújhely: tower 20 m, nave 12.9 m, aisles 10.5 m; the water-tower house with its tank 78 m.
Published: the water tower 56.8 m (welovebudapest.com), its water 40 m above the street; the map's 27 m do not fit its proportions.
From free photographs, only looked at: forms, colours, order of windows, gables and towers; all other heights measured on them against the mapped widths.
Guessed: the backs, the corner of the church in Újpalota where the bell frame stands, the inside of the market's roof."""
import math
import numpy as np, shapely
from shapely.geometry import Point, Polygon, box
from kit import Front, Kit, GLASS, DARK, PALE, STONE, WHITE, GOLD, IRON
from outerpest import area, disc, frame, steps
from rozsadomb import around, pieces, tall
from obuda import prism
from southpest import body, clock, eight, louvres, open_side, top
HALL, QUEEN, SYN, REF, MARKET, WATER, RPC, RPL, RPS, PUC, UPC, UPT, HOLY = 1764049, 122607244, 126654178, 131232328, 423095860, 120176561, 120137113, 120137114, 189899298, 306849087, 53766991, 46971671, 1766644
PLAIN = {HALL, QUEEN, SYN, REF, MARKET, WATER, RPC, RPL, RPS, PUC, UPC, UPT, HOLY}
FRONT = {HALL: ((2636.4, -7224.5), (2623.6, -7170.3)), QUEEN: ((2499.8, -7215.1), (2505.6, -7239.9)), SYN: ((2116.9, -7210.8), (2112.5, -7193.7)), REF: ((2628., -7273.5), (2614.4, -7276.6)), MARKET: ((2407.2, -7308.3), (2384.4, -7227.9)), RPC: ((4859.1, -7301.4), (4873.8, -7322.)), RPL: ((5137.4, -7126.9), (5152.3, -7146.9)), RPS: ((5031.1, -7001.7), (5038., -7010.5)),
         PUC: ((5221., -4125.2), (5202.1, -4133.8)), UPC: ((6197.7, -4882.), (6203., -4888.4)), UPT: ((6456.9, -5233.2), (6456.5, -5220.7)), HOLY: ((4173.4, -9427.1), (4160.5, -9427.1))}
TOWER = (3868., -7223.5); COPPER, SLATE, GREEN = (.42, .58, .52), (.26, .27, .31), (.17, .27, .18)


# ---------------------------------------------------------------- on the map
def prepare(final):
    zone = {QUEEN: (-1, 27, -49, 6), PUC: (-1, 22, -33, 2), UPT: (-1, 23.5, -29, 1)}; zone = {i: area(frame(*FRONT[i]), *z) for i, z in zone.items()}; gone, whole = set(), {}
    for i, z in zone.items():      # these three are mapped in parts: put them together again
        E = [it for it in final if it['id'] == i or it['part'] and z.contains(it['g'].centroid)]
        if E: whole[i] = shapely.union_all([it['g'].buffer(.06, join_style='mitre') for it in E]).buffer(-.05, join_style='mitre'); gone |= {it['id'] for it in E}; final.append({**E[0], 'id': i, 'part': False, 't': {'building': 'church', 'amenity': 'place_of_worship', 'name': {QUEEN: 'Egek Királynéja-templom', PUC: 'Keresztelő Szent János-templom', UPT: 'Víztoronyház'}[i]}, 'g': whole[i]})
    out = []
    for it in final:
        i, t, P = it['id'], it['t'], it['g']
        if i in gone and not (i in whole and P is whole[i]) or i == WATER: continue
        if i not in FRONT: out.append(it); continue
        f = frame(*FRONT[i]); bare = {k: v for k, v in t.items() if not k.startswith(('building:l', 'height', 'roof:', 'building:m', 'building:c'))}; left = P
        def put(a, wall, roof=0, shape='flat', kind='church', **q):
            nonlocal left
            g = left.intersection(a) if a is not None else left; left = left.difference(a.buffer(.03)) if a is not None else Polygon()
            for s in pieces(g): out.append({**it, 'g': s, 'part': False, 't': {**bare, 'building': kind, 'height': str(wall+roof), 'roof:height': str(roof), 'roof:shape': shape, **{k.replace('_', ':'): v for k, v in q.items()}}})
        if i == HALL: W = dict(kind='public', building_colour='#e2dccb', roof_colour='#2f6b4c', building_levels='3'); put(area(f, 0, 55.8, -14.6, 1), 16.4, **W); put(area(f, 0, 55.8, -34, -22.4), 16.4, **W); put(None, 16.4, **W)
        elif i == QUEEN: W = dict(building_colour='#d9c79a', roof_colour='#a8563c'); put(area(f, 9.6, 15.9, -1.6, 5), 39, **W); put(area(f, 6.1, 19.4, -39.8, -1.6), 25, 7, 'gabled', **W); put(area(f, -.5, 26, -39.8, .5), 18.2, **{**W, 'roof_colour': '#77736d'}); put(None, 21, 6, 'hipped', **W)
        elif i == SYN: W = dict(kind='synagogue', building_colour='#a59a84', roof_colour='#7a6a60'); put(area(f, -.2, 4.4, -4.3, .3), 13., **W); put(area(f, 13.3, 18, -4.3, .3), 13., **W); put(None, 10.6, 3., 'gabled', **W)
        elif i == REF: W = dict(building_colour='#d8b48e', roof_colour='#7a5a4c'); put(area(f, 5.0, 9.2, -6.6, -2.4), 20.6, **W); put(area(f, -1, 14.2, -31.8, .4), 8.4, 3.4, 'gabled', **W); put(None, 5.4, 3., 'hipped', 'yes', **W)
        elif i == MARKET: W = dict(kind='retail', building_colour='#dcdcd8', roof_colour='#a9a79f'); put(area(f, 22, 62, -45, -12), 15.2, **W); put(None, 8.6, **W)
        elif i == RPC: W = dict(building_colour='#6d5a45', roof_colour='#45444a'); put(area(f, 8.85, 15.6, -5.2, 2), 22, **W); put(area(f, -.2, 25.5, -8.85, .1), 13.6, 4.4, 'gabled', **W); put(area(f, 6.6, 19., -33.2, -8.8), 13.6, 4.2, 'gabled', **W); put(area(f, -5, 30.5, -45.2, -33.2), 13.6, 5., 'gabled', **W); put(area(f, 5, 20, -61, -45.2), 12., 3.6, 'hipped', **W); put(None, 7.6, **W)
        elif i == RPL:
            W = dict(building_colour='#c4c0b6', roof_colour='#8a9396'); [put(area(f, u-2.2, u+2.2, e-2.2, e+2.2), h, **W) for u, e, h in ((2.2, -2.2, 17.6), (22.7, -2.2, 17.6), (2.2, -17.5, 12.4), (22.7, -17.5, 12.4))]; put(area(f, -.5, 25.5, -20.4, .5), 9.4, **W); put(area(f, 6, 19, -29, -19), 7.4, **W); put(area(f, -14.2, 0, -8.5, -2), 3.4, **W); put(None, 4.2, 1.2, 'hipped', **W)
        elif i == RPS: W = dict(kind='synagogue', building_colour='#cbb078', roof_colour='#8a5c48'); put(area(f, -.1, 3.1, -4.2, .3), 10.8, **W); put(area(f, 8.1, 11.4, -4.2, .3), 10.8, **W); put(area(f, -.2, 11.4, -7.4, .1), 10.2, **W); put(area(f, -5, 16.4, -7.4, -1), 2.6, **W); put(area(f, -3.5, 15.6, -29.5, -7.4), 5.2, 4.6, 'gabled', **W); put(None, 6., **W)
        elif i == PUC: W = dict(building_colour='#dccfc8', roof_colour='#5d5653'); put(area(f, -.3, 6.1, -29, -22.5), 18.3, **W); put(area(f, 5.2, 15.7, -.1, 1.6), 3.6, **W); put(area(f, 4.9, 15.9, -28.5, .1), 9.7, 3.2, 'gabled', **W); put(area(f, 5, 15.9, -33, -28.4), 8.6, 2.4, 'hipped', **W); put(None, 5.2, **W)
        elif i == UPC: W = dict(building_colour='#cdbb98', roof_colour='#8f8c85'); put(area(f, 29.8, 36, 23, 28.6), 16.4, **W); put(area(f, 12.6, 36, 23, 48), 13., **W); put(None, 4.4, **W)
        elif i == UPT: W = dict(kind='apartments', building_colour='#b7b3a8', building_levels='19'); put(area(f, -1, 23, -20.1, -10), 65, **W); put(area(f, -1, 17.1, -24.8, -5.2), 67, **W); put(None, 60, **W)
        elif i == HOLY: W = dict(building_colour='#dcbc5c', roof_colour='#b0603a', roof_material='roof_tiles'); put(area(f, -5.2, 19, -20.2, 1), 3.4, 8.4, 'pyramidal', **W); put(None, 3.6, 4.6, 'gabled', 'public', **W)
    final[:] = out


def clear(g):
    F = {i: frame(*FRONT[i]) for i in FRONT}
    return shapely.union_all([area(F[HALL], 8, 48, 0, 16), area(F[HALL], 6, 50, -50, -32), area(F[QUEEN], -2, 28, 0, 24), area(F[SYN], -2, 20, 0, 10), area(F[REF], -2, 16, 0, 14), area(F[MARKET], 0, 84, 0, 10), area(F[RPC], 0, 26, 0, 20), area(F[RPL], -2, 27, 0, 14), area(F[RPS], -5, 17, 0, 10), area(F[PUC], -1, 22, 0, 14), area(F[UPC], 24, 44, 14, 24), area(F[HOLY], -4, 18, 0, 9), Point(TOWER).buffer(15)])
def build(g):
    k = Kit(g); n0 = len(k.sink.v)
    for part in (cityhall, queen, synagogue, calvin, market, tower, palota, lutheran, templom, pestujhely, transfiguration, highrise, trinity): part(k)
    if len(k.sink.v) > n0: print('Újpest and Rákospalota: tris', (len(k.sink.v)-n0)//3)
def seen(k, i, u=0.):      # the frame of a front with its foot on the ground
    if i not in k.at: return None
    f = frame(*FRONT[i]); f.y = k.ground(*f(u or f.L/2, 0, 3)[::2])-.1; return f
def diaper(k, s, u0, u1, y0, y1, step, e, col, w=.1):      # lozenges of darker brick: slanting lines cut off at a rectangle
    H = y1-y0
    for a in np.arange(u0-H, u1, step):
        p, q = max(a, u0), min(a+H, u1)
        if q-p > .2: k.beam(s(p, y0+p-a, e), s(q, y0+q-a, e), w, .03, col); k.beam(s(u0+u1-p, y0+p-a, e), s(u0+u1-q, y0+q-a, e), w, .03, col)
def onion(k, p, r, col, h=1.): k.turned(p[0], p[2], p[1], [(r*.72, 0), (r*.62, .5*h), (r*.7, .75*h), (r, 1.6*h), (r*1.02, 2.2*h), (r*.72, 3.*h), (r*.24, 3.7*h), (.05, 4.4*h)], col, 8)


# ---------------------------------------------------------------- Újpest town hall, 1900: white stone and red brick, green roofs round two courts, two pointed turrets
BRICK = (.54, .33, .26)
def cityhall(k):
    f = seen(k, HALL)
    if not f: return
    W, S, T = (.86, .83, .75), (.78, .74, .66), (.90, .88, .82); y, L = 16.4, 55.7
    for P, r in k.at[HALL]: k.blank(r)
    X = area(f, 0, 55.7, -32.7, 0); COURT = (area(f, 11.5, 23.1, -22.4, -14.6), area(f, 32.7, 44.9, -22.4, -14.6)); k.walls(X, f.y-1.2, f.y+y, W, .06); k.cornice(X, f.y+y-.9, .5, .7, S); k.cornice(X, f.y+5.5, .35, .25, S)
    for C in COURT:
        for s in k.sides(C, f.y, 3.): c = Front(s(s.L, 0, 0)[::2], -s.d, s.L, f.y); k.panel(c, 0, s.L, 0, y, .05, W); n = round(s.L/2.9); [k.window(c, (j+.5)*s.L/n, v, 1.2, 1.9, GLASS, S, .1, .1) for j in range(n) for v in (1.6, 6.9, 11.6)]
    def roof(Q, h): [k.quad(*[f(u, y+v, e) for u, e, v in q], GREEN) for q in Q]
    h, o = 6., .5; A, B, C, D = (-o, o), (L+o, o), (L+o, -32.7-o), (-o, -32.7-o); a, b, c, d = (5.8, -7.3), (L-5.4, -7.3), (L-5.4, -27.5), (5.8, -27.5); i0, i1, i2, i3 = (11.5, -14.6), (44.9, -14.6), (44.9, -22.4), (11.5, -22.4)
    roof([[(*p, 0), (*q, 0), (*s, h), (*t, h)] for p, q, s, t in ((A, B, b, a), (B, C, c, b), (C, D, d, c), (D, A, a, d), (i0, i1, b, a), (i1, i2, c, b), (i2, i3, d, c), (i3, i0, a, d))], h); k.saddle(f, 23.1, 32.7, -27., -8., y, 4.6, GREEN, 'e')
    for u, e in ((8, -7.3), (20, -7.3), (36, -7.3), (47, -7.3), (14, -27.5), (28, -27.5), (42, -27.5), (5.8, -17), (50.3, -17)): k.box(f, u-.7, u+.7, y+h-1.2, y+h+1.3, e-.4, e+.4, BRICK, True)
    def bays(s, skip=()):
        n = max(round(s.L/3.95), 1); w = s.L/n
        for j in range(n+1):      # brick between the windows, its edges toothed with white stone
            u = min(max(j*w, .55), s.L-.55)
            if any(p < u < q for p, q in skip): continue
            [k.box(s, u-v, u+v, 6.+m*.6, 6.+m*.6+.57, 0, .1, BRICK) for m in range(16) for v in ((.95, .62)[m % 2],)]
        for j in range(n):
            u = (j+.5)*w
            if any(p < u < q for p, q in skip): continue
            k.arch(s, u, .9, 1.9, 3.4, GLASS, T, .5, .12, 12, bars=1); [k.arch(s, u+v, 6.9, .72, 2.5, GLASS, T, .16, .12) for v in (-.48, .48)]; k.box(s, u-.55, u+.55, 9.9, 11.1, 0, .14, T); [k.window(s, u+v, 11.7, .74, 2., GLASS, T, .12, .12) for v in (-.48, .48)]
        [k.panel(s, 0, s.L, v, v+.05, .08, S) for v in np.arange(.6, 5.4, .6)]; [k.box(s, u-.16, u+.16, y-1.6, y-.9, 0, .5, T) for u in np.arange(.4, s.L, .8)]; [k.box(s, u-.25, u+.25, y, y+.9, .1, .6, T) or k.spike(*[s(u, 0, .35)[q] for q in (0, 2)], s.y+y+.9, .9, T, .2) for u in np.linspace(.4, s.L-.4, max(n//3, 1)+1)]
    def dress(s, u, w, h): k.box(s, u-w/2, u+w/2, 5.8, y+.1, 0, .28, W); k.gable(s, u, y, w+.5, h, W, -.5, .4, T); disc(k, s, u, y+h*.35, .55, .46, S, 14); [k.spike(*[s(u+v, 0, 0)[q] for q in (0, 2)], s.y+y+z, 1.5, T, .22) for v, z in ((-w/2, .2), (0, h), (w/2, .2))]; [k.arch(s, u+v, z, .85, q, GLASS, T, .2, .32) for v in (-.6, .6) for z, q in ((7., 3.), (11.4, 3.2))]
    F = Front(f(0, 0, .06)[::2], f.d, L, f.y, f.o); B = Front(f(L, 0, -32.76)[::2], -f.d, L, f.y, -f.o); m = L/2; bays(F, ((m-9.6, m+9.6), (2.5, 7.8), (L-7.8, L-2.5))); bays(B, ((m-3.4, m+3.4),)); [dress(F, u, 4.6, 4.2) for u in (5.2, L-5.2)]; dress(B, m, 6., 4.6)
    for s in (F.turned(L, 0, 1), F.turned(0, 0, -1)): u0 = 0 if X.buffer(.2).contains(Point(s(3, 0, -.5)[::2])) else -32.7; bays(Front(s(u0, 0, 0)[::2], s.d, 32.7, f.y, s.o))
    k.box(F, m-7.6, m+7.6, 0, y+1.6, 0, .9, W); G = k.moved(F, .9); k.box(G, m-7.6, m+7.6, y+1.2, y+2.1, -1., .5, T, True)      # the middle: three tall windows between two turrets
    for v in (-4.6, 0, 4.6): k.arch(G, m+v, 9.6, 2.9, 5.6, GLASS, T, .4, .1, 14, bars=3); k.window(G, m+v, 6.2, 2.6, 2.5, GLASS, T, .2, .1); [k.panel(G, m+v+j, m+v+j+.08, 6.2, 8.7, .16, T) for j in (-.5, .5)]
    [k.box(G, m+v-.55, m+v+.55, 6., y+.6, 0, .12, BRICK) for v in (-2.3, 2.3)]; [k.arch(G, m+v, .8, 1.9, 3.4, GLASS, T, .5, .1, 12) for v in (-4.8, 4.8)]; k.balustrade(G, m-7., m+7., 9., 1., .9, T); k.box(G, m-7., m+7., 8.8, 9., 0, 1.1, S); k.box(G, m-2.3, m+2.3, 0, 5.6, 0, 2.2, W); k.arch(k.moved(G, 2.2), m, .3, 2.3, 3.9, (.12, .09, .07), T, .55, .06, 14, sill=False); k.balustrade(G, m-2.2, m+2.2, 5.6, 2., .9, T); steps(k, k.moved(G, 2.2), m-2.4, m+2.4, 0, .4, 1.6, .1, STONE, 3)
    for v in (-8.6, 8.6): p = F(m+v, 0, .3); k.turned(p[0], p[2], f.y, [(1.75, 0), (1.75, 5.6), (1.5, 5.8), (1.5, 18.6), (1.9, 19.), (1.9, 19.8)], W, 8, math.pi/8); [k.turned(p[0], p[2], f.y+z, [(1.54, 0), (1.54, q)], BRICK, 8, math.pi/8) for z, q in ((6.4, 2.4), (10., 1.2), (13.4, 1.6))]; k.turned(p[0], p[2], f.y+19.8, [(1.95, 0), (1.3, 1.8), (.75, 4.4), (.08, 8.6)], (.13, .22, .20), 8, math.pi/8); k.spike(p[0], p[2], f.y+28.2, 1.2, GOLD, .16); [k.arch(around(p[0], p[2], a*math.pi/4, 1.4, f.y), 0, 15.6, .6, 1.9, GLASS, T, .12, .12) for a in range(8)]
    k.box(B, m-3., m+3., 3.6, 4., 0, 3.2, T, True); [k.pillar(B, m+v, 0, 3.6, .22, 2.9, T, 8) for v in (-2.6, 2.6)]; k.arch(B, m, .2, 2.2, 3.2, (.24, .16, .11), T, .3, .12)


# ---------------------------------------------------------------- Queen of Heaven, 1881: a row of gables along the aisles, one slender tower before the front
def queen(k):
    f = seen(k, QUEEN, 12.7)
    if not f: return
    W, T, R, G = (.83, .75, .56), (.74, .66, .48), (.55, .31, .23), (.46, .45, .43); Q = tall(k, QUEEN); V = 18.2
    for P, r in Q: k.blank(r); y, h = r['y'], r['h']; k.walls(P, f.y-1., y+h-.02, W, .04); k.walls(P, f.y-1., f.y+1.4, (.74, .72, .66), .14)
    for s, m in ((Front(f(0, 0, 0)[::2], -f.o, 39.8, f.y, -f.d), -1), (Front(f(25.5, 0, -39.8)[::2], f.o, 39.8, f.y, f.d), 1)):
        w = 5.3
        for j in range(7):
            u = .9+(j+.5)*w if m < 0 else 39.8-.9-(j+.5)*w; k.gable(s, u, V, w-.1, 4.8, W, -.4, .1, T); k.saddle(s, u-w/2, u+w/2, -6., 0, V, 4.7, G, 'e'); k.arch(s, u, 5., 1.5, 8.6, (.19, .21, .23), T, .3, .1, 10, True); disc(k, s, u, V+1.5, .6, .14, T, 14); disc(k, s, u, V+1.5, .42, .18, GLASS, 14); p = s(u, V+4.8, 0); k.spike(p[0], p[2], p[1], 1.5, T, .3)
        for j in range(8): u = .9+j*w if m < 0 else 39.8-.9-j*w; k.box(s, u-.4, u+.4, 0, 15.5, 0, 1., W); k.quad(s(u-.45, 15.5, 1.05), s(u+.45, 15.5, 1.05), s(u+.45, 17.4, 0), s(u-.45, 17.4, 0), G); k.box(s, u-.3, u+.3, 15.5, V+1.4, -.1, .5, T); p = s(u, V+1.4, .2); k.squared(s, u, V+1.4, .2, [(.35, 0), (.02, 1.5)], T)
    for u in (3., 22.5): k.gable(f, u, V, 6., 4.8, W, -.4, .1, T); k.saddle(f, u-3., u+3., -6., 0, V, 4.7, G, 'e'); [k.arch(f, u+v, 6., 1.1, 6., (.19, .21, .23), T, .25, .1, 10, True) for v in (-1.2, 1.2)]; disc(k, f, u, 14.6, .8, .12, T, 16); disc(k, f, u, 14.6, .55, .16, GLASS, 16); k.arch(f, u, .4, 1.6, 3.4, (.28, .19, .13), T, .3, .1, 10, True, sill=False)
    for P, r in Q[1:]:
        for s in k.sides(P, f.y, 3.):
            low = open_side(k, QUEEN, s, P); t = r['y']+r['h']-f.y
            if s.o @ f.o < .3 and low < 1 and (np.array(s(s.L/2, 0, 0)[::2])-f.a) @ f.o < -40.5: k.arch(s, s.L/2, 5., min(1.6, s.L*.35), 11., (.19, .21, .23), T, .3, .1, 10, True); [k.box(s, u-.35, u+.35, 0, t-3., 0, .8, W) for u in (.2, s.L-.2)]
    C, D, h, H = 12.75, 1.55, 3.05, 39.
    for s in k.faces(f, C, 0, D, h):
        lo = 0 if s.o @ f.o > -.9 else 30
        for v in (8.4, 17.4, 25., 34.5): v > lo and k.box(s, -h-.25, h+.25, v, v+.4, 0, .5, T)
        for m in (-1, 1): k.box(s, *sorted((m*(h+.55), m*(h-.75))), lo, 25., -.3, .55, W); k.box(s, *sorted((m*(h+.3), m*(h-.6))), max(lo, 25.), H, -.3, .3, W); k.squared(s, m*(h-.05), H, 0, [(.45, 0), (.45, 1.6), (.02, 3.8)], T)
        louvres(k, s, 0, 26.2, 1.7, 7.4, T, True); k.gable(s, 0, H-3.6, 5.2, 6.4, W, -1., .3, T); clock(k, s, H-1.6, 1.05, T); k.arch(s, 0, 18.6, 1.1, 4.6, DARK, T, .2, .1, 10, True)
        if s.o @ f.o > .9: k.gable(s, 0, 5.6, 5., 4.4, W, 0, 1.2, T); k.box(s, -2.5, 2.5, 0, 5.6, 0, 1.2, W); G2 = k.moved(s, 1.2); [k.arch(G2, 0, .4, w, z, c, T, .25, e, 12, True, sill=False) for w, z, c, e in ((3.2, 5.8, T, .06), (2.2, 4.8, (.22, .14, .09), .14))]; k.arch(s, 0, 10., 2., 5.6, (.19, .21, .23), T, .3, .1, 12, True); steps(k, G2, -2.4, 2.4, 0, .4, 1.4, .1, STONE, 3)
    p = eight(k, f, C, H, D, 3., 15., COPPER); k.spike(p[0], p[2], p[1]+14.7, 1.4, GOLD, .22); k.cross(p[0], p[2], p[1]+15.6, 1.7, f.d, GOLD)


# ---------------------------------------------------------------- Újpest synagogue, 1886: pale brick with red lozenges, cream frames, two onion domes; the Reformed church; the market of 2018; the water tower of 1912
def synagogue(k):
    f = seen(k, SYN)
    if not f: return
    B, R, C = (.66, .60, .50), (.50, .32, .26), (.86, .80, .64); Q = tall(k, SYN)
    for P, r in Q: k.blank(r); k.walls(P, f.y-1., r['y']+r['h']-.02, B, .04); k.walls(P, f.y-1., f.y+1.1, (.62, .52, .46), .12)
    for s in (Front(f(0, 0, 0)[::2], -f.o, 38., f.y, -f.d), Front(f(17.7, 0, -38.)[::2], f.o, 38., f.y, f.d)):
        front_at = 0 if s.d @ f.o < 0 else 33.7; u0, u1 = (4.4, 38.) if not front_at else (0, 33.6); diaper(k, s, u0, u1, 1.2, 10.1, 1.15, .06, R); k.box(s, u0, u1, 10.1, 10.6, 0, .4, C)
        for j in range(7): u = u0+(j+.5)*(u1-u0)/7; k.box(s, u-1., u+1., 1.5, 9.4, 0, .1, C); [k.arch(s, u, v, 1.15, z, (.17, .19, .21), C, .22, .14) for v, z in ((1.9, 2.8), (6., 3.2))]; k.box(s, u-.75, u+.75, 4.9, 5.7, 0, .15, R)
        k.box(s, *((0, 4.3) if not front_at else (33.7, 38.)), 12.4, 13., 0, .45, C); [k.box(s, *((0, 4.3) if not front_at else (33.7, 38.)), v, v+.2, 0, .1, R) for v in np.arange(1.4, 8., .62)]
    m = f.L/2; k.gable(f, m, 10.6, 9.2, 3.2, B, -.5, .12); diaper(k, f, 4.5, 13.2, 1.2, 10.9, 1.05, .1, R); [k.beam(f(m+a*4.7, 10.7, .3), f(m+a*.7, 13.7, .3), .5, .6, C) for a in (-1, 1)]; [k.box(f, m+a*(4.5-j*.55)-.16, m+a*(4.5-j*.55)+.16, 10.+j*.41, 10.5+j*.41, 0, .3, C) for a in (-1, 1) for j in range(8)]
    k.box(f, m-.95, m+.95, 13.3, 14.9, -.4, .4, C, True); [k.arch(f, m+a*.32, 14.9, .55, .85, (.42, .42, .42), C, .06, .3) for a in (-1, 1)]; k.arch(f, m, .3, 4.4, 9.2, C, C, .3, .12, 16, sill=False); disc(k, f, m, 7.3, 1.35, .2, (.74, .67, .50), 24); disc(k, f, m, 7.3, 1.12, .24, (.13, .16, .20), 24); [k.beam(f(m+1.1*math.cos(a), 7.3+1.1*math.sin(a), .28), f(m-1.1*math.cos(a), 7.3-1.1*math.sin(a), .28), .05, .04, C) for a in np.arange(6)*math.pi/6]; k.box(f, m-1.7, m+1.7, 4.8, 5.6, .1, .22, (.80, .74, .58)); k.arch(f, m, .3, 2.4, 3.9, (.27, .18, .13), C, .3, .24, 14, sill=False); steps(k, f, m-1.8, m+1.8, 0, .4, 1.5, .1, STONE, 3)
    for u in (2.15, f.L-2.15):
        k.box(f, u-2.2, u+2.2, 12.2, 13., -.1, .5, C); [k.box(f, u+v-.14, u+v+.14, 11.7, 12.2, 0, .35, C) for v in np.arange(-1.9, 2., .54)]; [k.box(f, u-2.1, u+2.1, v, v+.2, 0, .1, R) for v in np.arange(1.3, 8., .62)]; [k.box(f, u+v-.2, u+v+.2, 8.2, 12., 0, .16, C) for v in (-1.95, -.95, .95, 1.95)]; k.box(f, u-2.1, u+2.1, 8., 8.4, 0, .2, C); [k.arch(f, u, v, 1.5, z, (.17, .19, .21), C, .28, .14, 12) for v, z in ((5.6, 3.6), (1.6, 3.))]
        p = f(u, 13., -2.15); onion(k, p, 1.45, (.36, .38, .39)); k.spike(p[0], p[2], p[1]+4.3, 1.1, GOLD, .24)
def calvin(k):
    f = seen(k, REF, 7.)
    if not f: return
    W, C, T = (.82, .67, .51), (.86, .83, .75), (.74, .58, .43); Q = body(k, REF, f, W, C, (.60, .56, .50), 1.4, 4.4, skip=(1,)); m = 7.1
    k.box(f, .2, 13.8, 7., 8.5, 0, 1.9, W, True); k.gable(f, m, 8.5, 14.2, 2.9, W, -.4, 1.9, C); k.box(f, .1, 14., 8.3, 8.6, 0, 2.2, C); k.saddle(f, 0, 14.2, -2., 1.9, 8.5, 2.9, (.45, .32, .26), 'e')
    for v in (-4.7, -1.6, 1.6, 4.7): k.pillar(f, m+v, .4, 6.5, .42, 1.4, C, 12); k.box(f, m+v-.55, m+v+.55, 6.7, 7., .85, 1.95, C, True)
    k.box(f, .2, 13.8, 0, .4, 0, 2.2, STONE, True); k.arch(f, m, .4, 1.9, 4.4, (.28, .19, .13), C, .3, .1); [k.arch(f, m+v, 1.6, 1.3, 3.8, GLASS, C, .22, .1) for v in (-4.2, 4.2)]; h = 2.05; k.box(f, m-3.6, m+3.6, 8.4, 12.6, -7., -1.9, W, True); H = 20.6
    for s in k.faces(f, m, 0, -4.5, h):
        for v in (12.6, 17.2, H-.4): k.box(s, -h-.15, h+.15, v, v+.35, 0, .35, C)
        louvres(k, s, 0, 13.6, 1.1, 2.8, C); disc(k, s, 0, 18.6, .6, .1, C, 16); disc(k, s, 0, 18.6, .45, .14, DARK, 16); [k.box(s, *sorted((a*h, a*(h-.4))), 12.6, H, 0, .12, C) for a in (-1, 1)]
    k.squared(f, m, H, -4.5, [(2.5, 0), (2.3, .3), (1.1, 1.6), (.06, 8.4)], (.52, .56, .58)); p = f(m, H+8.2, -4.5); k.spike(p[0], p[2], p[1], 1.5, GOLD, .28)
def market(k):
    f = seen(k, MARKET, 42.)
    if not f: return
    W, G, J = (.88, .88, .86), (.13, .19, .30), (.72, .72, .70)
    for P, r in k.at[MARKET]:
        k.blank(r); y, h = r['y'], r['h']; k.walls(P, f.y-1., y+h, W, .05)
        for s in k.sides(P, f.y, 6.):
            if h > 12: k.panel(s, .4, s.L-.4, 9.2, h-.4, .12, G); [k.panel(s, u, u+.1, 9.2, h-.4, .16, (.30, .35, .44)) for u in np.arange(.4, s.L-.3, 1.6)]
            elif s.o @ f.o < .9: k.panel(s, .3, s.L-.3, .3, 3.2, .12, (.22, .26, .30)); [k.panel(s, u, u+.05, 3.4, h, .1, J) for u in np.arange(3., s.L, 3.)]
    prism(k, f, [(.1, 3.4), (83.6, 3.4), (83.6, 11.6), (22., 8.4), (.1, 8.4)], -.3, .6, W); k.box(f, .1, 83.6, 0, 3.4, 0, .1, (.16, .19, .22)); [k.panel(f, u, u+.12, 0, 3.4, .14, (.60, .62, .63)) for u in np.arange(.4, 83.4, 2.6)]; [k.panel(f, u, u+.05, 3.4, 8.2, .66, J) for u in np.arange(4., 83., 4.)]; prism(k, f, [(22., 8.6), (62., 8.6), (62., 17.4), (44., 15.6), (22., 10.4)], -13., -11.8, G); k.beam(f(22., 10.6, -12.), f(44., 15.8, -12.), .5, 1.4, W); k.beam(f(44., 15.8, -12.), f(62., 17.6, -12.), .5, 1.4, W); [k.beam(f(u, 8.6, -11.7), f(u, 10.4+min(u-22, 22)*.236+max(u-44, 0)*.1, -11.7), .1, .1, (.42, .47, .55)) for u in np.arange(24., 62., 2.)]
    for j in range(9): u, e = 26+(j % 3)*12., -20-(j//3)*8.; k.box(f, u, u+5., 15.2, 16.9, e-2.4, e, (.70, .72, .72), True)
def tower(k):
    x, z = TOWER
    if not k.g['WORLD'].contains(Point(x, z)): return
    y = k.ground(x, z)-.2; S, T, D = (.66, .63, .58), (.72, .69, .64), (.12, .12, .13); k.turned(x, z, y, [(9., 0), (8.6, 1.6), (8.3, 2.), (7.1, 22.), (6.7, 29.), (7.1, 29.4), (7.1, 30.2), (6.9, 30.6), (7.4, 32.4), (9.4, 34.6), (9.9, 35.), (9.9, 35.8), (9.5, 36.), (9.5, 43.), (10.2, 43.6), (10.2, 44.2), (8.8, 44.4)], S, 40)
    k.turned(x, z, y+44.2, [(10.1, 0), (8.2, 1.4), (5.6, 4.6), (4., 7.2), (4.1, 7.5), (2.6, 9.4), (1., 10.8), (.7, 11.6), (.1, 11.9)], COPPER, 32); k.spike(x, z, y+55.9, .9, IRON, .3)
    for a in range(8):
        w = a*math.pi/4+.2; s = around(x, z, w, 0., y)
        def leaning(v0, v1, half, out, col): r = lambda v: 8.3-(v-2)*.06+out; k.quad(s(-half, v0, r(v0)), s(half, v0, r(v0)), s(half, v1, r(v1)), s(-half, v1, r(v1)), col)
        leaning(3., 27.5, 1.15, .1, T); [leaning(v, v+3.6, .75, .2, D) for v in (4., 10., 16., 22.)]; disc(k, around(x, z, w, 6.95, y), 0, 28.6, .6, .1, D, 12); q = around(x, z, w+math.pi/8, 0., y); r0, r1 = 8.45, 6.9; k.quad(q(-.6, 0, r0+.5), q(.6, 0, r0+.5), q(.5, 29.4, r1+.35), q(-.5, 29.4, r1+.35), T); [k.quad(q(m*.6, 0, r0+.5), q(m*.5, 29.4, r1+.35), q(m*.5, 29.4, r1-.4), q(m*.6, 0, r0-.4), S) for m in (-1, 1)]
        e = around(x, z, w, 9.45, y); [k.arch(e, v, 37.6, 1.1, 3.2, D, T, .2, .1) for v in (-.8, .8)]; k.box(around(x, z, w+math.pi/8, 9.4, y), -.5, .5, 36., 43.2, 0, .5, T); k.gable(e, 0, 43.8, 3.8, 2.3, COPPER, -2.6, .7); k.arch(e, 0, 43.5, 1., 1.2, D, T, .1, .75)
        [k.box(around(x, z, w+b, 8.2, y), -.2, .2, 32.6, 35., 0, 1.5, T, True) for b in np.arange(4)*math.pi/16]
    s = around(x, z, .9, 8.5, y); k.box(s, -1.8, 1.8, 0, 4.6, -.5, .9, T); k.arch(k.moved(s, .9), 0, .2, 1.8, 3.4, (.22, .17, .13), S, .3, .08)


# ---------------------------------------------------------------- Rákospalota: the great church of dark brick with a tall middle tower; the Lutheran church with its dome and four towers; the old synagogue
def palota(k):
    f = seen(k, RPC, 12.3)
    if not f: return
    B, T, D = (.52, .44, .34), (.80, .76, .67), (.36, .29, .23); Q = body(k, RPC, f, B, T, (.55, .50, .43), 1.3, 4.6, skip=(1, 2, 3)); C, h = 12.2, 3.35; Z = -1.75; H = 22.
    for P, r in Q[1:]:
        for s in k.sides(P, f.y, 6.):
            t = r['y']+r['h']-f.y; open_side(k, RPC, s, P) < t-1 and [k.box(s, u-.2, u+.2, t-1.2, t-.4, 0, .28, T) for u in np.arange(.4, s.L, .8)]
    for u in (4.4, 20.2): [k.arch(f, u+v, 8.4, .85, 2.6, GLASS, T, .18, .1) for v in (-.55, .55)]; k.arch(f, u, 7.9, 2.9, 3.9, D, T, .35, .07, 14); k.arch(f, u, 1.8, 1.6, 4., GLASS, T, .5, .1, 12); [k.box(f, u+v-.35, u+v+.35, 0, 13.2, 0, .35, B) for v in (-3.6, 3.6)]; k.box(f, u-3.6, u+3.6, 7., 7.35, 0, .3, T)
    for s in k.faces(f, C, 0, Z, h):
        lo = 17.5 if s.o @ f.o < -.9 else 0; [v > lo and k.box(s, -h-.1, h+.1, v, v+.4, 0, .45, T) for v in (7., 13.2, 21.6)]; [k.box(s, *sorted((m*(h+.25), m*(h-.75))), lo, 21.6, -.3, .28, B) for m in (-1, 1)]; k.arch(s, 0, 15., 4.2, 5., D, T, .4, .1, 16); [k.arch(s, v, 15.4, .75, 3., GLASS, T, .16, .16) for v in (-1.2, 0, 1.2)]; k.balustrade(s, -2.3, 2.3, 14., .6, .9, T)
        if s.o @ f.o > .9: disc(k, s, 0, 10.4, 1.9, .14, T, 26); disc(k, s, 0, 10.4, 1.55, .2, (.13, .15, .18), 26); [k.beam(s(1.5*math.cos(a), 10.4+1.5*math.sin(a), .26), s(-1.5*math.cos(a), 10.4-1.5*math.sin(a), .26), .1, .06, T) for a in np.arange(6)*math.pi/6]; k.box(s, -3.4, 3.4, 0, 4.4, 0, 1.6, B); G = k.moved(s, 1.6); k.gable(G, 0, 4.4, 7., 4., B, -1.5, .14, T); [k.arch(G, 0, .5, w, y, c, T, .26, e, 16, sill=False) for w, y, c, e in ((4.4, 5.2, D, .1), (3.4, 4.7, T, .16), (2.4, 4.1, (.20, .13, .09), .22))]; [k.arch(G, v, 5.4+(2.4-abs(v))*.5, .36, 1.2, T, T, .06, .2) for v in np.arange(-2., 2.1, .5)]; steps(k, G, -3., 3., 0, .5, 1.8, .1, STONE, 4)
    b = 2.85; k.box(f, C-b, C+b, H, 30., Z-b, Z+b, B, True)
    for s in k.faces(f, C, H, Z, b): k.arch(s, 0, .9, 2.6, 5.6, D, T, .35, .08, 14); [k.arch(s, v, 1.1, .85, 4., (.12, .12, .12), T, .14, .14) for v in (-.58, .58)]; [k.box(s, *sorted((m*b, m*(b-.6))), 0, 8., 0, .22, T) for m in (-1, 1)]; k.box(s, -b-.1, b+.1, 7.3, 7.7, 0, .35, T); k.gable(s, 0, 7.7, 5.9, 4.4, B, -2.4, .2, T); clock(k, s, 9.1, .95, T)
    p = eight(k, f, C, 30.2, Z, 3., 14., (.33, .27, .29)); k.spike(p[0], p[2], p[1]+13.7, 1.6, GOLD, .28)
    for u in (4.9, 19.4): p = f(u, 0, -45.6); k.turned(p[0], p[2], f.y, [(1.2, 0), (1.2, 18.), (1.45, 18.2), (1.45, 18.8)], T, 8); k.turned(p[0], p[2], f.y+18.8, [(1.45, 0), (.06, 6.4)], (.50, .60, .70), 8); k.spike(p[0], p[2], f.y+25., 1., GOLD, .16)
    for e0, u in ((-39.2, -4.5), (-39.2, 30.)): s = Front(f(u, 0, e0)[::2], f.o if u > 0 else -f.o, 0, f.y, f.d*(1 if u > 0 else -1)); k.arch(s, 0, 3., 3.2, 8., (.17, .19, .21), T, .45, .16, 16, bars=2); disc(k, s, 0, 14.6, .9, .2, T, 16); disc(k, s, 0, 14.6, .65, .24, GLASS, 16)
def lutheran(k):
    f = seen(k, RPL, 12.4)
    if not f: return
    W, S, Z = (.70, .68, .62), (.60, .58, .53), (.46, .53, .56)
    for P, r in k.at[RPL]:
        k.blank(r); y, h = r['y'], r['h']; k.walls(P, f.y-1., y+h, W, .04); t = y+h-f.y; k.walls(P, f.y-1., f.y+.9, S, .1); t < 11 and k.cornice(P, y+h-.35, .4, .45, S)
        for s in k.sides(P, f.y, 3.):
            low = open_side(k, RPL, s, P)
            if t > 11 or low > t-1.5: continue
            if t > 9: n = max(round(s.L/2.3), 1); [k.arch(s, (j+.5)*s.L/n, max(2.4, low+.5), .85, 7.9-max(2.4, low+.5), (.16, .19, .22), W, .14, .1) for j in range(n)]
            elif t > 3.7: n = max(round(s.L/2.8), 1); [k.window(s, (j+.5)*s.L/n, 1.1, 1.3, 1.9, GLASS, S, .1, .08) for j in range(n)]
            else: n = max(round(s.L/2.2), 1); [k.arch(s, (j+.5)*s.L/n, .2, 1.5, 2.6, (.16, .16, .16), S, .14, .08, sill=False) for j in range(n)]
    for u, e, H, w in ((2.2, -2.2, 17.6, 4.4), (22.7, -2.2, 17.6, 4.4), (2.2, -17.5, 12.4, 2.9), (22.7, -17.5, 12.4, 2.9)):
        for s in k.faces(f, u, 0, e, 2.2): k.box(s, -2.35, 2.35, H-.4, H+.1, -.2, .4, S); [k.panel(s, v-.21, v+.21, H*.42 if H > 15 else 9.8, H-2., .08, (.14, .15, .16)) for v in (-.95, 0, .95)]; [k.box(s, *sorted((m*1.65, m*1.05)), H+.1, H+w, -.5, 0, W, True) for m in (-1, 1)]; k.box(s, -.22, .22, H+.1, H+w, -.4, -.05, W, True)
        k.squared(f, u, H+w, e, [(1.75, 0), (1.75, .35)], S); p = f(u, H+w+.35, e); k.turned(p[0], p[2], p[1], [(1.6*math.cos(a), 1.5*math.sin(a)) for a in np.linspace(0, 1.5, 7)], (.70, .66, .57), 16); k.cross(p[0], p[2], p[1]+1.4, 2.2 if H > 15 else 1.2, f.d, IRON); [k.squared(f, u, H, e, [(.8, 0), (.8, w)], (.16, .16, .16))]
    p = f(12.45, 9.4, -10.2); k.turned(p[0], p[2], p[1], [(7., 0), (7., 2.4), (7.4, 2.5), (7.4, 2.8)], W, 32); [k.arch(around(p[0], p[2], a*math.pi/10, 6.98, p[1]), 0, .5, .8, 1.5, (.15, .18, .21), S, .12, .1) for a in range(20)]
    k.turned(p[0], p[2], p[1]+2.8, [(7.1*math.cos(a), 6.*math.sin(a)) for a in np.linspace(0, 1.45, 10)], Z, 40); [k.beam((p[0]+7.12*math.cos(a)*math.cos(w), p[1]+2.8+6.02*math.sin(a), p[2]+7.12*math.cos(a)*math.sin(w)), (p[0]+7.12*math.cos(b)*math.cos(w), p[1]+2.8+6.02*math.sin(b), p[2]+7.12*math.cos(b)*math.sin(w)), .07, .07, (.38, .45, .48)) for w in np.arange(20)*math.pi/10 for a, b in zip(np.linspace(0, 1.4, 6), np.linspace(0, 1.4, 6)[1:])]
    q = p[1]+8.7; k.turned(p[0], p[2], q, [(1.3, 0), (1.3, .4)], S, 16); [k.beam((p[0]+.95*math.cos(a), q+.4, p[2]+.95*math.sin(a)), (p[0]+.95*math.cos(a), q+1.9, p[2]+.95*math.sin(a)), .22, .22, W) for a in np.arange(8)*math.pi/4]; k.turned(p[0], p[2], q+1.9, [(1.25, 0), (1.2, .25), (.8, .9), (0, 1.15)], W, 16); k.cross(p[0], p[2], q+3., 1.4, f.d, IRON)
    m = 12.45; k.box(f, m-3.6, m+3.6, 0, 7.6, 0, .5, W); k.arch(f, m, .4, 3., 5.6, (.30, .21, .15), S, .35, .55, 14, sill=False); steps(k, f, m-4., m+4., 0, .5, 2.2, .5, STONE, 4); c = f(-17.4, 0, -13.2); k.turned(c[0], c[2], f.y-.5, [(5., 0), (5., 7.), (5.5, 7.1), (5.5, 7.4), (0, 8.6)], W, 28); k.turned(c[0], c[2], f.y+7.35, [(5.5, 0), (.3, 1.3)], Z, 28); [k.panel(around(c[0], c[2], a*math.pi/14, 5.02, f.y), -.42, .42, 4.8, 6.3, .02, (.15, .18, .21)) for a in range(28)]
def templom(k):
    f = seen(k, RPS)
    if not f: return
    W, B, S, Z = (.79, .68, .46), (.70, .64, .54), (.62, .57, .48), (.48, .55, .59)
    for P, r in k.at[RPS]:
        k.blank(r); y, h = r['y'], r['h']; t = y+h-f.y; k.walls(P, f.y-1., y+h, W, .04); k.walls(P, f.y-1., f.y+1.2, S, .12)
        for s in k.sides(P, f.y, 3.):
            if open_side(k, RPS, s, P) > t-1.5 or t > 9 and s.o @ f.o > .5: continue
            if t > 4: k.box(s, 0, s.L, t-.4, t, 0, .45, S); n = max(round(s.L/3.4), 1); t < 9 and [k.arch(s, (j+.5)*s.L/n, 1.7, 1.2, 2.6, GLASS, S, .16, .08) for j in range(n)]
            else: k.balustrade(s, 0, s.L, 2.6, .1, 1.1, S); k.box(s, 0, s.L, 2.35, 2.6, 0, .25, S)
    m = 5.6; k.gable(f, m, 9.8, 5.2, 2.6, W, -7.4, .06, S); k.box(f, m-.7, m+.7, 12., 13., -.6, .3, S, True); k.box(f, 3.1, 8.1, 9.4, 9.8, 0, .35, S); k.saddle(f, 2.8, 8.4, -9., -.3, 9.7, 2.5, (.45, .32, .26), 'e')
    for u in (1.55, 9.65): k.box(f, u-1.75, u+1.75, 10., 10.8, -4.3, .35, S, True); k.box(f, u-1.55, u+1.55, 0, 10., 0, .3, W); [k.arch(f, u+v, 4., .62, 1.7, GLASS, S, .12, .36) for v in (-.45, .45)]; k.box(f, u-1.1, u+1.1, 3.6, 3.85, .3, .6, S); [k.arch(f, u+v, .7, .5, 1.5, GLASS, S, .1, .36) for v in (-.45, .45)]; k.squared(f, u, 10.8, -1.95, [(1.6, 0), (1.6, .3), (1.25, .7), (1.05, 1.2), (0, 1.4)], Z)
    [k.box(f, u-.25, u+.25, 3., 9.4, 0, .16, W) for u in (3.4, 4.7, 6.5, 7.8)]; disc(k, f, m, 7., .95, .12, S, 22); disc(k, f, m, 7., .72, .18, (.13, .15, .18), 22); [k.beam(f(m+.72*math.cos(a), 7.+.72*math.sin(a), .22), f(m+.72*math.cos(a+math.pi*2/3), 7.+.72*math.sin(a+math.pi*2/3), .22), .07, .04, S) for a in np.arange(6)*math.pi/3+math.pi/6]; [k.arch(f, m+v, 4., .55, 1.7, GLASS, S, .1, .2) for v in (-2., -1.35, -.33, .33, 1.35, 2.)]
    k.box(f, m-.9, m+.9, 8.2, 9.4, 0, .24, S); k.box(f, m-1.7, m+1.7, 0, 2.5, 0, .7, S); k.arch(f, m, 2.3, 2.6, 1.3, W, S, .3, .7, 14, sill=False); [k.window(k.moved(f, .7 if not v else 0), m+v, .25, 1.6 if not v else 1.2, 2.1, (.30, .14, .14), S, .12, .06) for v in (-2.1, 0, 2.1)]; steps(k, f, m-2.2, m+2.2, 0, .3, 2., .7, STONE, 2)


# ---------------------------------------------------------------- Pestújhely, Újpalota, Káposztásmegyer
def pestujhely(k):
    f = seen(k, PUC)
    if not f: return
    W, T, R = (.86, .79, .76), (.76, .70, .67), (.37, .33, .32); Q = tall(k, PUC); C, D, h = 3.05, -25.5, 3.
    for P, r in Q: k.blank(r); y, q = r['y'], r['h']; k.walls(P, f.y-1., y+q-.02, W, .04); k.walls(P, f.y-1., f.y+1., (.60, .56, .53), .12)
    for u0, u1, e0, e1 in ((0, 4.9, -22.5, 0), (15.9, 20.9, -28.5, 0)): a, b = (u0-.4, u1) if u0 < 1 else (u1+.4, u0); k.quad(f(a, 5.1, e0), f(a, 5.1, e1+.3), f(b, 7.9, e1+.3), f(b, 7.9, e0), R); s = [f(u0, 5.2, 0.), f(u1, 5.2, 0.), f(b, 7.9, 0.)]; k.tri(*s, W)
    for s, e1 in ((Front(f(0, 0, 0)[::2], -f.o, 22.5, f.y, -f.d), 22.5), (Front(f(20.8, 0, -28.5)[::2], f.o, 28.5, f.y, f.d), 28.5)): n = round(e1/4.4); [k.arch(s, (j+.5)*e1/n, 1.7, 1.1, 2.8, (.18, .20, .22), T, .16, .08, 10, True) for j in range(n)]; k.box(s, 0, e1, 4.8, 5.1, 0, .35, T)
    for u, m in ((4.9, -1), (15.9, 1)): s = Front(f(u, 0, 0 if m < 0 else -28.5)[::2], -f.o if m < 0 else f.o, 28.5, f.y, f.d*m); [k.box(s, v-.14, v+.14, 9.1, 9.6, 0, .25, T) for v in np.arange(.4, 28., .6)]; k.box(s, 0, 28.5, 9.5, 9.8, 0, .4, T); [k.window(s, v, 8.2, .8, .8, GLASS, T, .1, .06) for v in np.arange(3., 22., 4.4)]
    m = 10.4; k.gable(f, m, 9.7, 11., 3.2, W, -.4, .1, T); disc(k, f, m, 7.6, 1.15, .1, T, 22); disc(k, f, m, 7.6, .9, .14, GLASS, 22); [k.arch(f, m+v, 2., 1., 3., (.18, .20, .22), T, .16, .08, 10, True) for v in (-7.8, 7.8)]; G = k.moved(f, 1.2); k.gable(G, m, 3.6, 10.6, 2., W, -1.3, .1, T); [k.arch(G, m+v, .3, w, y, (.30, .20, .14), T, .26, .1, 12, True, sill=False) for v, w, y in ((-3.2, 1.3, 2.7), (0, 2., 3.9), (3.2, 1.3, 2.7))]; steps(k, G, m-4.4, m+4.4, 0, .3, 1.5, .1, STONE, 2); H = 18.3
    for s in k.faces(f, C, 0, D, h): k.box(s, -h-.1, h+.1, H-3.6, H-3.3, 0, .3, T); [k.box(s, v-.13, v+.13, H-4.1, H-3.6, 0, .25, T) for v in np.arange(-2.8, 2.9, .56)]; [k.arch(s, v, H-2.9, .95, 2.2, (.30, .14, .12), T, .14, .1) for v in (-1.6, 0, 1.6)]; k.box(s, -1.15, 1.15, H-6.9, H-4.6, 0, .1, (.62, .70, .78)); clock(k, k.moved(s, .1), H-5.75, .95, WHITE); k.panel(s, -.28, .28, H-11.6, H-8., .08, DARK)
    k.squared(f, C, H, D, [(3.8, -.1), (3.8, .05), (0, 1.75)], (.42, .24, .20)); p = f(C, H+1.6, D); k.spike(p[0], p[2], p[1], .8, GOLD, .16); k.cross(p[0], p[2], p[1]+.6, 1.5, f.d, IRON)
def transfiguration(k):
    f = seen(k, UPC)
    if not f: return
    W, J, Z = (.78, .69, .55), (.68, .60, .47), (.60, .66, .70); Q = tall(k, UPC)
    for P, r in Q:
        k.blank(r); y, h = r['y'], r['h']; t = y+h-f.y; k.walls(P, f.y-1., y+h+.3, W, .04); k.walls(P, y+h, y+h+.32, (.52, .54, .55), .12)
        for s in k.sides(P, f.y, 4.):
            low = open_side(k, UPC, s, P)
            if low > t-1.5: continue
            [k.panel(s, 0, s.L, v, v+.03, .07, J) for v in np.arange(max(low, .8), t, .9)]
            if t < 6: [k.window(s, u, .6, 1.8, 2.6, GLASS, J, .1, .08) for u in np.arange(2., s.L-1.4, 3.6)]
            elif t < 15 and s.L > 8: a, b = (s.L*.52, s.L-1.) if s.o @ f.o > .5 else (1., s.L*.4); k.panel(s, a, b, 5., 10.4, .1, (.16, .22, .28)); [k.panel(s, u, u+.12, 5., 10.4, .14, (.70, .72, .72)) for u in np.arange(a, b+.1, (b-a)/6)]; [k.panel(s, a, b, v, v+.12, .14, (.70, .72, .72)) for v in (5., 7.2, 8.8, 10.3)]; [k.panel(s, u, u+.7, .4, 3.4, .1, DARK) for u in np.arange(1.5, s.L-1.5, 2.6)]
    c = np.array(Q[0][0].centroid.coords[0]); H = top(f, Q[0]); g = Front(c, f.d, 0, f.y, f.o)
    for r in (1.7,): P4 = [(a*r, b*r) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [k.beam(g(u, H, e), g(u, H+13., e), .28, .28, Z) for u, e in P4]; [k.beam(g(u*.62, H, e*.62), g(u*.62, H+13., e*.62), .16, .16, Z) for u, e in P4]; [k.beam(g(a[0], H+v, a[1]), g(b[0], H+v, b[1]), .2, .2, Z) for v in (3., 12.9) for a, b in zip(P4, P4[1:]+P4[:1])]; [k.beam(g(u, H+12.9, e), g(-u, H+12.9, -e), .14, .14, Z) for u, e in P4[:2]]
    p = g(0, H+13., 0); k.cross(p[0], p[2], p[1], 1.6, f.d, (.70, .72, .74)); k.turned(p[0], p[2], p[1]-6., [(.75, 0), (.7, .3), (.5, .9), (.3, 1.3), (0, 1.4)], (.44, .36, .22), 14)
def highrise(k):
    f = seen(k, UPT)
    if not f: return
    W, R, D = (.66, .64, .59), (.58, .56, .51), (.13, .14, .16)
    for P, r in k.at[UPT]:
        k.blank(r); y, h = r['y'], r['h']; k.walls(P, f.y-1., y+h+.6, W, .05); t = y+h-f.y
        for s in k.sides(P, f.y, 2.2):
            low = open_side(k, UPT, s, P)
            if low > t-4: continue
            n = max(round(s.L/3.4), 1); F = np.arange(2, int((t-3)/3)+1); flat = abs(s.d @ f.o) > .7
            for u in np.linspace(.25, s.L-.25, n+1): k.box(s, u-.25, u+.25, low, t+.4, 0, .55 if flat else .3, R)      # upright ribs of concrete from the ground to the top
            for j in range(n):
                u = (j+.5)*s.L/n; w = s.L/n-.7
                for v in F*3.:
                    if v < low+1: continue
                    if flat and (j % 2 == 0 or n < 3): k.panel(s, u-w/2, u+w/2, v+1.05, v+2.7, .07, D); k.box(s, u-w/2-.1, u+w/2+.1, v, v+1.05, 0, .95, (.72, .70, .65))
                    else: k.window(s, u, v+.95, min(1.5, w*.8), 1.45, GLASS, (.80, .80, .78), .08, .08)
            low < 1 and k.panel(s, .5, s.L-.5, .3, 3., .08, (.20, .21, .22))
    u0, u1, e0, e1, Y = 3.2, 22.8, -20.3, -9.7, 78.; k.box(f, u0, u1, 64.6, Y, e0, e1, W, True); k.quad(f(u0, Y, e0), f(u1, Y, e0), f(u1, Y, e1), f(u0, Y, e1), R); k.box(f, u0-.1, u1+.1, 64.2, 64.7, e0-.1, e1+.1, D, True)      # the tank
    for s, m in ((Front(f(0, 0, e1)[::2], f.d, 0, f.y, f.o), 1), (Front(f(0, 0, e0)[::2], -f.d, 0, f.y, -f.o), -1)): [k.box(s, *sorted((m*u, m*(u+.35))), 65., 77.6, 0, .25, R) for u in np.arange(4., 22.6, 2.2)]
    for u, e, h in ((4., -10.4, 6.), (4., -19.6, 4.), (22., -10.4, 5.), (22., -19.6, 7.), (13., -15, 8.5), (8., -10.2, 3.5), (17., -19.8, 3.5)): k.beam(f(u, Y, e), f(u, Y+h, e), .14, .14, (.72, .73, .74)); [k.box(f, u-.2, u+.2, Y+h*.55+j, Y+.8+h*.55+j, e+.1, e+.35, (.86, .86, .85), True) for j in (0, 1.1)]
def trinity(k):
    f = seen(k, HOLY)
    if not f: return
    Y, T = (.85, .72, .36), (.30, .31, .32)
    for P, r in k.at[HOLY]: k.blank(r); y, h = r['y'], r['h']; k.walls(P, f.y-1., y+h, Y, .05); k.walls(P, f.y-1., f.y+.6, STONE, .1); [k.arch(s, u, .9, 1.2, 1.9, GLASS, T, .08, .07) for s in k.sides(P, f.y, 2.6) if s.o @ f.o < .95 or s.L < 11 for u in np.linspace(0, s.L, max(round(s.L/2.8), 1)*2+1)[1::2]]
    m = f.L/2; k.saddle(f, -.6, f.L+.6, -9., 1., 3.3, 6.6, (.62, .34, .21), 'e'); k.gable(f, m, 3.3, f.L, 6.2, Y, -.3, .06)
    for a, b, y0, y1 in ((-2., 2., .8, 2.2), (-2.9, 2.9, 2.8, 3.9), (-3.6, 3.6, 4.4, 5.4), (-1.6, 1.6, 5.9, 6.9), (-.7, .7, 7.3, 8.1)): k.panel(f, m+a, m+b, y0, y1, .12, (.17, .21, .25)); [k.panel(f, m+u, m+u+.1, y0, y1, .16, T) for u in np.arange(a, b, .8)]
    k.box(f, m-.18, m+.18, .8, 8.4, .1, .3, Y); k.box(f, m-3.6, m+3.6, 4., 4.35, .1, .3, Y); c = [P for P, r in k.at[HOLY] if P.distance(Point(f(m, 0, -2)[::2])) < 1]
    if c: q = c[0].centroid; y = f.y+11.; k.turned(q.x, q.y, y-.9, [(1.9, 0), (1.9, .3), (.1, 2.2)], (.66, .74, .78), 8); k.spike(q.x, q.y, y+1.2, 1.8, IRON, .16)

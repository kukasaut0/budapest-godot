"""District X: St Ladislaus by Ödön Lechner, the synagogue, the town hall's gable and turret, the watchman's tower on Óhegy, the Planetarium, the five halls of the old railway works (now the Opera's), the Lutheran, Polish and
Reformed churches, the brick church of Rákosfalva, the ceremony hall in Kozma utca, gate tower and mortuary of the New Public Cemetery, the hotel tower at the fair. Only outer blocks: +6+2, +6+3, +7+2, +7+3, +8+1, +8+2, +8+3, +9+3, +9+4 (the railway works lie across two of them).
Mapped: all outlines; St Ladislaus 83 m, its nave from 10 to 23 m; the dome of the Planetarium from 5 to 18 m; the watchman's house 8 m. Published: the works are five halls, 96 m wide and 214 m long (welovebudapest.com).
From free photographs, only looked at: the forms and colours; heights of the other towers measured on them against the mapped widths.
Guessed: the height of each of the five halls and that the middle one is the highest; the backs of all churches; the pattern of the tiles on St Ladislaus; the panels of the hotel."""
import math
import numpy as np, shapely
from shapely.geometry import Point, Polygon
from kit import Front, Kit, GLASS, DARK, PALE, STONE, WHITE, COPPER, GOLD, IRON
from outerpest import area, disc, frame, steps
from rozsadomb import around, pieces, tall
from obuda import prism, stones, shoulder
LASZLO, LBODY, LNAVE, LTOWER, SYN, HALL, CSOSZ = 1009647917, 26305076, 1009647918, 198958798, 523418898, 2417409, 26305805
PLANET, PDOME, WORKS, LUTHER, POLISH, REFORM, RAKOS = 254603228, 944560085, 254600693, 378904622, 260208269, 572848372, 201668822
KOZMA, GATE, MORTUARY, HOTEL, CONTI, FAITH = 536754686, 536754700, 536754712, 192355320, 523418787, 298998739
PLAIN = {LASZLO, LBODY, LNAVE, LTOWER, SYN, HALL, CONTI, FAITH, CSOSZ, PLANET, PDOME, WORKS, LUTHER, POLISH, REFORM, RAKOS, KOZMA, GATE, MORTUARY, HOTEL}      # monuments.py leaves the fronts of these alone
FRONT = {LASZLO: ((5802.8, 1170.8), (5794., 1175.6)), SYN: ((5707.6, 1828.6), (5708., 1837.1)), HALL: ((5744.3, 1184.7), (5729.4, 1192.)), WORKS: ((4505.4, 1386.2), (4416.3, 1351.6)), LUTHER: ((5833.5, 1728.4), (5831.2, 1732.1)), POLISH: ((6480.2, 2011.9), (6491.7, 1999.4)),
         REFORM: ((6064., 2003.), (6050.6, 1989.7)), RAKOS: ((6893.4, -736.8), (6906.4, -738.9)), KOZMA: ((9282.6, 2029.6), (9286.3, 2005.)), GATE: ((9333.4, 2747.6), (9335.2, 2733.8)), MORTUARY: ((9323.2, 2920.6), (9331.7, 2869.7)), CONTI: ((6313.9, 1859.5), (6314.9, 1855.9))}      # u runs to the left of somebody who looks at the front
BRICK, PLASTER, TY, TG, TW, TB, GREEN, SLATE, BROWN, LIME = (.64, .48, .36), (.82, .78, .69), (.66, .54, .29), (.36, .41, .25), (.70, .62, .44), (.52, .38, .24), (.33, .42, .38), (.27, .28, .30), (.30, .20, .15), (.80, .77, .69)
STAR = (3518.8, 2289.9)      # middle of the dome
TOWERS = 5501886053, 5501886054      # mapped as bell towers, really the front towers of the synagogue: skyline.py leaves out what is named here


# ---------------------------------------------------------------- on the map
def prepare(final):
    out = []
    for it in final:
        i, t, P = it['id'], it['t'], it['g']; drop = ('building:levels', 'building:min_level', 'height', 'min_height', 'roof:height', 'roof:levels', 'roof:shape', 'roof:angle', 'roof:orientation', 'roof:direction', 'building:material', 'material', 'man_made', 'building:part')
        bare = {k: v for k, v in t.items() if k not in drop}; put = lambda g, **q: [q.update(height=q['height']+q.get('roof_height', 0))]+[out.append({**it, 'g': s, 'part': False, 't': {'building': 'church', **bare, **{k.replace('_', ':'): str(v) for k, v in q.items()}}}) for s in pieces(g)]
        if i in FRONT: f = frame(*FRONT[i])
        if i in (LTOWER, LNAVE, LASZLO, PDOME): continue
        if i == LBODY:
            f = frame(*FRONT[LASZLO]); W = dict(building_colour='#b08a6c', roof_colour='#a98a4a'); nave = area(f, 0, 10.05, -44.8, 0); arms = area(f, -6.8, -.05, -33.75, -24.).union(area(f, 10.1, 17.5, -33.75, -24.)); T = area(f, .4, 9.8, .25, 9.65); end = area(f, -15, 25, -60, -44.85)
            put(nave, height=15.4, roof_height=7.6, roof_shape='gabled', **W); put(arms, height=15.4, roof_shape='flat', **W); put(T, height=46., roof_shape='flat', **W); put(P.intersection(end), height=10., roof_height=7., roof_shape='hipped', **W); put(P.difference(shapely.union_all([nave, arms, T, end]).buffer(.05)), height=10., roof_shape='flat', **W)
        elif i == SYN: put(P, height=9., roof_shape='flat', building_colour='#dedbd3', roof_colour='#77787a')
        elif i == HALL: out.append({**it, 't': {**t, 'building:colour': '#d3bf8c', 'roof:colour': '#875a48', 'roof:shape': 'hipped', 'building:levels': '3', 'start_date': '1900'}})
        elif i == CSOSZ: put(P, height=8., roof_shape='flat', building_colour='#e4e1da', roof_colour='#a5a199')
        elif i == PLANET: put(P, height=5., roof_shape='flat', building='public', building_colour='#b5a98f', roof_colour='#8f8c84')
        elif i == WORKS:
            W = dict(building='industrial', building_colour='#ab8560', roof_colour='#c9cccc'); M = area(f, 36.1, 58.9, -240, 8); put(P.intersection(M), height=12.4, roof_height=4.4, roof_shape='gabled', **W); put(P.intersection(area(f, 18, 36.05, -214.5, 0).union(area(f, 58.95, 77.6, -214.5, 0))), height=9.2, roof_shape='flat', **W); put(P.intersection(area(f, -3, 17.95, -240, 0).union(area(f, 77.65, 99, -240, 0))), height=6.4, roof_shape='flat', **W)
        elif i == LUTHER: W = dict(building_colour='#9a6350', roof_colour='#6d6f6b', roof_shape='flat'); T = area(f, -.9, 5.3, -6.2, 0); put(T, height=24.5, **W); put(P.difference(T.buffer(.05)), height=13., **W)
        elif i == POLISH: W = dict(building_colour='#d9cfae', roof_colour='#66463f'); put(area(f, 12.6, 17., -4.5, 0), height=14.6, roof_shape='flat', **W); put(area(f, 0, 12.5, -19.8, 0), height=5.6, roof_height=7.4, roof_shape='gabled', **W)
        elif i == REFORM: W = dict(building_colour='#ab765a', roof_colour='#5f4a48'); T = area(f, 12., 18.9, -7.1, 0); U = area(f, .4, 4.3, -4.3, -.3); put(T, height=19.6, roof_shape='flat', **W); put(U, height=14., roof_shape='flat', **W); put(P.difference(shapely.union_all([T, U]).buffer(.05)), height=8.6, roof_height=6.4, roof_shape='hipped', **W)
        elif i == RAKOS: W = dict(building_colour='#c08a62', roof_colour='#7c4c3c'); T = area(f, -.05, 4.2, -10., -5.8); put(T, height=17.5, roof_shape='flat', **W); put(P.difference(T.buffer(.05)), height=7.6, roof_height=5.8, roof_shape='gabled', **W)
        elif i == KOZMA: W = dict(building='public', building_colour='#e6e4de', roof_colour='#a9a69e', roof_shape='flat'); M = area(f, -.1, 25., -25.3, .2); put(P.intersection(M), height=11., **W); put(P.difference(M.buffer(.05)), height=6., **W)
        elif i == GATE: put(P, height=6.2, roof_shape='flat', building='public', building_colour='#d6b56c', roof_colour='#8f8b80')
        elif i == MORTUARY: put(P, height=6.4, roof_shape='flat', building='public', building_colour='#e4e2dc', roof_colour='#a5a39c')
        elif i == CONTI: put(P, height=5.2, roof_height=2.4, roof_shape='hipped', building_colour='#d9c283', roof_colour='#85503f')
        elif i == FAITH: out.append({**it, 't': {'building': 'public', 'height': '13', 'roof:shape': 'flat', 'building:colour': '#d3d5d3', 'roof:colour': '#9b9d9d', 'start_date': '1998', 'name': t.get('name', '')}})
        elif i == HOTEL: out.append({**it, 't': {**t, 'building:colour': '#a7a9b2', 'roof:colour': '#84868c'}})
        else: out.append(it)
    final[:] = out


def clear(g):
    F = {i: frame(*FRONT[i]) for i in FRONT}
    return shapely.union_all([area(F[LASZLO], -5, 15, 0, 36), area(F[SYN], -7, 16, -32, 5), area(F[HALL], -2, 19, 0, 8), Point(6803, 1609).buffer(9), Point(*STAR).buffer(27), shapely.LineString([STAR, (3471, 2268)]).buffer(8), area(F[WORKS], 30, 65, 0, 20), area(F[LUTHER], -4, 9, 0, 12), area(F[POLISH], 0, 18, 0, 8), area(F[REFORM], -1, 21, 0, 8), area(F[RAKOS], 0, 13, 0, 24), area(F[CONTI], -4, 8, 0, 15), forecourt(), area(F[GATE], -3, 17, -12, 46), area(F[MORTUARY], 5, 45, 0, 9)])
def forecourt(): return area(frame(*FRONT[KOZMA]), -3, 28, 0, 18)      # paved ground before the ceremony hall: no trees, no graves
def build(g):
    k = Kit(g); n0 = len(k.sink.v)
    for part in (laszlo, synagogue, townhall, watch, works, luther, polish, reform, rakos, conti, kozma, gate, mortuary, hotel): part(k)
    if len(k.sink.v) > n0: print('X: tris', (len(k.sink.v)-n0)//3)
def outer(k, i, s, P):      # is this wall free, or does another piece of the same house stand before it
    m = s(s.L/2, 0, .5); return not any(q is not P and q.contains(Point(m[0], m[2])) for q, _ in k.at[i])
def cone(k, x, z, y, prof, n, paints, step=1., rot=0.):      # a pointed roof in rings of coloured tiles
    H = [h for _, h in prof]; r = lambda h: float(np.interp(h, H, [a for a, _ in prof])); L = np.arange(H[0], H[-1]+.01, step)
    for j, (a, b) in enumerate(zip(L, L[1:])): k.turned(x, z, y, [(r(a)+.04, a), (r(b), b)], paints[j % len(paints)], n, rot)
def rose(k, s, u, y, r, e, glass=(.17, .20, .23), trim=PALE, n=10):
    disc(k, s, u, y, r, e, trim, 24); disc(k, s, u, y, r*.52, e+.04, glass, 20); [disc(k, s, u+r*.76*math.cos(a), y+r*.76*math.sin(a), r*.19, e+.05, glass, 10) for a in np.arange(n)*2*math.pi/n]
def merlons(k, s, u0, u1, y, h, e0, e1, col, step=1.5): n = max(round((u1-u0)/step), 1); w = (u1-u0)/n; [k.box(s, u0+j*w, u0+(j+.55)*w, y, y+h, e0, e1, col, True) for j in range(n)]; k.box(s, u1-.45*w, u1, y, y+h, e0, e1, col, True)


# ---------------------------------------------------------------- St Ladislaus, 1897: brick and pale stone, a tower of 83 m whose helmet is all glazed tiles
def laszlo(k):
    if LBODY not in k.at: return
    f = frame(*FRONT[LASZLO]); Q = tall(k, LBODY); T = Q[0]; f.y = k.ground(*f(5, 0, 14)[::2])-.1; HT = T[1]['y']+T[1]['h']-f.y; B, W, C = BRICK, PLASTER, 5.1; K = (.68, .56, .42); tiles = [TY, TY, (.60, .48, .25), TY, TW, TY, TG, TY]
    for P, r in Q:
        k.blank(r); y, h = r['y'], r['h']; k.walls(P, y, y+h-.02, W, .04); k.walls(P, y, f.y+min(5.6, h), B, .1)
        if P is T[0]: continue
        if r['rh'] > 7.4: k.tiled(r, [(1, .52, (.60, .48, .25)), (.52, 0, TG)], 2.6, 2.6)
        for s in k.sides(P, f.y, 4.):
            if s.o @ f.o > .9 or not outer(k, LBODY, s, P): continue
            top = y+h-f.y; n = max(round(s.L/4.6), 1); high = top > 12
            for j in range(n+1): u = min(max(j*s.L/n, .45), s.L-.45); k.box(s, u-.45, u+.45, 0, top-.3, 0, .75 if not high else .35, B); high or prism(k, s, [(u-.5, top-.3), (u, top+2.4), (u+.5, top-.3)], -.1, .8, K)
            for j in range(n): u = (j+.5)*s.L/n; k.arch(s, u, 10.8 if high else 3.6, 1.3, 3.8 if high else 5., (.20, .22, .24), B, .28, .08, pointed=True, bars=1)
            k.box(s, 0, s.L, top-.7, top, 0, .4, K); k.box(s, 0, s.L, top-1.5, top-1.1, 0, .12, B)
    for m, a, b in ((-1, 0, -9.4), (1, 10.05, 18.7)):      # tiled roofs of the aisles against the nave
        for e0, e1 in ((-.2, -23.9), (-33.8, -43.)): [k.quad(f(a+(b-a)*q, 14.2-3.9*q, e0+(e1-e0)*p), f(a+(b-a)*(q+.25), 14.2-3.9*(q+.25), e0+(e1-e0)*p), f(a+(b-a)*(q+.25), 14.2-3.9*(q+.25), e0+(e1-e0)*(p+.125)), f(a+(b-a)*q, 14.2-3.9*q, e0+(e1-e0)*(p+.125)), TG if int(q*4) in (1, 2) and (int(p*8)+int(q*4)) % 4 == 0 else TY if (int(q*4)+int(p*8)) % 2 else (.62, .50, .26)) for q in np.arange(4)/4 for p in np.arange(8)/8]; [k.tri(f(a, 14.2, e), f(b, 10.3, e), f(a, 10., e), W) for e in (e0, e1)]
        s = Front(f(-6.8 if m < 0 else 17.5, 0, -28.9)[::2], f.o*-m, 0, f.y, f.d*m); k.gable(s, 0, 15.3, 10., 7., W, -.4, .1, K); rose(k, s, 0, 12.2, 1.9, .12, trim=B); k.arch(s, 0, 16., 1., 3., (.20, .22, .24), B, .2, .14, pointed=True); [k.box(s, *sorted((v*5.1, v*4.2)), 0, 17., 0, .5, B) or prism(k, s, [(v*4.65-.6, 17.), (v*4.65, 20.5), (v*4.65+.6, 17.)], -.4, .7, K) for v in (-1, 1)]
        k.saddle(f, *((-7.2, 5.) if m < 0 else (5., 17.9)), -33.9, -23.9, 15.3, 7., TY, 'u')
        for e in (-24.2, -33.6): p = f(-6.4 if m < 0 else 17.1, 15., e); k.turned(p[0], p[2], p[1], [(1.15, 0), (1.15, 7.5), (1.35, 7.6), (1.35, 8.1)], B, 8); k.turned(p[0], p[2], p[1]+8., [(1.35, 0), (.8, 2.), (.12, 11.)], GREEN, 8); k.spike(p[0], p[2], p[1]+18.8, 1.2, GOLD, .14)
        p = f(-6.2 if m < 0 else 16.2, 0, -2.2); k.turned(p[0], p[2], f.y-.4, [(3.5, 0), (3.5, 6), (3.3, 6.2), (3.3, 13.), (3.6, 13.2), (3.6, 13.7)], W, 8, math.pi/8); x = (p[0], p[2])      # an eight-sided chapel on each side of the tower
        for a in range(8): s = around(*x, a*math.pi/4, 3.05, f.y); k.box(s, -1.3, -1., 0, 13.2, -.2, .3, B); k.box(s, 1., 1.3, 0, 13.2, -.2, .3, B); k.arch(s, 0, 6.8, .8, 3.6, (.20, .22, .24), B, .16, .08, pointed=True); k.gable(s, 0, 13.4, 2.5, 2.6, W, -.6, .45, B); disc(k, s, 0, 12., .45, .1, DARK, 10); k.box(s, -1.3, 1.3, 0, 5.8, -.1, .06, B)
        cone(k, *x, f.y+13.6, [(3.1, 0), (2.5, 2.2), (.55, 7.6)], 8, [TY, TG, TW, TG], .76, math.pi/8); k.turned(*x, f.y+21.1, [(.7, 0), (.7, .5), (.3, 1.), (.06, 4.2)], GREEN, 8); k.spike(*x, f.y+25., 1.1, GOLD, .14)
    for s in k.faces(f, C, 0, 4.95, 4.7):
        back = s.o @ f.o < -.9; lo = 16. if back else 0; h2 = 4.7
        k.box(s, -h2, h2, max(lo, 0), 21.4, 0, .05, B) if not back else None
        for v0, v1 in ((23.4, 27.), (39.6, 41.4)): k.panel(s, -h2, h2, v0, v1, .07, B)
        for m in (-1, 1): k.box(s, *sorted((m*(h2+.55), m*(h2-.95))), lo, 41.6, -.3, .6, B); k.box(s, *sorted((m*(h2+.8), m*(h2-1.1))), lo, 13., -.3, 1., B); [k.box(s, *sorted((m*(h2+.7), m*(h2-1.05))), v, v+.35, -.3, .75, K) for v in (13., 21.8, 31., 41.4) if v > lo]
        k.box(s, -h2-.5, h2+.5, 21.6, 22.2, 0, 1.15, K); [k.box(s, u-.14, u+.14, 22.2, 23.3, .75, 1., K) for u in np.arange(-4.9, 5., .7)]; k.box(s, -h2-.4, h2+.4, 23.3, 23.6, .7, 1.1, K); k.box(s, -h2-.2, h2+.2, 41.2, 41.9, 0, .7, K)
        for u in (-1.75, 1.75):
            k.arch(s, u, 27.4, 1.55, 11.6, (.13, .13, .13), K, .32, .1, pointed=True); [k.panel(s, u-.7, u+.7, v, v+.12, .14, (.38, .33, .27)) for v in np.arange(28., 37.8, .55)]; back or (k.box(s, u-1.25, u+1.25, 15., 19.4, 0, .1, W), [k.beam(s(u+1.0*math.cos(a), 17.2+1.35*math.sin(a), .16), s(u+1.0*math.cos(a+math.pi/2), 17.2+1.35*math.sin(a+math.pi/2), .16), .24, .16, K) for a in np.arange(4)*math.pi/2], disc(k, s, u, 17.2, .62, .16, (.18, .20, .22), 4))
        k.gable(s, 0, 46.2, 6., 8.6, W, -1.4, .3, K); k.panel(s, -2.9, 2.9, 41.8, 46.3, .32, W); disc(k, s, 0, 45., 2.05, .4, K, 26); disc(k, s, 0, 45., 1.65, .44, (.80, .80, .76), 24); disc(k, s, 0, 45., .95, .47, (.88, .87, .82), 18); [disc(k, s, 1.3*math.cos(a), 45.+1.3*math.sin(a), .22, .47, (.62, .22, .20) if j % 2 else (.24, .46, .43), 8) for j, a in enumerate(np.arange(12)*math.pi/6)]; k.beam(s(0, 45., .5), s(0, 46.2, .5), .12, .05, (.16, .34, .28)); k.beam(s(0, 45., .5), s(.75, 44.6, .5), .14, .05, (.16, .34, .28)); disc(k, s, 0, 49.6, .6, .36, B, 12)
        if not back and s.o @ f.o < .9: k.arch(s, 0, 3.4, 1.7, 7., (.20, .22, .24), K, .3, .1, pointed=True)
    for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)): p = f(C+a*4.5, 41.4, 4.95+b*4.5); k.turned(p[0], p[2], p[1], [(1.15, 0), (1.15, 5.6), (1.35, 5.8), (1.35, 6.3), (.85, 6.6), (.8, 8.), (1., 8.2), (.75, 9.6), (.35, 10.2), (.5, 10.7), (.05, 12.6)], K, 8); k.turned(p[0], p[2], p[1]+.4, [(1.2, 0), (1.2, 4.6)], B, 8)
    p = f(C, HT, 4.95); rot = math.atan2(f.d[1], f.d[0])+math.pi/8; cone(k, p[0], p[2], p[1]-.4, [(4.7, 0), (4.65, 4.), (4.2, 8.), (3.4, 12.), (2.3, 15.6), (1.5, 18.)], 8, tiles, .9, rot); [k.beam(tuple(np.array(p)+(r0*math.cos(a), h0-.4, r0*math.sin(a))), tuple(np.array(p)+(r1*math.cos(a), h1-.4, r1*math.sin(a))), .26, .26, K) for a in rot+np.arange(8)*math.pi/4 for (r0, h0), (r1, h1) in zip([(4.65, 4.), (4.2, 8.), (3.4, 12.), (2.3, 15.6)], [(4.2, 8.), (3.4, 12.), (2.3, 15.6), (1.5, 18.)])]
    t = f.y+HT+17.5; k.turned(p[0], p[2], t, [(1.9, 0), (1.9, .6), (1.25, .9), (1.25, 3.2), (1.75, 3.5), (1.1, 4.8), (.6, 9.), (.12, 17.2)], GREEN, 8, rot); [k.gable(around(p[0], p[2], rot+math.pi/8+a*math.pi/2, 1.2, t), 0, 3.2, 1.5, 1.8, GREEN, -.5, .3) for a in range(4)]; k.spike(p[0], p[2], t+17., 1.4, GOLD, .22); k.cross(p[0], p[2], t+17.6, 1.4, f.d, GOLD)
    s = Front(f(C, 0, 9.7)[::2], f.d, 0, f.y, f.o); k.box(s, -3.6, 3.6, 0, 8.2, 0, 1.9, B); G = k.moved(s, 1.9); [k.arch(G, 0, .6, w, h, c, K, .22, e, 14, True, sill=False) for w, h, e, c in ((3.9, 6.9, .1, B), (3.1, 6.3, .16, K), (2.4, 5.7, .22, (.08, .07, .06)))]; k.gable(G, 0, 7.6, 5.4, 5.4, W, -1.8, .3, K); disc(k, G, 0, 9.4, .75, .34, (.62, .48, .26), 14); steps(k, G, -2.6, 2.6, 0, .6, 1.8, .2, STONE, 4); [prism(k, G, [(m*3.3-.55, 8.), (m*3.3, 11.6), (m*3.3+.55, 8.)], -1., .2, K) for m in (-1, 1)]


# ---------------------------------------------------------------- the synagogue, 1910: white walls and rough stone, stepped gables with great round windows, melon domes on six-sided lanterns
def melon(k, x, z, y, r, h, col, n=12, tip=1.4):
    P = [(r*.8, 0), (r, h*.2), (r*1.04, h*.42), (r*.88, h*.68), (r*.5, h*.9), (r*.16, h)]; k.turned(x, z, y, P, col, n); [k.beam((x+a*math.cos(t), y+b, z+a*math.sin(t)), (x+c*math.cos(t), y+d, z+c*math.sin(t)), .13, .13, tuple(q*.86 for q in col)) for t in np.arange(n)*2*math.pi/n for (a, b), (c, d) in zip(P, P[1:])]; k.turned(x, z, y+h-.05, [(r*.2, 0), (r*.28, tip*.25), (r*.1, tip*.5), (.04, tip)], col, 8)
def stepped(k, s, u, w, y, h, col, trim, n=4, e0=-.45, e1=.1):
    for j in range(n): a = w/2*(1-j/(n+.35)); k.box(s, u-a, u+a, y+j*h/n, y+(j+1)*h/n, e0, e1, col, True); [k.box(s, *sorted((u+m*(a+.12), u+m*(a-(w/2/(n+.35) if j < n-1 else a)-.1))), y+(j+1)*h/n-.1, y+(j+1)*h/n+.16, e0-.1, e1+.18, trim, True) for m in (-1, 1)]
def synagogue(k):
    if SYN not in k.at: return
    P, r = k.one(SYN); k.blank(r); f = frame(*FRONT[SYN]); f.y = k.ground(*f(4.3, 0, 3)[::2])-.1; H = r['y']+r['h']-f.y; W, Y, G = (.87, .86, .82), (.78, .66, .40), (.50, .51, .52); R = ((.70, .66, .58), (.76, .72, .64), (.64, .60, .53), (.80, .76, .69)); rough = lambda s, u0, u1, y0, y1, e, n: stones(k, s, u0, u1, y0, y1, e, n, R, .72, .36); k.walls(P, r['y'], r['y']+r['h']-.02, W, .04); n = 0
    for s in k.sides(P, f.y, 3.):
        n += 1; ax, side = abs(s.o @ f.o), abs(s.o @ f.d); c = s.L/2
        if ax > .95 and s.L > 7:      # east and west: the great fronts
            rough(s, 0, s.L, 0, 1.2, .08, n); stepped(k, s, c, 8.6, H, 5.6, W, Y); rose(k, s, c, 8.8, 2.15, .14, trim=Y); k.box(s, c-2.5, c+2.5, 5.9, 6.4, 0, .3, Y); [k.window(s, c+m*2.6, 2., 1.2, 2.7, (.18, .17, .16), Y, .18, .1) or k.gable(s, c+m*2.6, 4.9, 2., .8, Y, 0, .3) for m in (-1, 0, 1)]; [k.beam(s(c+a*4.2/2, H+5.65-abs(a)*2.2, .12), s(c+a*4.6/2, H+5.4-abs(a)*2.2, .12), .06, .06, Y) for a in (-1, 1)]
        elif side > .95 and s.L > 12:
            rough(s, 0, s.L, 0, 2.6, .08, n); stepped(k, s, c, 10., H, 5., W, Y); rose(k, s, c, 8.2, 1.9, .14, trim=Y); [k.arch(s, c+m*3., 2.9, 1.1, 2.6, (.18, .17, .16), Y, .16, .1) for m in (-1, 0, 1)]; [k.arch(s, c+m*7.3, 3.2, 1., 3.2, (.18, .17, .16), Y, .16, .1) for m in (-1, 1)]; k.box(s, 0, s.L, H-.5, H+.1, 0, .35, Y)
        else: rough(s, 0, s.L, 0, 5.8, .08, n); s.L > 5 and k.window(s, c, 2.4, .9, 1.6, (.18, .17, .16), Y, .14, .12); k.box(s, 0, s.L, H-.5, H+.1, 0, .35, Y)
    for m, e in ((1, -6.), (-1, -24.6)): k.saddle(f, .2, 8.4, *sorted((e, -.3 if m > 0 else -30.3)), H, 4.8, G, 'e')
    for u0, u1 in ((-5.3, 1.), (8., 14.6)): k.saddle(f, u0, u1, -20.2, -10.6, H, 4.4, G, 'u')
    c = f(4.6, H-.1, -15.4); k.turned(c[0], c[2], c[1], [(11., 0), (10.6, .3), (8.2, 3.4), (2.4, 7.9)], G, 10, .31); k.turned(c[0], c[2], c[1]+7.8, [(2.7, 0), (2.7, .3)], W, 12); [k.beam((c[0]+2.6*math.cos(a), c[1]+8.1, c[2]+2.6*math.sin(a)), (c[0]+2.6*math.cos(a), c[1]+9., c[2]+2.6*math.sin(a)), .05, .05, IRON) for a in np.arange(24)*math.pi/12]
    def lantern(x, z, y, r, h, d): k.turned(x, z, y, [(r, 0), (r, h), (r*1.22, h+.15), (r*1.22, h+.45), (r*.95, h+.5)], W, 8, math.pi/8); [k.arch(around(x, z, a*math.pi/4, r*.925, y), 0, h*.16, r*.5, h*.62, (.16, .16, .17), Y, .1, .06) for a in range(8)]; melon(k, x, z, y+h+.45, r*1.08, d, (.60, .61, .62))
    lantern(c[0], c[2], c[1]+8., 1.65, 3.2, 3.)
    for u, e in ((-1.1, -3.4), (9.7, -3.4), (-1.1, -27.2), (9.7, -27.2)):
        p = f(u, 0, e); k.turned(p[0], p[2], f.y-.3, [(2.45, 0), (2.4, 10.6), (2.7, 10.8), (2.7, 11.2)], R[0], 8, math.pi/8)
        for a in range(8): s = around(p[0], p[2], a*math.pi/4, 2.2, f.y); rough(s, -.93, .93, 0, 10.2, .1, int(a+10*abs(u)-e)); a % 2 or [k.window(s, 0, v, .7, 1.3, (.18, .17, .16), Y, .12, .14) for v in (2.6, 6.)]; k.arch(s, 0, 8.9, .5, 1.2, W, Y, .1, .14)
        lantern(p[0], p[2], f.y+11., 1.95, 3.1, 2.7)


# ---------------------------------------------------------------- town hall, 1900: a curved gable over the middle, a turret behind it
def townhall(k):
    if HALL not in k.at: return
    f = frame(*FRONT[HALL]); P, r = k.one(HALL); top = r['y']+r['h']; f.y = top; Y, K = (.80, .72, .52), (.80, .66, .36); F = k.moved(f, .1); C = f.L/2
    k.box(F, C-3.4, C+3.4, -.4, 4.2, -.6, 0, Y, True); k.gable(F, C, 4.2, 5.6, 2.2, Y, -.6, .02, K); [k.box(F, *sorted((C+m*3.5, C+m*2.9)), -.4, 4.2, -.7, .2, K, True) for m in (-1, 1)]; k.box(F, C-3.7, C+3.7, 4., 4.35, -.7, .3, K, True); k.box(F, C-1.7, C+1.7, .6, 2.6, 0, .1, K); disc(k, F, C, 1.6, .7, .14, DARK, 14)
    for m in (-1, 1): shoulder(k, F, C+m*6.6, C+m*3.4, -.3, 3.2, Y, K, -.5, .05); p = F(C+m*2.6, 5.4, -.3); k.turned(p[0], p[2], p[1]-1.2, [(.3, 0), (.45, .5), (.2, 1.), (.05, 1.6)], K, 8)
    p = f(C, 2.6, -7.); k.turned(p[0], p[2], p[1], [(1.7, 0), (1.7, 1.), (1.4, 1.1), (1.4, 3.6), (1.8, 3.8), (1.8, 4.1)], (.42, .48, .47), 8); [k.arch(around(p[0], p[2], a*math.pi/4, 1.3, p[1]), 0, 1.4, .6, 1.9, DARK, (.50, .55, .53), .08, .06) for a in range(8)]; k.turned(p[0], p[2], p[1]+4., [(1.7, 0), (2.05, .8), (1.7, 1.8), (.7, 2.6), (.45, 3.2), (.5, 3.5), (.06, 8.)], (.40, .46, .46), 12); k.spike(p[0], p[2], p[1]+11.8, 1.1, GOLD, .16)


# ---------------------------------------------------------------- the watchman's tower on Óhegy, 1844: a small white castle, round its tower winds an open stair
def watch(k):
    if CSOSZ not in k.at: return
    P, r = k.one(CSOSZ); k.blank(r); y, h = r['y'], r['h']; W, S = (.87, .86, .83), (.72, .70, .66); c = Polygon([(6799., 1608.1), (6804.9, 1604.4), (6808.2, 1609.7), (6802.3, 1613.4)]).centroid; x, z = c.x, c.y; k.walls(P, y, y+h-.02, W, .05); g = k.ground(x, z)-.1; H = y+h-g
    for s in k.sides(P, g, 1.):
        k.box(s, 0, s.L, H-1.6, H-1.3, 0, .16, W); k.box(s, -.1, s.L+.1, H-.1, H+.5, -.3, .2, W); merlons(k, s, 0, s.L, H+.5, .8, -.3, .2, W, 1.7); k.box(s, -.15, s.L+.15, 0, .5, 0, .12, S)
        if s.L > 5: k.arch(s, s.L/2, .3, 2.9, 4., (.36, .35, .33), W, .3, .1); [k.arch(s, s.L/2+m*2.5, 4.8, .55, 1.3, DARK, W, .1, .08, pointed=True) for m in (-1, 1)]
    k.turned(x, z, y+h, [(1.15, 0), (1.15, 6.1), (1.75, 6.5), (1.75, 7.2)], W, 18); f = lambda a, R, v: (x+R*math.cos(a), y+h+v, z+R*math.sin(a))
    for a in range(6): s = around(x, z, a*math.pi/3, 1.6, y+h+7.1); k.box(s, -.5, .5, 0, .75, -.25, .15, W, True)
    k.turned(x, z, y+h+4.0, [(1.2, 0), (2.4, .1), (2.4, .25), (1.2, .25)], S, 18)
    for j in range(30): a = j*.3; v = .25+j*.21; k.beam(f(a, 1.1, v), f(a, 2.2, v), .62, .1, S); j % 2 or k.beam(f(a, 2.15, v), f(a, 2.15, v+1.05), .05, .05, IRON); k.beam(f(a, 2.15, v+1.05), f(a+.3, 2.15, v+1.26), .06, .06, IRON)


# ---------------------------------------------------------------- the railway works of 1886, five halls side by side, since 2020 the workshops of the Opera
def works(k):
    if WORKS not in k.at: return
    f = frame(*FRONT[WORKS]); Q = tall(k, WORKS); f.y = k.ground(*f(47, 0, 10)[::2])-.1; Y, R, M, G = (.66, .56, .43), (.56, .39, .31), (.76, .78, .78), (.24, .29, .31)
    for P, r in Q:
        k.blank(r); top = r['y']+r['h']-f.y; k.walls(P, r['y'], r['y']+r['h']-.02, Y, .04); k.walls(P, r['y'], f.y+.9, R, .12)
        for s in k.sides(P, f.y, 3.):
            m = s(s.L*.5, 0, .5); n = max(round(s.L/5.2), 1); front = abs(s.o @ f.o) > .9; low = 0
            for q, t in Q:
                if q is not P and q.contains(Point(m[0], m[2])): low = max(low, t['y']+t['h']-f.y)
            if low >= top: continue
            if low: k.panel(s, 0, s.L, low+2.2, top-.4, .08, G); [k.panel(s, u-.06, u+.06, low+2.2, top-.4, .12, M) for u in np.arange(0, s.L, 1.6)]; k.box(s, 0, s.L, top-.3, top+.05, 0, .5, M); continue
            k.box(s, 0, s.L, top-.55, top, 0, .3, R); [k.box(s, u-.4, u+.4, 0, top-.5, 0, .22, R if front else Y) for u in np.linspace(.4, s.L-.4, n+1)]
            if s.L > 20 and front and top > 11: continue
            [k.arch(s, (j+.5)*s.L/n, 1.7, 2.3, min(top-2.9, 4.6), G, R, .3, .1, bars=2) for j in range(n)]
    for u0, u1, e, y0, y1 in ((36.1, 17.9, 0, 11.5, 9.3), (58.9, 77.7, 0, 11.5, 9.3), (18., -.6, 0, 8.5, 6.5), (77.6, 96.2, 0, 8.5, 6.5)):      # roofs that lean against the higher hall
        k.quad(f(u0, y1+(y0-y1), .3), f(u1, y1, .3), f(u1, y1, -214.), f(u0, y0, -214.), M); [k.beam(f(u0, y0+.04, v), f(u1, y1+.04, v), .1, .07, tuple(c*.9 for c in M)) for v in np.arange(-3., -214., -6.)]
        for v, m in ((.15, 1), (-214.1, -1)): n = 5; [k.box(Front(f(0, 0, v)[::2], f.d, 0, f.y, f.o), *sorted((u0+(u1-u0)*j/n, u0+(u1-u0)*(j+1)/n)), y1-.6, y0+.9-(y0-y1+.3)*j/(n-1), -.35, .1, Y, True) or k.box(Front(f(0, 0, v)[::2], f.d, 0, f.y, f.o), *sorted((u0+(u1-u0)*j/n, u0+(u1-u0)*(j+1)/n)), y0+.9-(y0-y1+.3)*j/(n-1), y0+1.15-(y0-y1+.3)*j/(n-1), -.45, .25, R, True) for j in range(n)]
    P, r = max(Q, key=lambda q: q[1]['y']+q[1]['h']); top = r['y']+r['h']-f.y
    for v, m in ((6.55, 1), (-228.15, -1)):
        s = Front(f(47.5, 0, v)[::2], f.d*m, 0, f.y, f.o*m); k.gable(s, 0, top-.05, 22.9, 4.9, Y, -.5, .1, R); [k.box(s, u-.7, u+.7, 0, top-(0 if abs(u) > 9 else .6), 0, .45, R) for u in (-10.8, -4.1, 4.1, 10.8)]
        for u, w, h in ((-7.4, 3.9, 6.2), (0, 5.8, 9.4), (7.4, 3.9, 6.2)): k.arch(s, u, 5.2, w, h, G, R, .5, .12, 16, bars=5); [k.panel(s, u-w/2, u+w/2, 5.2+q, 5.28+q, .18, (.70, .71, .69)) for q in np.arange(1.2, h-w*.35, 1.2)]; k.arch(s, u, .1, w*.7, 3.7, (.22, .30, .29), R, .35, .12)
        [k.box(s, u-.3, u+.3, top+4.6*(1-abs(u)/11.4)-.9, top+4.6*(1-abs(u)/11.4)-.35, .1, .3, R) for u in np.arange(-9.6, 9.7, 1.2)]


# ---------------------------------------------------------------- the Lutheran church, 1931: dark brick, a slim tower at the street corner, a low dome behind it
def luther(k):
    if LUTHER not in k.at: return
    f = frame(*FRONT[LUTHER]); Q = tall(k, LUTHER); f.y = k.ground(*f(2.2, 0, 4)[::2])-.1; B, S, D = (.46, .34, .29), (.76, .74, .69), (.36, .25, .21); T = Q[0]; C = 2.2; HT = T[1]['y']+T[1]['h']-f.y
    for P, r in Q:
        k.blank(r); k.walls(P, r['y'], r['y']+r['h']-.02, B, .04); k.walls(P, r['y'], f.y+.8, S, .12); top = r['y']+r['h']-f.y
        if P is T[0]: continue
        k.cornice(P, r['y']+r['h']-.4, .5, .3, D); k.slab(P.buffer(.12, join_style='mitre'), f.y+4.1, f.y+4.4, S, False)
        for s in k.sides(P, f.y, 4.):
            if not outer(k, LUTHER, s, P): continue
            n = max(int(s.L/3.6), 1)
            for j in range(n): u = (j+.5)*s.L/n; k.window(s, u, 5.2, 1.5, 5.8, GLASS, S, .16, .08); [k.panel(s, u-.75, u+.75, v, v+.07, .14, S) for v in np.arange(6., 10.8, .8)]; k.window(s, u, 1.4, 1.3, 1.6, GLASS, S, .14, .08); k.window(s, u, 11.7, 1., .7, GLASS, S, .1, .08)
        p = P.buffer(-4).centroid if P.buffer(-4).area else P.centroid; k.turned(p.x, p.y, r['y']+r['h']-.1, [(8., 0), (8., 1.1), (7.2, 1.9), (4.8, 3.1), (0, 3.9)], (.44, .52, .42), 28)
    for s in k.faces(f, C, 0, -3.1, 3.12):
        back = s.o @ f.o < -.9; lo = 13.5 if back else 0
        for m in (-1, 1): k.box(s, *sorted((m*3.3, m*1.9)), lo, 27., -.4, .28, B); k.box(s, *sorted((m*3.35, m*1.85)), 26.9, 27.2, -.5, .4, D)
        k.panel(s, -.85, .85, 15.5, 23.6, .1, (.12, .11, .11)); [k.panel(s, -.85, .85, v, v+.12, .14, D) for v in np.arange(15.8, 23.5, .45)]; k.box(s, -1.9, 1.9, 23.8, HT+4.4, -.5, .02, B); k.panel(s, -.7, .7, 25.2, HT+3.4, .1, (.12, .11, .11)); [k.panel(s, -.7, .7, v, v+.12, .14, D) for v in np.arange(25.5, HT+3.3, .45)]
        if not back: k.window(s, 0, 10.6, 1.5, 2.2, GLASS, S, .16, .1)
        if s.o @ f.o > .9:
            k.window(s, 0, 7.2, 1.6, 2.6, GLASS, S, .16, .1); [k.box(s, -2.5+j*.35, 2.5-j*.35, 0, 6.2-j*.3, 0, .9-j*.2, c) for j, c in enumerate((S, tuple(q*.9 for q in S), S))]; k.panel(s, -1.35, 1.35, 1.2, 5., .92, (.24, .17, .12)); [k.panel(s, -1.35, 1.35, v, v+.08, .95, (.48, .38, .28)) for v in (2.1, 3., 3.9)]; k.panel(s, -.05, .05, 1.2, 5., .96, (.48, .38, .28)); k.box(s, -2.5, 2.5, 0, 1.2, 0, 2., S); steps(k, s, -2.5, 2.5, 0, 1.2, 4.4, 2., S, 7)
    p = f(C, HT+4.2, -3.1); k.squared(f, C, HT+4.2, -3.1, [(2.3, 0), (2.3, .5), (0, .55)], D); k.turned(p[0], p[2], p[1]+.5, [(2.05, 0), (2.05, 1.1), (2.25, 1.2), (2.2, 1.5), (1.95, 2.4), (1.2, 3.2), (.3, 3.6), (0, 3.65)], (.36, .43, .37), 20); k.spike(p[0], p[2], p[1]+4., .8, GOLD, .2); k.cross(p[0], p[2], p[1]+4.5, 1.7, f.d, IRON)


# ---------------------------------------------------------------- the Polish church on Óhegy, 1930: cream walls, a tower in four steps like a bastion, a round turret at the other end
def polish(k):
    if POLISH not in k.at: return
    f = frame(*FRONT[POLISH]); Q = tall(k, POLISH); T = Q[0]; f.y = k.ground(*f(8, 0, 2)[::2])-.1; W, K, Z = (.83, .79, .65), (.42, .37, .31), (.68, .71, .73); HT = T[1]['y']+T[1]['h']-f.y
    for P, r in Q:
        k.blank(r); k.walls(P, r['y'], r['y']+r['h']-.02, W, .04); top = r['y']+r['h']-f.y
        if P is T[0]: continue
        k.cornice(P, r['y']+r['h']-.3, .3, .45, BROWN); k.gable(f, 6.25, top, 12.6, 7.5, W, -.35, .06, K)
        for s in k.sides(P, f.y, 12.):
            if abs(s.o @ f.o) < .5: [k.arch(s, (j+.5)*s.L/5, 1.5, 1.2, 3.1, (.26, .24, .22), K, .14, .08, pointed=True) or k.box(s, j*s.L/5-.25, j*s.L/5+.25, 0, top-.4, 0, .4, W) for j in range(5)]
    [k.box(f, u-w, u+w, 9.+v, 9.+v+.35, .06, .1, (.30, .42, .48)) for u, w, v in ((6.25, .55, .35), (6.25, .18, .0), (6.25, .18, .7))]
    k.box(f, 2.6, 10.2, 0, 3.4, 0, 1.6, W); G = k.moved(f, 1.6); k.gable(G, 6.4, 3.4, 7.4, 3.2, W, -.35, .1, K); [shoulder(k, G, 6.4+m*4.1, 6.4+m*1.5, 3., 2.3, W, K, -.3, .06) for m in (-1, 1)]; k.saddle(f, 2.6, 10.2, 0, 1.4, 3.3, 3., (.42, .30, .26), 'e'); k.arch(G, 6.4, .2, 2.5, 4., (.20, .15, .12), K, .25, .1, pointed=True); disc(k, G, 6.4, 5.2, .45, .1, DARK, 12)
    c = 14.8; hw = [(0, 2.45), (4.2, 2.3), (8., 2.15), (11.4, 2.), (HT, 2.)]
    for s in k.faces(f, c, 0, -2.25, 0):
        for (a, w), (b, _) in zip(hw, hw[1:]): k.box(s, -w, w, a, b, w-.6, w, W, True); k.box(s, -w-.12, w+.12, b-.14, b+.06, w-.6, w+.14, K, True)
        F = k.moved(s, 2.45); k.arch(F, 0, 1.2, 1.1, 2., (.24, .24, .23), K, .1, .06, pointed=True); F = k.moved(s, 2.3); k.window(F, 0, 5.2, .6, .7, DARK, K, .1, .06, True); F = k.moved(s, 2.15); k.window(F, 0, 9.4, .35, .6, DARK, K, .06, .06)
        F = k.moved(s, 1.7); k.box(s, -1.7, 1.7, HT, HT+3.2, 1.2, 1.7, W, True); k.arch(F, 0, HT+.3, 1.2, 2.2, DARK, W, .1, .05, pointed=True); [k.beam(s(u, HT, 2.1), s(u, HT+1., 2.1), .05, .05, IRON) for u in np.arange(-2.1, 2.2, .42)]; k.beam(s(-2.1, HT+1., 2.1), s(2.1, HT+1., 2.1), .06, .06, IRON)
    k.squared(f, c, HT+3.1, -2.25, [(2.15, 0), (2.15, .15), (1.1, 1.8), (.45, 3.), (.05, 4.6)], Z); p = f(c, HT+7.4, -2.25); k.cross(p[0], p[2], p[1], 1.4, f.d, IRON)
    p = f(13.4, 0, -19.3); k.turned(p[0], p[2], f.y-.3, [(1.9, 0), (1.9, 8.2), (2.1, 8.3), (2.1, 8.6)], W, 18); [k.arch(around(p[0], p[2], a*math.pi/5, 1.88, f.y), 0, 6.6, .45, 1.2, DARK, K, .08, .06) for a in range(10)]; k.turned(p[0], p[2], f.y+8.2, [(2.35, 0), (.08, 4.4)], (.27, .31, .29), 16); k.cross(p[0], p[2], f.y+12.4, 1.2, f.d, IRON)


# ---------------------------------------------------------------- the Reformed church: brick with white edges, gables on every arm, two needle spires
def needle(k, f, u, e, hw, h, top, B, W, n=2):      # a square brick tower with four small gables and an eight-sided spire
    for s in k.faces(f, u, 0, e, hw):
        for m in (-1, 1): k.box(s, *sorted((m*(hw+.3), m*(hw-.55))), 0, h-.4, -.3, .32, B); prism(k, s, [(m*(hw-.1)-.4, h-.4), (m*(hw-.1), h+2.2), (m*(hw-.1)+.4, h-.4)], -.4, .4, W)
        for v in (h*.24, h*.5, h*.74): k.box(s, -hw-.1, hw+.1, v, v+.25, 0, .4, W)
        [k.arch(s, m*hw*.42, h*.52, hw*.42, h*.19, DARK, W, .16, .1) for m in (-1, 1)]; k.arch(s, 0, h*.28, hw*.5, h*.17, GLASS, W, .16, .1); k.panel(s, -hw+.6, hw-.6, h*.77, h*.9, .08, W); k.gable(s, 0, h-.3, hw*1.7, hw*1.25, W, -.6, .2, B)
        if hw > 3: disc(k, s, 0, h+1.1, .95, .26, W, 18); disc(k, s, 0, h+1.1, .78, .3, (.20, .22, .22), 18); k.beam(s(0, h+1.1, .34), s(0, h+1.7, .34), .07, .04, WHITE); k.beam(s(0, h+1.1, .34), s(.42, h+.9, .34), .07, .04, WHITE)
    p = f(u, h-.2, e); L = top-h; k.turned(p[0], p[2], p[1], [(hw*1.15, 0), (hw*.66, L*.2), (.12, L)], (.27, .29, .28), 8, math.atan2(f.d[1], f.d[0])+math.pi/8); k.spike(p[0], p[2], p[1]+L-.2, 1.8, GOLD, .24)
def reform(k):
    if REFORM not in k.at: return
    f = frame(*FRONT[REFORM]); Q = tall(k, REFORM); f.y = k.ground(*f(8, 0, 3)[::2])-.1; B, W = (.62, .42, .32), (.82, .80, .74); R = (.36, .28, .27)
    for P, r in Q:
        k.blank(r); top = r['y']+r['h']-f.y; k.walls(P, r['y'], r['y']+r['h']-.02, B, .04); k.walls(P, r['y'], f.y+.9, W, .14)
        if top > 12: continue
        for s in k.sides(P, f.y, 1.6):
            if not outer(k, REFORM, s, P): continue
            k.box(s, 0, s.L, top-.45, top, 0, .35, W); k.box(s, 0, s.L, 3.6, 3.8, 0, .16, W)
            if s.L > 5.5:
                u = s.L/2; k.gable(s, u, top, min(s.L, 9.4), 5.4, B, -.4, .08, W); [k.arch(s, u+m*.95, top+.3, .6, 2.6-abs(m)*.8, GLASS, W, .16, .12, pointed=True) for m in (-1.2, 0, 1.2)]; rose(k, s, u, 6.4, 1.35, .1, trim=W); k.saddle(s, u-min(s.L, 9.4)/2-.2, u+min(s.L, 9.4)/2+.2, -7., .2, top-.05, 5.45, R, 'e'); [k.box(s, *sorted((v, v+m)), 0, top+.6, 0, .45, B) or prism(k, s, [(v+m*.5-.5, top+.6), (v+m*.5, top+2.8), (v+m*.5+.5, top+.6)], -.3, .5, W) for v, m in ((0, 1), (s.L, -1))]
            else: k.arch(s, s.L/2, 4.3, .9, 2.6, GLASS, W, .16, .1, pointed=True)
    needle(k, f, 15.45, -3.55, 3.5, 19.6, 43., B, W); needle(k, f, 2.35, -2.3, 1.97, 14., 28., B, W)
    s = Front(f(8.7, 0, .9)[::2], f.d, 0, f.y, f.o); k.box(s, -1.9, 1.9, 0, 3.6, 0, 1.3, B); G = k.moved(s, 1.3); k.gable(G, 0, 3.6, 4.2, 2., B, -1.3, .12, W); k.saddle(s, -2.2, 2.2, 0, 1.4, 3.55, 2.1, R, 'e'); k.arch(G, 0, .3, 1.7, 3.1, (.20, .13, .10), W, .22, .08, pointed=True); k.box(G, -1.5, 1.5, 0, .3, 0, .9, STONE)


# ---------------------------------------------------------------- the Reformed church of Rákosfalva, 1929: brick, a curved gable over a deep round doorway
def rakos(k):
    if RAKOS not in k.at: return
    f = frame(*FRONT[RAKOS]); Q = tall(k, RAKOS); f.y = k.ground(*f(6.6, 0, 3)[::2])-.1; B, D, K = (.66, .53, .41), (.58, .42, .32), (.40, .40, .37); C = 6.6; T = Q[0]; HT = T[1]['y']+T[1]['h']-f.y
    for P, r in Q:
        k.blank(r); top = r['y']+r['h']-f.y; k.walls(P, r['y'], r['y']+r['h']-.02, B, .04); k.walls(P, r['y'], f.y+2.2, D, .12)
        if P is T[0]: continue
        k.cornice(P, r['y']+r['h']-.4, .4, .35, K)
        for s in k.sides(P, f.y, 6.):
            if abs(s.o @ f.o) < .5: [k.arch(s, (j+.5)*s.L/3, 3., 1.5, 3.6, GLASS, D, .3, .08, bars=2) for j in range(3)]
        F = Front(f(0, 0, .06)[::2], f.d, 0, f.y, f.o); k.gable(F, C, top, 9.6, 6.6, B, -.4, .06, K); [shoulder(k, F, C+m*6.7, C+m*2.6, top-.4, 3.4, B, K, -.4, .1) for m in (-1, 1)]; k.box(F, C-1.3, C+1.3, top+5.6, top+6.9, -.4, .1, B, True); k.box(F, C-1.5, C+1.5, top+6.9, top+7.1, -.5, .2, K, True)
    F = Front(f(0, 0, .1)[::2], f.d, 0, f.y, f.o); [k.arch(F, C+u, 7.4, w, h, (.36, .47, .55), D, .4, .1, 12, bars=2) for u, w, h in ((-2.3, 1.3, 2.1), (0, 1.4, 3.6), (2.3, 1.3, 2.1))]; k.box(F, C-3.7, C+3.7, 0, 6., 0, 1.3, B); G = k.moved(F, 1.3); k.gable(G, C, 6., 6.2, 1.2, B, -1.3, .05, K); [shoulder(k, G, C+m*3.9, C+m*1.6, 5.5, 1., B, K, -1.3, .1) for m in (-1, 1)]
    [k.arch(G, C, 1.9, w, h, c, D, .3, e, 14, sill=False) for w, h, e, c in ((4.4, 4.2, .08, D), (3.6, 3.8, .14, B), (2.9, 3.4, .2, (.12, .11, .11)))]; disc(k, G, C, 6.5, .35, .1, WHITE, 12); k.box(G, C-2.2, C+2.2, 0, 1.9, 0, 1., STONE); steps(k, G, C-1.8, C+1.8, 0, 1.9, 5., 1., STONE, 11); [k.box(G, *sorted((C+m*2.5, C+m*1.9)), 0, 1.9-j*.42, 1.+j, 2.+j, STONE, True) for m in (-1, 1) for j in range(4)]
    for s in k.faces(f, 2.08, 0, -7.9, 2.14): k.arch(s, 0, HT-4.4, 1.2, 3., DARK, D, .22, .08); [k.box(s, *sorted((m*2.2, m*1.6)), 0, HT-.5, 0, .16, D) for m in (-1, 1)]; k.box(s, -2.4, 2.4, HT-.5, HT, 0, .4, K); k.box(s, -2.2, 2.2, HT-5.2, HT-4.9, 0, .2, K)
    k.squared(f, 2.08, HT-.05, -7.9, [(2.7, 0), (1.9, .9), (.06, 5.6)], (.36, .37, .37)); p = f(2.08, HT+5.2, -7.9); k.spike(p[0], p[2], p[1], 1.3, GOLD, .18)


# ---------------------------------------------------------------- the Conti chapel, 1740s: ochre, a high attic between two hollow curves, a small square belfry
def conti(k):
    if CONTI not in k.at: return
    f = frame(*FRONT[CONTI]); P, r = k.one(CONTI); k.blank(r); f.y = k.ground(*f(1.9, 0, 2)[::2])-.1; H = r['y']+r['h']-f.y; Y, S, W, C = (.80, .69, .43), (.70, .66, .57), (.82, .80, .74), f.L/2; k.walls(P, r['y'], r['y']+r['h']-.02, Y, .04); k.walls(P, r['y'], f.y+.5, S, .1); k.cornice(P, f.y+H-.4, .4, .35, S)
    for s in k.sides(P, f.y, 6.):
        if abs(s.o @ f.o) < .5: k.arch(s, s.L/2, 1.9, 1.1, 2.1, GLASS, S, .16, .08, bars=1)
    k.arch(f, C, .1, 1.4, 2.9, (.34, .22, .15), S, .2, .1); [k.box(f, *sorted((C+m*1.8, C+m*1.35)), 0, H-.4, 0, .2, S) for m in (-1, 1)]; k.panel(f, C-1., C+1., 3.6, 4.4, .08, W)
    g = Front(f(0, 0, -1.42)[::2], f.d, 0, f.y, f.o); [shoulder(k, g, C+m*3.45, C+m*1.85, H, 2.7, Y, S, -.4, .05) for m in (-1, 1)]; k.box(f, C-1.85, C+1.85, H, H+2.9, -1.8, 0, Y, True); [k.box(f, *sorted((C+m*1.85, C+m*1.5)), H, H+2.9, 0, .1, W) for m in (-1, 1)]; k.box(f, C-2.1, C+2.1, H+2.9, H+3.2, -2., .3, S, True); disc(k, f, C, H+1.7, .62, .14, S, 14)
    t = H+3.2; k.squared(f, C, t, -.9, [(1.15, 0), (1.15, 1.7)], Y); k.squared(f, C, t+1.7, -.9, [(1.3, 0), (1.3, .15), (1.1, .2), (1.1, 2.5), (1.4, 2.6), (1.4, 2.85), (.95, 2.9), (.85, 3.1), (1.05, 3.5), (.85, 3.8), (0, 3.9)], W)
    for s in k.faces(f, C, 0, -.9, 1.1): k.arch(s, 0, t+2.1, 1.1, 1.8, (.18, .15, .13), S, .14, .05); [k.panel(s, -.5, .5, v, v+.07, .1, (.34, .28, .23)) for v in np.arange(t+2.2, t+3.6, .18)]
    p = f(C, t+5.5, -.9); k.cross(p[0], p[2], p[1], 1.6, f.d, IRON); k.beam(tuple(np.array(p)+(f.d[0]*.22, .8, f.d[1]*.22)), tuple(np.array(p)+(-f.d[0]*.22, .8, -f.d[1]*.22)), .07, .07, IRON)


# ---------------------------------------------------------------- the ceremony hall of the Jewish cemetery in Kozma utca, 1891: white, two corner blocks that carry stone domes like urns, three arches between them
def kozma(k):
    if KOZMA not in k.at: return
    f = frame(*FRONT[KOZMA]); Q = tall(k, KOZMA); M = Q[0]; f.y = k.ground(*f(12, 0, 4)[::2])-.1; W, S, D = (.89, .88, .85), (.66, .64, .59), (.44, .22, .14); H = M[1]['y']+M[1]['h']-f.y; C = 12.45
    for P, r in Q:
        k.blank(r); top = r['y']+r['h']-f.y; k.walls(P, r['y'], r['y']+r['h']-.02, W, .04); k.cornice(P, r['y']+r['h']-.45, .5, .4, W)
        for s in k.sides(P, f.y, 3.):
            if not outer(k, KOZMA, s, P) or P is M[0] and s.o @ f.o > .9: continue
            [k.box(s, u-.14, u+.14, top-1.1, top-.45, 0, .32, W) for u in np.arange(.4, s.L, .9)]
            if s.L > 5: n = max(round(s.L/5.), 1); [k.window(s, (j+.5)*s.L/n, 2.2, 1.7, 2.2, (.30, .27, .24), W, .18, .08) for j in range(n)]
    for a, b in ((-.3, 6.7), (18.2, 25.2)):
        k.slab(area(f, a, b, -7., .8), f.y-.4, f.y+H+1.1, W); m = (a+b)/2
        for s, L in ((Front(f(a, 0, .8)[::2], f.d, 0, f.y, f.o), 7.), (Front(f(a, 0, -7.)[::2], f.o, 0, f.y, -f.d), 7.8), (Front(f(b, 0, .8)[::2], -f.o, 0, f.y, f.d), 7.8)): k.box(s, -.3, L+.3, H-1.2, H-.8, 0, .3, W); [k.box(s, u-.15, u+.15, H-.8, H-.1, 0, .35, W) for u in np.arange(.4, L, .85)]; k.box(s, -.35, L+.35, H-.1, H+.35, 0, .5, W); k.box(s, -.2, L+.2, 0, .8, 0, .2, S); [k.panel(s, L/2-.28, L/2+.28, v, v+1.5, .06, DARK) for v in (3., 6.6)]; k.box(s, 0, L, 5.4, 5.6, 0, .12, W)
        p = f(m, H+1., -3.1); k.squared(f, m, H+1., -3.1, [(2.8, 0), (2.8, .5), (2.3, .6)], W); k.turned(p[0], p[2], p[1]+.5, [(2.4, 0), (1.8, .7), (1.55, 1.), (1.9, 1.5), (2.1, 2.3), (2., 3.3), (1.75, 3.9), (1.5, 4.), (1.5, 4.25), (0, 4.4)], S, 24)
    F = k.moved(f, .06); k.box(F, 6.7, 18.2, H-1.2, H-.8, 0, .3, W); [k.box(F, u-.15, u+.15, H-.8, H-.1, 0, .35, W) for u in np.arange(7., 18.2, .85)]; k.box(F, 6.7, 18.2, H-.1, H+.35, 0, .5, W); k.box(F, 6.7, 18.2, 0, .3, 0, 1.4, STONE)
    for u in (C-3.7, C, C+3.7):
        k.panel(F, u-1.15, u+1.15, .3, 4.1, .05, D); k.panel(F, u-.04, u+.04, .3, 4.1, .08, DARK); [k.panel(F, u-1.15, u+1.15, v, v+.07, .08, (.30, .14, .09)) for v in (1.5, 2.8)]
        for j in range(16): a, b = math.pi*j/16, math.pi*(j+1)/16; [k.quad(F(u+R0*math.cos(a), 6.+R0*math.sin(a), e), F(u+R0*math.cos(b), 6.+R0*math.sin(b), e), F(u+R1*math.cos(b), 6.+R1*math.sin(b), e), F(u+R1*math.cos(a), 6.+R1*math.sin(a), e), c) for R0, R1, e, c in ((1.45, 1.8, .5, W), (1.05, 1.45, .3, tuple(q*.94 for q in W)), (0, 1.05, .06, (.17, .18, .19)))]
        k.box(F, u-1.8, u+1.8, 5.5, 6., 0, .55, W)
    for u in (C-5.55, C-1.85, C+1.85, C+5.55): [k.pillar(F, u+v, .3, 5., .3, .62, W, 12) for v in ((-.0,) if abs(u-C) > 3 else (-.36, .36))]; k.box(F, u-.8, u+.8, 5.1, 5.6, 0, 1., W)


# ---------------------------------------------------------------- the New Public Cemetery: the gate of 1908 with its tower, the mortuary behind columns
def gate(k):
    if GATE not in k.at: return
    f = frame(*FRONT[GATE]); P, r = k.one(GATE); k.blank(r); f.y = k.ground(*f(7, 0, 3)[::2])-.1; H = r['y']+r['h']-f.y; Y, W, R = (.80, .64, .33), (.85, .81, .70), (.55, .33, .24); C = f.L/2; k.walls(P, r['y'], r['y']+r['h']-.02, Y, .04); k.walls(P, r['y'], f.y+.7, STONE, .12); k.cornice(P, f.y+H-.5, .5, .6, W); w = 3.3
    for s in (Front(f(C, 0, 0)[::2], f.d, 0, f.y, f.o), Front(f(C, 0, -6.8)[::2], -f.d, 0, f.y, -f.o)):
        k.arch(s, 0, 0, 3.2, 4.9, (.22, .20, .18), W, .35, .1, 14, sill=False); [k.box(s, u-.4, u+.4, 0, H-.5, 0, .3, W) for u in (-6.5, -2.4, 2.4, 6.5)]; [k.pillar(s, u, 0, 4.4, .32, .9, W, 12) for u in (-5.6, -4.3, -3.1, 3.1, 4.3, 5.6)]; [k.box(s, *sorted((m*2.7, m*6.1)), 4.4, 4.9, 0, 1.3, W) for m in (-1, 1)]; [k.panel(s, m*4.4-1.2, m*4.4+1.2, .5, 3.6, .1, (.26, .22, .18)) for m in (-1, 1)]
    prof = [(3.5, 0), (3.2, 1.2), (2.75, 2.6), (2.45, 4.2), (2.35, 5.4)]; k.squared(f, C, H, -3.4, prof, Y); t = H+5.4; k.squared(f, C, t, -3.4, [(2.3, 0), (2.3, 7.), (2.6, 7.2), (2.95, 7.5), (2.95, 7.8), (2.2, 8.4), (1.5, 9.), (1.5, 10.6), (1.8, 10.8), (1.1, 11.6), (.1, 13.)], Y)
    for s in k.faces(f, C, 0, -3.4, 2.3):
        for m in (-1, 1): k.box(s, *sorted((m*2.4, m*1.75)), t, t+7., 0, .14, W); k.beam(s(m*3.4, H+.1, 1.25), s(m*2.4, t, .1), .4, .3, W)
        k.arch(s, 0, t+3.6, 1.5, 2.9, (.16, .15, .14), W, .22, .08); disc(k, s, 0, t+1.9, .85, .1, W, 18); disc(k, s, 0, t+1.9, .68, .13, (.86, .85, .80), 18); k.beam(s(0, t+1.9, .16), s(0, t+2.45, .16), .06, .04, IRON); k.beam(s(0, t+1.9, .16), s(.35, t+1.75, .16), .06, .04, IRON); k.arch(s, 0, H+2., 1.1, 2., (.20, .18, .16), W, .18, .75)
        k.box(s, -2.9, 2.9, t+7., t+7.2, 0, .55, R); k.arch(k.moved(s, -.8), 0, t+9.2, .8, 1.2, DARK, W, .1, .06)
    p = f(C, t+12.8, -3.4); k.spike(p[0], p[2], p[1], 1.4, IRON, .14); k.cross(p[0], p[2], p[1]+1., 1.1, f.d, IRON)
def mortuary(k):
    if MORTUARY not in k.at: return
    f = frame(*FRONT[MORTUARY]); P, r = k.one(MORTUARY); k.blank(r); f.y = k.ground(*f(25, 0, 4)[::2])-.1; H = r['y']+r['h']-f.y; W, D = (.88, .87, .84), (.42, .33, .27); k.walls(P, r['y'], r['y']+r['h']-.02, W, .04); k.walls(P, r['y'], f.y+.8, STONE, .1); k.cornice(P, f.y+H-.5, .5, .4, W)
    for s in k.sides(P, f.y, 6.):
        if s.L > 20 and s.o @ f.o < .9 or 6 < s.L < 20 and abs(s.o @ f.o) < .5: n = max(round(s.L/4.4), 1); [k.arch(s, (j+.5)*s.L/n, 1.6, 1.6, 3.1, GLASS, W, .2, .08, bars=2) for j in range(n)]
    k.box(f, 14.5, 35.4, H-1.3, H+.05, 0, 2.5, W, True); k.box(f, 14.5, 35.4, 0, .75, 0, 2.4, STONE); steps(k, f, 21., 29., 0, .75, 4., 2.4, STONE, 4)
    for j in range(8): u = 15.6+j*2.67; k.pillar(f, u, .75, H-2.05, .42, 1.9, W, 14)
    for j in range(7): u = 16.9+j*2.67; k.arch(f, u, .75, 2., 3.7, D, W, .16, .08, 12, bars=1, sill=False); [k.beam(f(u, 3.4, .14), f(u+.9*math.cos(a), 3.4+.9*math.sin(a), .14), .05, .05, W) for a in np.arange(1, 6)*math.pi/6]
    for u in (11.05, 38.95): s = Front(f(u, 0, 2.62)[::2], f.d, 0, f.y, f.o); k.gable(s, 0, H, 7.2, 1.5, W, -4., .3, W); [k.box(s, *sorted((m*3.3, m*2.5)), .8, H-.5, 0, .2, W) for m in (-1, 1)]; k.arch(s, 0, .3, 1.7, 3.6, D, W, .25, .1)


# ---------------------------------------------------------------- the hotel tower at the fair: upright strips in greys and lilac
def hotel(k):
    if HOTEL not in k.at: return
    P, r = k.one(HOTEL); k.blank(r); y, h = r['y'], r['h']; g = k.ground(P.centroid.x, P.centroid.y); H = y+h-g; C = ((.60, .61, .66), (.65, .66, .71), (.55, .56, .62), (.68, .69, .73), (.62, .62, .66)); k.walls(P, y, y+h, C[1], .04); n = 23; sh = (H-5.)/n; M = (.48, .49, .54)
    for s in k.sides(P, g, 2.):
        rng = np.random.default_rng(int(abs(s.a[0]*7+s.a[1]*3))); k.panel(s, 0, s.L, 0, 4.6, .08, (.18, .21, .24)); m = max(round(s.L/1.25), 1); w = s.L/m
        for j in range(m):
            v = 4.6
            while v < H-1.: b = min(v+sh*rng.integers(2, 7), H-.5); c = (.27, .29, .37) if rng.random() < .06 else C[rng.integers(5)]; k.panel(s, j*w+.03, (j+1)*w-.03, v, b-.06, .08, c); v = b
        if s.L > 5:
            for j in {1, m-2}: [k.panel(s, j*w+.1, (j+1)*w-.1, 5.+i*sh+.6, 5.+i*sh+2.3, .12, (.45, .54, .66) if rng.random() < .7 else (.34, .40, .50)) for i in range(n)]
        k.box(s, 0, s.L, H-.5, H+.7, -.2, .12, C[2])
    s = min(k.sides(P, g, 9.), key=lambda q: q(q.L/2, 0, 0)[0]); [k.box(s, u-.15, u+.15, H+a, H+4., -.2, .1, M, True) for u, a in ((.15, .5), (s.L-.15, .5))]; [k.beam(s(u, H+3.8, .1), s(u, H+3.8, -9.), .3, .3, M) for u in (.15, s.L/2, s.L-.15)]; k.beam(s(0, H+3.8, .1), s(s.L, H+3.8, .1), .3, .4, M)      # an open frame over one wing
    c = P.centroid; k.drum(c.x, c.y, y+h, 4.2, 4.2, 3.4, (.56, .57, .62), 24)

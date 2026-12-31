"""Kispest, Pesterzsébet and Csepel: the three churches on Templom tér, St Elisabeth, the town hall of Pesterzsébet, two churches of Csepel, the main gate and the concrete water tower of the Csepel Works, brick for its old halls. Only outer blocks: +5+5, +5+6, +6+5, +6+6, +8+5.
Mapped: all outlines and the place of the water tower. From free photographs, only looked at: the forms, colours and which end carries the tower; heights of towers measured on them against the mapped widths.
Guessed: all heights in metres, the backs of the churches, the size of the water tower (35 m high, 23 m wide), which halls of the works are of brick (every second one)."""
import math
import numpy as np, shapely
from shapely.geometry import Point, Polygon, box
from kit import Front, Kit, GLASS, DARK, PALE, STONE, WHITE, GOLD, IRON
from outerpest import area, disc, frame, steps
from rozsadomb import around, pieces, tall
from obuda import prism, shoulder
KRC, KEV, KREF, PER, PTH, CRC, CJS, CGATE = 371798346, 743625370, 743625368, 373716096, 5781099, 99049004, 111312443, 661214954; WATER = 3293396182
PLAIN = {KRC, KEV, KREF, PER, PTH, CRC, CJS, CGATE}
FRONT = {KRC: ((6597., 4895.9), (6601.6, 4900.5)), KEV: ((6567.1, 5015.6), (6570.7, 5019.1)), KREF: ((6485.1, 4950.3), (6481.8, 4953.7)), PER: ((3881.3, 6422.5), (3877.4, 6418.)), PTH: ((3481.6, 6794.3), (3533.2, 6751.1)), CRC: ((1022., 7386.6), (1022.6, 7368.7)), CJS: ((1048.3, 8643.6), (1057.2, 8633.5)), CGATE: ((789.6, 7439.5), (788.9, 7462.6))}
FACTORY = box(-900, 6050, 960, 8050); BRICKS = ['#a89a84', '#9c8d78', '#9a8272', '#8c7264', '#aba08c']
COPPER, SLATE = (.36, .52, .46), (.27, .28, .30)


# ---------------------------------------------------------------- on the map
def prepare(final):
    out = []; own = area(frame(*FRONT[CJS]), -.5, 4.7, -4.8, .5)      # the tower is mapped as a part of its own and cut out of the church
    cut = [it['g'].buffer(.05, join_style='mitre') for it in final if it['id'] not in FRONT and own.contains(it['g'].centroid)]
    for it in final:
        if it['id'] not in FRONT and own.contains(it['g'].centroid): continue
        i, t, P = it['id'], it['t'], it['g']; bt = t.get('building')
        if i not in FRONT:
            if bt in ('yes', 'industrial', 'warehouse') and not it['part'] and P.area > 200 and FACTORY.contains(P.centroid) and not t.get('building:material') and not t.get('building:colour') and not t.get('start_date') and i % 2: it = {**it, 't': {**t, 'building': 'industrial', 'building:material': 'brick', 'building:colour': BRICKS[i % 5]}}
            out.append(it); continue
        f = frame(*FRONT[i]); bare = {k: v for k, v in t.items() if not k.startswith(('building:l', 'height', 'roof:', 'building:m', 'building:c'))}; left = P
        if i == CJS: P = left = shapely.union_all([P, *cut])
        def put(a, wall, roof=0, shape='flat', kind='church', **q):
            nonlocal left
            g = left.intersection(a) if a is not None else left; left = left.difference(a.buffer(.03)) if a is not None else Polygon()
            for s in pieces(g): out.append({**it, 'g': s, 'part': False, 't': {**bare, 'building': kind, 'height': str(wall+roof), 'roof:height': str(roof), 'roof:shape': shape, **{k.replace('_', ':'): v for k, v in q.items()}}})
        if i == KRC: W = dict(building_colour='#b57850', roof_colour='#786a60'); put(area(f, 0, 6.5, -6.5, .2), 33, **W); put(area(f, -5, 11.6, -40.05, -5), 9.6, 8.8, 'gabled', **W); put(None, 9, 6, 'hipped', **W)
        elif i == KEV: W = dict(building_colour='#dfd6bd', roof_colour='#77736d'); put(area(f, -.1, 5.1, -5., .2), 22.5, **W); put(area(f, -6, 11, -24.5, -4.6), 8, 5.4, 'gabled', **W); put(None, 5, 3, 'hipped', **W)
        elif i == KREF: W = dict(building_colour='#e4e1da', roof_colour='#6e4a40'); put(area(f, -.1, 4.8, -4.2, .2), 19.5, **W); put(None, 8.4, 5.6, 'hipped', **W)
        elif i == PER: W = dict(building_colour='#a8694c', roof_colour='#7c5a4c'); put(area(f, -.05, 6., -6., .2), 32, **W); put(area(f, -4.2, 10.2, -43., -5.8), 12.4, 8.6, 'gabled', **W); put(None, 11, 6.5, 'hipped', **W)
        elif i == CRC: W = dict(building_colour='#cbaaa0', roof_colour='#8a4a3d'); put(area(f, 6.2, 11.7, -5.5, .2), 19, **W); put(area(f, -.2, 18.1, -33.3, .2), 9.2, 6.4, 'gabled', **W); put(None, 5, 3.4, 'hipped', **W)
        elif i == CJS: W = dict(building_colour='#dcc890', roof_colour='#96504a'); put(area(f, -.2, 4.5, -4.6, .2), 16.5, **W); put(area(f, -.2, 13.7, -21.1, .2), 8, 5.6, 'gabled', **W); put(None, 4.4, **W)
        elif i == PTH:
            W = dict(kind='public', building_colour='#ddd8cb', roof_colour='#9a6a55', building_levels='2'); put(area(f, 0, 11.5, -12, 1), 8.4, 6.6, 'pyramidal', **W); put(area(f, 55.8, 68, -12, 1), 8.4, 6.6, 'pyramidal', **W); put(area(f, 23, 45, -17, 1), 9.8, 6.4, 'hipped', **W); put(area(f, 11.5, 55.8, -14.5, 1), 8., 4.6, 'gabled', **W); put(None, 7.6, **{**W, 'roof_colour': '#8d9294'})
        elif i == CGATE: continue      # drawn whole: a road runs through it
    final[:] = out


def clear(g):
    F = {i: frame(*FRONT[i]) for i in FRONT}
    return shapely.union_all([area(F[KRC], -5, 12, 0, 22), area(F[KEV], -4, 9, 0, 14), area(F[KREF], -4, 9, 0, 12), area(F[PER], -6, 12, 0, 24), area(F[PTH], 24, 44, -4, 24), area(F[CRC], 0, 18, 0, 16), area(F[CJS], -2, 16, 0, 14), area(F[CGATE], -2, 25, -10, 14), Point(150, 7834).buffer(13)])
def build(g):
    k = Kit(g); n0 = len(k.sink.v)
    for part in (kispest, lutheran, reformed, elisabeth, cityhall, csepel, heart, factory_gate, water): part(k)
    if len(k.sink.v) > n0: print('south Pest: tris', (len(k.sink.v)-n0)//3)


# ---------------------------------------------------------------- shared by the churches
def open_side(k, i, s, P):      # how high the house next to this wall stands; 0: the wall is free
    m = s(s.L/2, 0, .5); return max([r['y']+r['h']-s.y for q, r in k.at[i] if q is not P and q.contains(Point(m[0], m[2]))] or [0])
def body(k, i, f, W, trim, foot, wide=1.3, step=4.6, butt=None, pointed=False, skip=()):
    """walls, foot, cornice and round-headed windows of all pieces; returns them, the tower first"""
    Q = tall(k, i)
    for n, (P, r) in enumerate(Q):
        k.blank(r); y, h = r['y'], r['h']; k.walls(P, y, y+h-.02, W, .04); k.walls(P, y, f.y+1.1, foot, .1)
        if n == 0: continue
        k.cornice(P, y+h-.35, .35, .35, trim)
        for s in k.sides(P, f.y, 2.6):
            low = open_side(k, i, s, P); t = y+h-f.y
            if t-low < 3 or s.o @ f.o > .9 and s(s.L/2, 0, 0)[0] and n in skip: continue
            c = max(round(s.L/step), 1)
            for j in range(c): u = (j+.5)*s.L/c; hh = min((t-low)*.52, 5.5); k.arch(s, u, low+(t-low)*.3, min(wide, s.L*.3), hh, (.18, .21, .24), trim, .2, .08, pointed=pointed)
            if butt and not low: [k.box(s, u-.4, u+.4, 0, t-1.4, 0, .7, W) or k.quad(s(u-.45, t-1.4, .75), s(u+.45, t-1.4, .75), s(u+.45, t-.5, 0), s(u-.45, t-.5, 0), butt) for u in np.linspace(.4, s.L-.4, c+1)]
    return Q
def clock(k, s, y, r, trim): disc(k, s, 0, y, r, .12, trim, 22); disc(k, s, 0, y, r*.84, .16, (.88, .87, .82), 22); k.beam(s(0, y, .2), s(0, y+r*.6, .2), .07, .04, IRON); k.beam(s(0, y, .2), s(r*.42, y-r*.2, .2), .07, .04, IRON)
def louvres(k, s, u, y, w, h, trim, pointed=False): k.arch(s, u, y, w, h, DARK, trim, .16, .1, pointed=pointed); [k.panel(s, u-w*.45, u+w*.45, v, v+.1, .13, tuple(c*.7 for c in trim)) for v in np.arange(y+.25, y+h-w*.5, .42)]
def top(f, T): return T[1]['y']+T[1]['h']-f.y
def eight(k, f, u, y, e, r, h, col, n=8): p = f(u, y, e); k.turned(p[0], p[2], p[1], [(r, 0), (r*.5, h*.45), (.06, h)], col, n, math.atan2(f.d[1], f.d[0])+math.pi/n); return p


# ---------------------------------------------------------------- Kispest: Our Lady, orange brick and a green spire; the Lutherans' battlements and frieze; the white Reformed church
def kispest(k):
    if KRC not in k.at: return
    f = frame(*FRONT[KRC]); f.y = k.ground(*f(3, 0, 3)[::2])-.1; B, S, D = (.63, .43, .29), (.74, .62, .48), (.50, .33, .24); Q = body(k, KRC, f, B, D, (.50, .44, .38), butt=(.45, .36, .31), pointed=False); C, h = 3.25, 3.25; HT = top(f, Q[0])
    g = Front(f(0, 0, -5.2)[::2], f.d, 0, f.y, f.o); k.gable(g, 3.35, 9.6, 15.9, 9., B, -.35, .1, D); [prism(k, g, [(3.35+m*u-.5, 0), (3.35+m*u-.5, t), (3.35+m*u, t+1.2), (3.35+m*u+.5, t), (3.35+m*u+.5, 0)], 0, 1., B) for m in (-1, 1) for u, t in ((7.7, 8.6), (5., 11.))]; [k.arch(g, 3.35+m*6.3, 1.6, 1., 5.2, D, B, .16, .1) for m in (-1, 1)]
    for m in (-1, 1): p = f(C+m*4., 0, -4.); k.turned(p[0], p[2], f.y, [(1.1, 0), (1.1, 15.5), (1.35, 15.7), (1.35, 16.2)], B, 8); k.turned(p[0], p[2], f.y+16.1, [(1.35, 0), (.06, 6.4)], COPPER, 8)
    for s in k.faces(f, C, 0, -h, h):
        lo = 18 if s.o @ f.o < -.9 else 0
        for m in (-1, 1): k.box(s, *sorted((m*(h+.35), m*(h-.75))), lo, HT-.3, -.3, .4, B); k.box(s, *sorted((m*(h+.6), m*(h-.95))), lo, 10., -.3, .8, B); prism(k, s, [(m*(h-.2)-.45, HT-.3), (m*(h-.2), HT+2.4), (m*(h-.2)+.45, HT-.3)], -.45, .45, S)
        for v in (10., 16.6, 20.4, 27.2, HT-.5): v > lo and k.box(s, -h-.3, h+.3, v, v+.35, 0, .5, D if v < 30 else S)
        [k.arch(s, u, 17.2, .45, 2.8, DARK, S, .1, .08) for u in np.arange(-1.8, 1.9, .9)]; [louvres(k, s, u, 21., .85, 5.8, S) for u in (-1.35, 0, 1.35)]; clock(k, s, 29.7, 1.35, S); k.gable(s, 0, HT-.1, 5., 3.2, COPPER, -1.2, .2)
        if s.o @ f.o > .9: k.arch(s, 0, 8.4, 2.6, 6., (.72, .70, .64), S, .3, .1); [k.arch(s, u, 14.9, .5, 1.3, DARK, S, .1, .08) for u in (-1.6, -.8, 0, .8, 1.6)]; k.box(s, -2.7, 2.7, 0, 5.4, 0, 1.5, B); G = k.moved(s, 1.5); k.gable(G, 0, 5.3, 5.2, 3.6, B, -1.4, .12, S); [k.arch(G, 0, .5, w, y, c, S, .3, e, 14, sill=False) for w, y, c, e in ((3.4, 5.2, D, .1), (2.4, 4.4, (.10, .08, .07), .18))]; steps(k, G, -2.6, 2.6, 0, .5, 1.6, .1, STONE, 3)
    p = eight(k, f, C, HT-.1, -h, 3.6, 17., COPPER); k.spike(p[0], p[2], p[1]+16.6, 1.4, GOLD, .24); k.cross(p[0], p[2], p[1]+17.6, 1.6, f.d, GOLD)
def lutheran(k):
    if KEV not in k.at: return
    f = frame(*FRONT[KEV]); f.y = k.ground(*f(2.5, 0, 3)[::2])-.1; W, Y, T, R = (.85, .82, .74), (.84, .70, .42), (.72, .62, .46), (.60, .34, .27); Q = body(k, KEV, f, W, T, (.62, .56, .48)); C, h = f.L/2, 2.55; HT = top(f, Q[0]); g = Front(f(0, 0, -4.75)[::2], f.d, 0, f.y, f.o); k.gable(g, C, 8., 15.2, 5.7, Y, -.35, .1, T); k.box(g, C-7.5, C+7.5, 1.1, 8., -.1, .08, Y); [k.arch(g, C+m*5., 2.4, 1.2, 3.6, (.18, .21, .24), T, .2, .14) for m in (-1, 1)]
    for P, r in Q[1:]:
        for s in k.sides(P, f.y, 8.):      # the red ribbon under the eaves
            t = r['y']+r['h']-f.y
            if abs(s.o @ f.o) < .5 and t > 7: [k.box(s, u, u+.55, t-1.7+.35*(j % 2), t-1.55+.35*(j % 2), 0, .1, R) or k.box(s, u+.45, u+.55, t-1.7, t-1.2, 0, .1, R) for j, u in enumerate(np.arange(.3, s.L-.6, .55))]
    for s in k.faces(f, C, 0, -h, h):
        lo = 9 if s.o @ f.o < -.9 else 0
        for v in (12.6, 17.2): k.box(s, -h-.1, h+.1, v, v+.3, 0, .25, T)
        [k.box(s, u, u+.42, v+.3*(j % 2), v+.14+.3*(j % 2), 0, .08, R) for v in (13.4, 14.4, 15.4) for j, u in enumerate(np.arange(-2.3, 2., .42))]; [k.arch(s, u, 17.8, .62, 3.6, DARK, Y, .1, .1) for u in (-1.7, -.85, 0, .85, 1.7)]; k.box(s, -h-.35, h+.35, HT-.7, HT, -.3, .35, Y); [k.box(s, u-.32, u+.32, HT, HT+.9, -.1, .35, Y, True) for u in np.arange(-2.45, 2.6, .98)]
        if s.o @ f.o > .9: k.arch(s, 0, .5, 2., 3.8, (.34, .22, .14), T, .35, .14); k.arch(s, 0, 7.6, 1.1, 3.4, (.18, .21, .24), T, .18, .1); disc(k, s, 0, 6., .7, .12, T, 16); steps(k, s, -1.8, 1.8, 0, .5, 1.5, .1, STONE, 3)
    k.squared(f, C, HT-.1, -h, [(2.4, 0), (.08, 8.6)], (.52, .57, .60)); p = f(C, HT+8.3, -h); k.spike(p[0], p[2], p[1], 1.1, GOLD, .2); k.cross(p[0], p[2], p[1]+.8, 1.4, f.d, IRON)
def reformed(k):
    if KREF not in k.at: return
    f = frame(*FRONT[KREF]); f.y = k.ground(*f(2.4, 0, 3)[::2])-.1; W, T = (.88, .87, .84), (.78, .74, .66); Q = body(k, KREF, f, W, T, (.60, .42, .32), butt=(.45, .30, .25)); C, h = f.L/2, 2.4; HT = top(f, Q[0])
    for s in k.faces(f, C, 0, -2.1, h):
        for v in (8.4, 13.4, HT-.4): k.box(s, -h-.1, h+.1, v, v+.32, 0, .3, T)
        louvres(k, s, 0, 14.4, 1.3, 3.4, T); k.gable(s, 0, HT, 4.4, 2.6, W, -1., .1, T); clock(k, s, HT+.9, .7, T); [k.box(s, *sorted((m*h, m*(h-.5))), 0, HT, 0, .15, W) for m in (-1, 1)]
        if s.o @ f.o > .9: k.arch(s, 0, .4, 1.8, 3.6, (.30, .20, .14), T, .3, .12); k.arch(s, 0, 9.4, .9, 2.6, (.18, .21, .24), T, .18, .1)
    p = eight(k, f, C, HT, -2.1, 2.9, 14.4, SLATE); k.spike(p[0], p[2], p[1]+14.1, 1.5, GOLD, .26)


# ---------------------------------------------------------------- Pesterzsébet: St Elisabeth, brown brick with white panels, a green spire and two round side towers; the town hall
def elisabeth(k):
    if PER not in k.at: return
    f = frame(*FRONT[PER]); f.y = k.ground(*f(3, 0, 4)[::2])-.1; B, W = (.56, .36, .27), (.84, .81, .74); Q = body(k, PER, f, B, W, (.62, .56, .48), 1.2, 4.4, butt=W); C, h = f.L/2, 3.; HT = top(f, Q[0]); g = Front(f(0, 0, -5.9)[::2], f.d, 0, f.y, f.o)
    k.gable(g, C, 12.3, 13.6, 7.6, B, -.35, .1, W); [k.box(g, *sorted((C+m*3.3, C+m*6.4)), 1.2, 11.6, 0, .08, W) or k.arch(g, C+m*4.6, 3., 1.1, 6., (.17, .20, .23), B, .2, .12) for m in (-1, 1)]
    for m in (-1, 1):
        p = f(C+m*7., 0, -3.4); k.turned(p[0], p[2], f.y-.3, [(2., 0), (2., 14.6), (2.3, 14.9), (2.3, 15.4)], B, 8, math.pi/8); k.turned(p[0], p[2], f.y+15.3, [(2.35, 0), (.08, 7.2)], SLATE, 8, math.pi/8); k.cross(p[0], p[2], f.y+22.3, 1., f.d, GOLD)
        for a in range(8): s = around(p[0], p[2], a*math.pi/4, 1.87, f.y); k.panel(s, -.5, .5, 2., 11., .04, W); k.arch(s, 0, 3.4, .5, 4.4, DARK, B, .1, .07); disc(k, s, 0, 13., .34, .06, DARK, 10); k.box(s, -.8, .8, 11.6, 11.9, -.1, .12, W)
    for s in k.faces(f, C, 0, -h, h):
        lo = 20.5 if s.o @ f.o < -.9 else 0
        for m in (-1, 1): k.box(s, *sorted((m*(h+.3), m*(h-.85))), lo, HT-.3, -.3, .35, B); prism(k, s, [(m*(h-.2)-.42, HT-.3), (m*(h-.2), HT+2.2), (m*(h-.2)+.42, HT-.3)], -.4, .4, W); [k.box(s, *sorted((m*(h+.4), m*(h-.95))), v, v+.3, -.3, .45, W) for v in (11.6, 16.2, 20.2, 26.) if v >= lo]
        k.panel(s, -2.1, 2.1, 20.6, 26., .06, W); [louvres(k, s, u, 20.9, .95, 4.8, B) for u in (-.95, .95)]; [k.arch(s, u, 16.7, .4, 3., DARK, W, .1, .07) for u in (-1.2, -.4, .4, 1.2)]; [k.panel(s, u-.16, u+.16, 26.5, 27.6, .08, W) for u in np.arange(-1.9, 2., .55)]; k.gable(s, 0, 28., 5.4, 5.6, W, -1.4, .2, B); disc(k, s, 0, 29.9, 1.15, .3, B, 22); disc(k, s, 0, 29.9, .95, .34, (.24, .42, .36), 22); k.beam(s(0, 29.9, .38), s(0, 30.5, .38), .07, .04, GOLD); k.beam(s(0, 29.9, .38), s(.4, 29.7, .38), .07, .04, GOLD)
        if s.o @ f.o > .9: disc(k, s, 0, 9.6, 1.75, .1, W, 24); disc(k, s, 0, 9.6, .5, .16, DARK, 12); [disc(k, s, 1.05*math.cos(a), 9.6+1.05*math.sin(a), .42, .16, DARK, 10) for a in np.arange(8)*math.pi/4]; [k.arch(s, u, 12.4, .5, 1.6, DARK, W, .1, .08) for u in (-1., 0, 1.)]; k.box(s, -2.6, 2.6, 0, 4.8, 0, 1.6, B); G = k.moved(s, 1.6); k.gable(G, 0, 4.7, 5.2, 3.4, B, -1.5, .14, W); [k.arch(G, 0, .6, w, y, c, W, .28, e, 14, True, sill=False) for w, y, c, e in ((3.4, 5., B, .1), (2.4, 4.2, (.24, .15, .10), .18))]; steps(k, G, -2.6, 2.6, 0, .6, 1.8, .1, STONE, 4)
    p = eight(k, f, C, HT, -h, 3.3, 16.5, COPPER); k.spike(p[0], p[2], p[1]+16.1, 1.3, GOLD, .22); k.cross(p[0], p[2], p[1]+17., 1.6, f.d, GOLD)
def cityhall(k):
    if PTH not in k.at: return
    f = frame(*FRONT[PTH]); W, B, K = (.85, .82, .75), (.42, .30, .25), (.78, .72, .60)
    for P, r in k.at[PTH]:
        k.blank(r); y, h = r['y'], r['h']; k.walls(P, y, y+h-.02, W, .04); k.walls(P, y, y+1., K, .1); k.cornice(P, y+h-.4, .4, .5, B); high = h > 9.4
        for s in k.sides(P, y, 2.6):
            if open_side(k, PTH, s, P) > h-3: continue
            n = max(round(s.L/3.1), 1)
            for j in range(n): u = (j+.5)*s.L/n; k.window(s, u, 1.5, 1.2, 1.9, GLASS, B, .12, .08); k.arch(s, u, 4.6, 1.2, 2.3, GLASS, B, .16, .08, bars=1)
            for u in (.3, s.L-.3): [k.box(s, u-.3 if (j % 2) else u-.18, u+.3 if (j % 2) else u+.18, 1.+j*.45, 1.+(j+1)*.45-.03, 0, .09, B) for j in range(int((h-1.5)/.45))]      # corner stones of dark brick
            [k.box(s, u-.22, u+.22, 1., h-.5, 0, .1, K) for u in np.linspace(0, s.L, n+1)[1:-1]]
    q = next((q for q in k.at[PTH] if q[1]['h'] > 9.4), None)
    if q is None: return
    f.y = k.ground(*f(34, 0, 2)[::2])-.1; s = max((s for s in k.sides(q[0], f.y, 12.) if s.o @ f.o > .9), key=lambda s: s.L); c = s.L/2; k.box(s, c-7.4, c+7.4, .9, 9.2, 0, .16, W); G = k.moved(s, .16)
    for u in (-4.6, 0, 4.6): k.arch(G, c+u, 4.3, 2.7, 4.6, GLASS, B, .3, .1, 14, bars=2); k.panel(G, c+u-1.35, c+u+1.35, 6., 6.12, .16, WHITE); u and k.window(G, c+u, 1.5, 1.7, 1.9, GLASS, B, .14, .08)
    [disc(k, G, c+m*7., 7.6, .6, .1, B, 16) or disc(k, G, c+m*7., 7.6, .42, .14, GLASS, 16) for m in (-1, 1)]; k.arch(G, c, .4, 2., 3.4, (.28, .19, .13), B, .35, .2); k.box(G, c-2.2, c+2.2, 3.95, 4.15, 0, 1.1, K); k.balustrade(G, c-2.1, c+2.1, 4.15, 1., .9, K); steps(k, G, c-2.2, c+2.2, 0, .4, 1.4, .1, STONE, 3)


# ---------------------------------------------------------------- Csepel: the old parish church in the park, rose-coloured; Béke tér with a two-tier green cap
def csepel(k):
    if CRC not in k.at: return
    f = frame(*FRONT[CRC]); f.y = k.ground(*f(9, 0, 3)[::2])-.1; W, T = (.76, .62, .58), (.87, .85, .80); Q = body(k, CRC, f, W, T, (.60, .55, .50), 1.4, 4.8); C, h = f.L/2, 2.75; HT = top(f, Q[0])
    for P, r in Q[1:]: [[k.box(s, u-.35, u+.35, .9, r['y']+r['h']-f.y-.4, 0, .2, T) for u in np.linspace(.4, s.L-.4, max(round(s.L/4.8), 1)+1)] for s in k.sides(P, f.y, 5.) if not open_side(k, CRC, s, P)]
    k.gable(f, C, 9.2, 18., 6.6, W, -.35, .1, T); [k.arch(f, C+m*6., 2.6, 1.1, 3.6, (.18, .21, .24), T, .2, .1) for m in (-1, 1)]
    for s in k.faces(f, C, 0, -h, h):
        lo = 15.8 if s.o @ f.o < -.9 else 0
        for v in (9.2, 13.6, HT-.4): v > lo and k.box(s, -h-.15, h+.15, v, v+.35, 0, .4, T)
        [k.box(s, *sorted((m*h, m*(h-.55))), lo, HT, 0, .2, T) for m in (-1, 1)]; louvres(k, s, 0, 14.6, 1.4, 3.6, T); clock(k, s, 11.5, .95, T)
        if s.o @ f.o > .9: k.box(s, -2.2, 2.2, 0, 4.4, 0, 1.4, W); G = k.moved(s, 1.4); k.gable(G, 0, 4.4, 4.8, 1.5, W, -1.3, .2, T); k.arch(G, 0, .3, 1.8, 3.4, (.32, .21, .14), T, .3, .1); disc(k, s, 0, 7.4, .95, .12, T, 20); disc(k, s, 0, 7.4, .72, .16, (.18, .21, .24), 18)
    k.squared(f, C, HT-.05, -h, [(3.15, 0), (3., .5), (2., 2.), (1.2, 4.), (.55, 7.), (.08, 9.4)], COPPER); p = f(C, HT+9.1, -h); k.spike(p[0], p[2], p[1], 1.1, GOLD, .2); k.cross(p[0], p[2], p[1]+.8, 1.5, f.d, GOLD)
def heart(k):
    if CJS not in k.at: return
    f = frame(*FRONT[CJS]); f.y = k.ground(*f(8, 0, 3)[::2])-.1; W, T, G1 = (.86, .78, .56), (.72, .71, .68), (.50, .62, .52); Q = body(k, CJS, f, W, T, (.62, .58, .52), 1.2, 4.6); C, U, h = 8.8, 2.25, 2.25; HT = top(f, Q[0]); F = k.moved(f, .06)
    k.box(f, 4.2, 13.6, 7.6, 8.3, -.4, .12, T, True); k.box(f, 5.6, 12., 8.2, 11.2, -.45, .06, W, True); [shoulder(k, F, C+m*5., C+m*3.1, 8.2, 2.8, W, T, -.4, .1) for m in (-1, 1)]; k.gable(F, C, 11.2, 6.6, 1.7, W, -.45, .06, T); k.box(F, 5.4, 12.2, 11.05, 11.35, -.4, .3, T); disc(k, F, C, 9.6, .8, .12, T, 16); k.figure(*[F(C, 0, .3)[j] for j in (0, 2)], F(C, 8.7, 0)[1], 1.8, f.o); p = F(C, 12.8, -.2); k.cross(p[0], p[2], p[1], 1.4, f.d, (.45, .60, .52))
    for u in (5.3, 12.3): k.window(F, u, 4.4, 1.1, 1.6, GLASS, T, .14, .08)
    k.arch(F, C, .7, 2., 3.4, (.78, .68, .40), T, .3, .12); k.window(F, C, 5., 1.1, 1.5, GLASS, T, .14, .08); [k.box(f, u-.3, u+.3, 0, 7.6, 0, .18, T) for u in (4.6, 7., 10.6, 13.2)]; q = f(C, 0, .4); k.turned(q[0], q[2], f.y-.3, [(3.2, 0), (3.2, .45), (2.7, .46), (2.7, .72), (2.2, .73), (2.2, .98), (0, .99)], STONE, 24)
    for s in k.faces(f, U, 0, -h, h):
        for v in (7.6, 11.6, HT-.35): k.box(s, -h-.1, h+.1, v, v+.32, 0, .3, T)
        louvres(k, s, 0, 12.4, 1.2, 3.2, T); [k.box(s, *sorted((m*h, m*(h-.45))), 0, HT, 0, .16, T) for m in (-1, 1)]; s.o @ f.o > -.9 and k.window(s, 0, 4.4, .8, 1.5, GLASS, T, .12, .08)
    k.squared(f, U, HT, -h, [(2.75, 0), (2.6, .7), (1.8, 2.), (1.55, 2.3)], G1); k.squared(f, U, HT+2.3, -h, [(1.35, 0), (1.35, 1.7)], (.30, .32, .30)); [k.box(s, m*1.3-.18, m*1.3+.18, 0, 1.7, 0, .1, G1) for s in k.faces(f, U, HT+2.3, -h, 1.35) for m in (-1, 1)]; k.squared(f, U, HT+4., -h, [(1.95, 0), (1.8, .5), (1.05, 1.5), (.7, 1.9)], G1); k.squared(f, U, HT+5.8, -h, [(.55, 0), (.55, 1.)], (.28, .30, .28)); k.squared(f, U, HT+6.8, -h, [(.95, 0), (.6, .7), (.2, 1.8), (.05, 4.4)], (.24, .26, .26)); p = f(U, HT+11., -h); k.spike(p[0], p[2], p[1], .9, IRON, .2)


# ---------------------------------------------------------------- the works: the gate with its red letters, 1960s; the shallow concrete dish of the water tower
LETTERS = {'C': '01110 10001 10000 10000 10000 10001 01110', 'S': '01111 10000 10000 01110 00001 00001 11110', 'E': '11111 10000 10000 11110 10000 10000 11111', 'P': '11110 10001 10001 11110 10000 10000 10000', 'L': '10000 10000 10000 10000 10000 10000 11111', 'M': '10001 11011 10101 10101 10001 10001 10001', 'Ű': '01010 01010 00000 10001 10001 10001 01110', 'V': '10001 10001 10001 01010 01010 01010 00100', 'K': '10001 10010 10100 11000 10100 10010 10001'}
def factory_gate(k):
    f = frame(*FRONT[CGATE]); p = f(11.5, 0, -4)
    if not k.g['WORLD'].contains(Point(p[0], p[2])): return
    f.y = k.ground(p[0], p[2])-.05; W, J = (.68, .64, .57), (.58, .55, .49); H, O = 8.6, 5.1; at = 0; piers = [(0, .6), (6., 7.1), (13., 14.4), (19.4, 23.1)]
    for a, b in piers: k.box(f, a, b, 0, O+.2, -8.1, 0, W, True)
    k.box(f, 0, 23.1, O, H, -8.1, 0, W, True); k.panel(f, .6, 19.4, O, O, 0, J); k.quad(f(0, O, -8.1), f(23.1, O, -8.1), f(23.1, O, 0), f(0, O, 0), J); k.box(f, -.1, 23.2, H, H+.25, -8.2, .1, (.40, .37, .34), True); k.quad(f(0, H+.25, -8.1), f(23.1, H+.25, -8.1), f(23.1, H+.25, 0), f(0, H+.25, 0), J); k.box(f, 14.4, 19.4, O-.5, O, -1.2, -.4, (.42, .55, .60))
    for s in (f, Front(f(23.1, 0, -8.1)[::2], -f.d, 23.1, f.y, -f.o)): [k.panel(s, 0, 23.1, v, v+.03, .02, J) for v in np.arange(O+.7, H, .7)]; [k.panel(s, u, u+.03, O, H, .02, J) for u in np.arange(1.1, 23., 1.1)]
    text = 'CSEPEL MŰVEK'; w = .14; u = 11.6+len(text)*w*6/2      # u runs to the left of somebody who looks at the front
    for c in text:
        if c in LETTERS:
            for y, row in enumerate(LETTERS[c].split()): [k.box(f, u-(x+1)*w, u-x*w, 7.5-y*.17, 7.67-y*.17, .1, .32, (.72, .12, .12)) for x, b in enumerate(row) if b == '1']
        u -= w*6
    for v in (4.2, 19.2): disc(k, f, v, 6.9, .8, .1, (.24, .42, .62), 20); disc(k, f, v, 6.9, .62, .14, (.80, .80, .78), 20); [k.beam(f(v+a, 7.3, .18), f(v+b, 6.5, .18), .1, .06, (.24, .42, .62)) for a, b in ((-.4, -.15), (-.15, 0.), (.15, 0.), (.4, .15))]
    k.box(f, 15., 19.2, 0, 3., -7., -3., (.50, .30, .26), True); k.panel(f, 15.4, 18.8, 1., 2.5, -2.96, (.30, .36, .40))
def water(k):
    x, z = 150., 7834.
    if not k.g['WORLD'].contains(Point(x, z)): return
    y = k.ground(x, z)-.2; G = (.62, .61, .57); k.turned(x, z, y, [(3.2, 0), (2.5, 1.2), (2.3, 22.), (2.6, 24.5), (3.4, 26.), (11.3, 31.6), (11.6, 31.8), (11.6, 33.), (11.2, 33.1), (4., 34.2), (0, 34.3)], G, 48); k.turned(x, z, y+34.2, [(1.8, 0), (1.8, 1.6), (0, 1.7)], (.52, .52, .50), 16)
    for a in np.arange(36)*math.pi/18: c, s = math.cos(a), math.sin(a); k.beam((x+3.5*c, y+26., z+3.5*s), (x+11.35*c, y+31.6, z+11.35*s), .06, .08, (.54, .53, .50)); k.beam((x+11.2*c, y+33., z+11.2*s), (x+11.2*c, y+34.2, z+11.2*s), .05, .05, IRON); b = a+math.pi/18; k.beam((x+11.2*c, y+34.2, z+11.2*s), (x+11.2*math.cos(b), y+34.2, z+11.2*math.sin(b)), .05, .05, IRON)
    for j in range(9): a = j*.7; r = 9.8-(j % 3)*2.5; k.beam((x+r*math.cos(a), y+33.2, z+r*math.sin(a)), (x+r*math.cos(a), y+36.4+(j % 4)*.8, z+r*math.sin(a)), .12, .12, (.70, .71, .72)); k.box(around(x, z, a, r+.12, y), -.2, .2, 35., 36.6+(j % 4)*.6, 0, .2, (.86, .86, .85), True)
    a0 = np.arange(0, 22, .5); [k.beam((x+2.7, y+v, z-.3), (x+2.7, y+v, z+.3), .04, .04, IRON) for v in a0]; [k.beam((x+2.7, y, z+w), (x+2.7, y+22, z+w), .05, .05, IRON) for w in (-.3, .3)]

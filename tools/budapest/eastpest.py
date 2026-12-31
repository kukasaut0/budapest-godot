"""Districts XVI, XVII and XVIII: the medieval Lutheran and the Catholic church of Cinkota, the churches of Mátyásföld, Sashalom, Rákosszentmihály, Rákoskeresztúr, Rákosliget, Madárdomb and Pestszentlőrinc, the Reformed church on Kossuth tér, the Podmaniczky-Vigyázó mansion. Only outer blocks: +11+0 (Cinkota), +8+0 (Rákosszentmihály), +9+1 (Sashalom), +10+1 (Mátyásföld), +12+2 (Rákosliget), +12+3 (mansion, Rákoskeresztúr), +11+3 (Madárdomb), +9+5 (Pestszentlőrinc).
Mapped: all outlines and their place.
From free photographs, only looked at: forms, colours, order of windows, gables and spires; heights measured on them against the mapped widths.
Guessed: the backs, the inner side of the mansion's wings and where its western gable stands, on which end of the church in Madárdomb the tower stands."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon
from kit import Front, Kit, DARK, STONE, WHITE, GOLD, IRON
from outerpest import area, disc, frame, steps
from obuda import prism, stones
from rozsadomb import pieces, tall
from southpest import body, clock, eight, louvres, open_side, top
CIN, CRC, MAN, RKC, RLG, RSM, SAS, MAT, LOR, KOS, PAL = 90935983, 1004423095, 345707001, 193883146, 320707349, 370444119, 370444107, 202714603, 660234174, 822809925, 192078785
PLAIN = {CIN, CRC, MAN, RKC, RLG, RSM, SAS, MAT, LOR, KOS, PAL}
FRONT = {CIN: ((13281.7, -2885.7), (13280.7, -2889.2)), CRC: ((13221.7, -2509.6), (13222.6, -2519.)), MAN: ((14523.6, 1829.4), (14467.6, 1812.1)), RKC: ((14713., 1838.2), (14716.2, 1826.3)), RLG: ((15413.5, 824.8), (15415.2, 814.2)), RSM: ((8019.9, -2645.9), (8014.9, -2653.)),
         SAS: ((8731.8, -1743.2), (8709.8, -1726.1)), MAT: ((10683.3, -1144.4), (10691.3, -1149.8)), LOR: ((9660.3, 6568.6), (9665.4, 6571.2)), KOS: ((9459., 5894.8), (9453., 5891.5)), PAL: ((13195.9, 2058.8), (13181.4, 2053.5))}
PANE, SLATE, COPPER = (.16, .19, .22), (.26, .27, .30), (.34, .47, .42)


# ---------------------------------------------------------------- on the map
def prepare(final):
    out = []
    for it in final:
        i, t, P = it['id'], it['t'], it['g']
        if i not in FRONT: out.append(it); continue
        f = frame(*FRONT[i]); bare = {k: v for k, v in t.items() if not k.startswith(('building:l', 'height', 'roof:', 'building:m', 'building:c'))}; left = P.union(area(f, -.65, 4.3, -5., 0)) if i == CIN else P
        def put(a, wall, roof=0, shape='flat', kind='church', **q):
            nonlocal left
            g = left.intersection(a) if a is not None else left; left = left.difference(a.buffer(.03)) if a is not None else Polygon()
            for s in pieces(g): out.append({**it, 'g': s, 'part': False, 't': {**bare, 'building': kind, 'height': str(wall+roof), 'roof:height': str(roof), 'roof:shape': shape, **{k.replace('_', ':'): v for k, v in q.items()}}})
        if i == CIN: W = dict(building_colour='#d9d4c6', roof_colour='#7d4a38'); put(area(f, -.7, 4.35, -5., .1), 18.8, **W); put(area(f, -2.7, 6.4, -16.25, 0), 7.6, 5.6, 'gabled', **W); put(area(f, -8, 11.8, -26.25, -16.2), 6.6, 4.8, 'hipped', **W); put(None, 7., 4.4, 'hipped', **W)
        elif i == CRC: W = dict(building_colour='#dccfa6', roof_colour='#8d4e3a'); put(area(f, 2.3, 7.1, -4.8, .1), 16., **W); put(area(f, -.2, 9.7, -19.9, .1), 6.8, 4.6, 'gabled', **W); put(area(f, .1, 9, -27, -19.8), 5.8, 3., 'hipped', **W); put(None, 3.6, 1.4, 'hipped', **W)
        elif i == MAN: W = dict(kind='public', building_colour='#d8c48e', roof_colour='#4a3a34'); put(area(f, -.3, 40.8, -16.2, .1), 6.7, 5.4, 'hipped', **W); W['roof_colour'] = '#7a7672'; put(area(f, 40.8, 58.6, -11, .1), 4.9, 3.6, 'gabled', **W); put(area(f, 58.6, 70, -8, 36), 4.9, 4., 'gabled', **W); put(None, 4.9, 4., 'hipped', **W)
        elif i == RKC: W = dict(building_colour='#dfd09a', roof_colour='#8a4a36'); put(area(f, 3.65, 8.65, -5, .1), 19., **W); put(area(f, -.2, 12.5, -28.6, .1), 8.2, 6., 'gabled', **W); put(None, 8.2, 5., 'hipped', **W)
        elif i == RLG: W = dict(building_colour='#c2a878', roof_colour='#7d4c3a'); put(area(f, 2.55, 8.15, -5.5, .1), 21.5, **W); put(area(f, -.2, 10.9, -5.5, .1), 10.4, **W); put(area(f, -.2, 10.9, -18, -5.5), 8.6, 4.6, 'gabled', **W); put(None, 8., 4.2, 'hipped', **W)
        elif i == RSM: W = dict(building_colour='#9c835f', roof_colour='#a04c34'); put(area(f, 1.1, 7.6, -6.9, -.35), 26.5, **W); put(area(f, -.1, 8.8, -7.15, .1), 14.6, **W); put(area(f, -3.4, 11., -36, -7.1), 10.4, 7., 'gabled', **W); put(area(f, -7, 12.9, -48.6, -36), 9.4, 5.4, 'hipped', **W); left = Polygon()
        elif i == SAS: W = dict(building_colour='#d0b893', roof_colour='#8f5a45'); put(area(f, -.1, 6.05, -6.1, .1), 18.4, **W); put(area(f, -.1, 6.05, -11.4, -6.1), 6.5, **W); put(None, 8.6, 6., 'gabled', **W)
        elif i == MAT: W = dict(building_colour='#8a4a3a', roof_colour='#6e3c34'); put(area(f, 1.7, 7.9, -6.3, .1), 22.5, **W); put(area(f, -.2, 9.9, -12.25, .1), 9.4, 6.2, 'gabled', **W); put(area(f, -4, 12.7, -21.7, -12.2), 9.4, 6.2, 'gabled', **W); put(None, 8.6, 5., 'hipped', **W)
        elif i == LOR: W = dict(building_colour='#dcd6c4', roof_colour='#8a5644'); put(area(f, -.1, 5.8, -5.8, .1), 21.5, **W); put(area(f, -3.2, 8.8, -4.65, -1.4), 9., **W); put(None, 8.8, 6.4, 'gabled', **W)
        elif i == KOS: W = dict(building_colour='#8c4a3c', roof_colour='#a3a29c'); put(area(f, -.1, 7, -7, .1), 18.5, **W); put(None, 7.8, 4.6, 'hipped', **W)
        elif i == PAL: W = dict(building_colour='#d6cba6', roof_colour='#74483a'); put(area(f, 9.2, 14.7, -6.5, -1), 11.6, **W); put(None, 5., 6.4, 'gabled', **W)
    final[:] = out


def clear(g):
    F = {i: frame(*FRONT[i]) for i in FRONT}
    return shapely.union_all([area(F[CIN], -2, 6, 0, 10), area(F[CRC], -1, 11, 0, 8), area(F[MAN], 2, 40, 0, 16), area(F[RKC], -1, 13, 0, 12), area(F[RLG], -1, 12, 0, 9), area(F[RSM], -3, 12, 0, 16), area(F[SAS], -1, 28, 0, 10), area(F[MAT], -1, 11, 0, 12), area(F[LOR], -3, 9, 0, 14), area(F[KOS], -2, 9, 0, 16), area(F[PAL], -1, 16, 0, 12)])
def build(g):
    k = Kit(g); n0 = len(k.sink.v)
    for part in (cinkota, magdolna, mansion, kereszt, liget, mihaly, kiraly, jozsef, sziv, kossuth, pal): part(k)
    if len(k.sink.v) > n0: print('churches of XVI-XVIII: tris', (len(k.sink.v)-n0)//3)
def seen(k, i, u):
    if i not in k.at: return None
    f = frame(*FRONT[i]); f.y = k.ground(*f(u, 0, 2.5)[::2])-.1; return f
def shaft(k, f, C, E, h, H, T, lines, back=0., pil=None, w=.7):
    """the sides of a square tower: strings and corner strips; back: how high the nave covers its rear. Gives (side, front?, first free height)"""
    for s in k.faces(f, C, 0, E, h):
        way = float(s.o @ f.o); lo = back if way < -.9 else 0
        for v in lines: v > lo and k.box(s, -h-.1, h+.1, v, v+.3, 0, .26, T)
        if pil: [k.box(s, *sorted((m*(h+.02), m*(h-w))), lo, H-.1, 0, .14, pil) for m in (-1, 1)]
        yield s, way > .9, lo
def portal(k, s, w, h, trim, door=(.30, .19, .12), pointed=False, y=.4, wide=2.): k.arch(s, 0, y, w, h, door, trim, .34, .16, 12, pointed, sill=False); k.box(s, -.04, .04, y, y+h*.7, 0, .2, DARK); y > .2 and steps(k, s, -w/2-.9, w/2+.9, 0, y, wide, .1, STONE, max(int(y/.17), 1))
def tip(k, f, C, E, y, h, ball=.2): p = f(C, y, E); k.spike(p[0], p[2], p[1], h, GOLD, ball); k.cross(p[0], p[2], p[1]+h*.8, h*.9, f.d, GOLD)


# ---------------------------------------------------------------- Cinkota: a church of the 11th century with rubble walls, its tower white above and with an onion of sheet metal; the Catholic one of 1747
def cinkota(k):
    f = seen(k, CIN, 1.8)
    if f is None: return
    W, R, T = (.80, .78, .72), (.50, .45, .37), (.70, .67, .58); C, h = 1.82, 2.45; Q = body(k, CIN, f, W, T, R, .9, 5.2); H = top(f, Q[0]); rub = [(.52, .47, .39), (.46, .41, .34), (.57, .52, .44), (.42, .38, .32)]
    for P, r in Q[1:]:
        if P.intersects(area(f, 0, 3, -12, -8)): [stones(k, s, .1, s.L-.1, .4, r['y']+r['h']-f.y-.4, .1, int(s.L*10), rub, 1., .5) or k.arch(s, s.L*.62, 3.2, .8, 2.2, PANE, T, .16, .3) for s in k.sides(P, f.y, 6.) if abs(s.o @ f.o) < .5]
    for s, front, lo in shaft(k, f, C, -h, h, H, T, (11.2, H-.5), 11.4):
        if not lo: stones(k, s, -h, h, .1, 11.1, .08, 20+int(s.o[0]*9), rub, 1., .5)
        louvres(k, s, 0, 14.1, 1.15, 2.7, T); [k.panel(s, u-.1, u+.1, v, v+.9, .32, DARK) for u, v in ((-.2, 4.6), (.2, 8.4)) if not lo]
        if front: portal(k, s, 1.3, 2.6, T, pointed=True, y=.2)
    p = f(C, H, -h); k.turned(p[0], p[2], p[1], [(3.2, 0), (3.3, .25), (2.5, .5), (3.1, 1.3), (3.05, 2.1), (2.1, 2.9), (1.25, 3.2), (1.1, 4.4), (1.45, 4.6), (1.2, 5.3), (.55, 6.1), (.25, 7.3), (.06, 9.2)], (.19, .22, .21), 8, math.atan2(f.d[1], f.d[0])+math.pi/8); tip(k, f, C, -h, H+9., 1.4)
def magdolna(k):
    f = seen(k, CRC, 4.7)
    if f is None: return
    W, T = (.80, .75, .58), (.86, .84, .78); C, h = 4.7, 2.4; Q = body(k, CRC, f, W, T, (.55, .52, .46), 1.1, 4.6); H = top(f, Q[0])
    for s, front, lo in shaft(k, f, C, -h, h, H, T, (7.6, 11.4, H-.45), 11., T, .55):
        louvres(k, s, 0, 12.1, 1.1, 2.5, T); prism(k, s, [(-1.7, H-.1), (-1.5, H+.8), (-.8, H+1.4), (0, H+1.6), (.8, H+1.4), (1.5, H+.8), (1.7, H-.1)], -.5, .2, W, SLATE); disc(k, s, 0, H+.55, .5, .26, T, 16)
        if front: portal(k, s, 1.6, 2.9, T); k.arch(s, 0, 8.4, .9, 2., PANE, T, .16, .08); k.box(s, -1.5, 1.5, 3.7, 3.95, 0, .4, T)
    eight(k, f, C, H, -h, 2.75, 8.6, SLATE); tip(k, f, C, -h, H+8.3, 1.3)


# ---------------------------------------------------------------- Rákoskeresztúr: the mansion of the Podmaniczky and Vigyázó families, one storey with a loggia of paired columns towards the park; the Catholic church
def mansion(k):
    f = seen(k, MAN, 20)
    if f is None: return
    Y, T, G, K = (.60, .51, .31), (.80, .79, .75), (.15, .24, .16), (.55, .54, .50); M = 20.35
    def pane(s, u, y, w, h, shut=G): k.arch(s, u, y, w, h, shut, T, .2, .08, 8); k.arch(s, u, y+.08, w*.55, h-.3, PANE, T, 0, .12, 8); k.arch(s, u, y+h+.25, w*1.05, .55, Y, T, .1, .06, 8, sill=False)
    for P, r in k.at[MAN]:
        k.blank(r); y, h = r['y'], r['h']; big = h > 7.2; k.walls(P, y, y+h-.02, Y, .04); k.walls(P, y, f.y+1., K, .1); k.cornice(P, y+h-.55, .5, .45, T)
        for s in k.sides(P, f.y, 3.):
            if open_side(k, MAN, s, P) or big and s.o @ f.o > .9: continue
            n = max(int(round(s.L/3.6)), 1); [pane(s, (j+.5)*s.L/n, 1.5, 1.15, 2.1, G if big else (.24, .15, .10)) for j in range(n)]; [k.box(s, max(j*s.L/n-.25, 0), min(j*s.L/n+.25, s.L), 1., h-.6, 0, .1, T if big else (.66, .58, .39)) for j in range(n+1)]
    [pane(f, M+m*a, 1.8, 1.2, 2.3) for m in (-1, 1) for a in (3.4, 6.3, 9., 13.2, 16.6)]; [k.box(f, *sorted((M+m*a-.3, M+m*a+.3)), 1., 6.1, 0, .14, T) for m in (-1, 1) for a in (11.6, 14.9, 18.3, 20.1)]; k.arch(f, M, .95, 2.2, 3.9, G, T, .3, .12, 14, bars=1)
    # terrace, stairs, columns, entablature
    k.box(f, M-11.6, M+11.6, 0, .92, 0, 3.4, K); steps(k, f, M-3., M+3., 0, .92, 5.4, 3.3, STONE, 5); [k.balustrade(f, *sorted((M+m*3.1, M+m*11.4)), .92, 3.25, .95, T, .45) for m in (-1, 1)]; [k.balustrade(f.turned(M+m*11.5, 3.3, m), .1, 3.1, .92, 0, .95, T, .45) for m in (-1, 1)]
    for m in (-1, 1):
        for a in (1.75, 2.6, 6.7, 7.5, 10.2, 11.): k.pillar(f, M+m*a, .92, 4.5, .27, 2.1, T, 10)
    k.box(f, M-11.7, M+11.7, 5.4, 6.3, .2, 2.6, T, True); k.box(f, M-12., M+12., 6.3, 6.62, 0, 3., T, True); k.quad(f(M-12, 6.6, 3.), f(M+12, 6.6, 3.), f(M+12, 7.7, -1.), f(M-12, 7.7, -1.), (.45, .45, .45))
    arc = [(M-3.4, 6.6)]+[(M-3.4*math.cos(a), 6.9+2.1*math.sin(a)) for a in np.linspace(.15, math.pi-.15, 11)]+[(M+3.4, 6.6)]; prism(k, f, arc, -4.5, 3., T, (.42, .42, .43)); g = k.moved(f, 3.); prism(k, g, [(M+(u-M)*.86, 6.75+(v-6.6)*.82) for u, v in arc], 0, .08, Y); disc(k, g, M, 7.65, .62, .12, T, 18); disc(k, g, M, 7.65, .42, .16, STONE, 16); [disc(k, g, M+m*a, 7.2, b, .13, T, 12) for m in (-1, 1) for a, b in ((1.25, .34), (2., .24))]
    # the gable with three windows in the middle of the western wing
    w = frame((14443.7, 1854.8), (14459.7, 1803.3)); w.y = k.ground(*w(27, 0, 3)[::2])-.1; c = 27.; k.box(w, c-6.2, c+6.2, 0, 6.1, 0, .6, Y); k.box(w, c-6.4, c+6.4, 5.3, 5.8, 0, 1., T); v = k.moved(w, .6)
    prism(k, v, [(c-6.2, 6.), (c-6.2, 7.1), (c-4.4, 7.4), (c-3.4, 8.3), (c-1.8, 9.2), (c, 9.5), (c+1.8, 9.2), (c+3.4, 8.3), (c+4.4, 7.4), (c+6.2, 7.1), (c+6.2, 6.)], -.5, .02, Y, T); [k.beam(v(*a, .1), v(*b, .1), .34, .3, T) for A in (((c-6.2, 7.1), (c-4.4, 7.4), (c-3.4, 8.3), (c-1.8, 9.2), (c, 9.5), (c+1.8, 9.2), (c+3.4, 8.3), (c+4.4, 7.4), (c+6.2, 7.1)),) for a, b in zip(A, A[1:])]; disc(k, v, c, 8.1, .6, .1, (.40, .38, .34), 18); [pane(v, c+a, 1.5, 1.2, 2.3, (.24, .15, .10)) or k.box(v, c+a-1.75, c+a-1.45, .9, 5.2, 0, .1, (.66, .58, .39)) for a in (-3.2, 0, 3.2)]; k.box(v, c-6.2, c+6.2, 0, .9, 0, .08, K)
def kereszt(k):
    f = seen(k, RKC, 6.2)
    if f is None: return
    W, T = (.74, .69, .52), (.82, .80, .74); C, h = 6.15, 2.5; Q = body(k, RKC, f, W, T, (.56, .53, .47), 1.3, 4.8); H = top(f, Q[0]); g = k.moved(f, .02); [k.arch(g, C+m*4.4, 2.6, 1.1, 3.4, PANE, T, .2, .1) or k.box(g, *sorted((C+m*5.6, C+m*6.1)), 0, 8., 0, .16, T) for m in (-1, 1)]
    for s, front, lo in shaft(k, f, C, -h, h, H, T, (8.4, 13.2, H-.5), 14.6, T, .6):
        louvres(k, s, 0, 14.1, 1.25, 3.3, T); k.gable(s, 0, H-.1, 3.6, 2.6, W, -1.4, .16, T); disc(k, s, 0, H+.8, .55, .22, WHITE, 16)
        if front: portal(k, s, 1.8, 3.3, T); k.arch(s, 0, 9.2, 1.1, 2.6, PANE, T, .18, .08); disc(k, s, 0, 6.6, .6, .1, T, 16)
    eight(k, f, C, H, -h, 3.0, 13., (.20, .29, .27)); tip(k, f, C, -h, H+12.6, 1.5)


# ---------------------------------------------------------------- Rákosliget: ochre plaster, pointed windows, round gables with clocks under a green spire
def liget(k):
    f = seen(k, RLG, 5.3)
    if f is None: return
    W, T = (.55, .43, .26), (.62, .51, .34); C, h = 5.35, 2.8; Q = body(k, RLG, f, W, T, (.45, .43, .40), 1., 4.4, butt=(.36, .28, .20), pointed=True); H = top(f, Q[0]); g = k.moved(f, .02)
    [k.arch(g, C+m*4.2, 3., .8, 2.6, PANE, T, .16, .1, pointed=True) or [k.box(g, u, u+.3, 9.7, 10.2, 0, .22, T) for u in np.arange(C+m*4.05-1.2, C+m*4.05+1., .62)] for m in (-1, 1)]
    for s, front, lo in shaft(k, f, C, -h, h, H, T, (10.4, 14.6), 13., W, .6):
        louvres(k, s, 0, 16., 1.2, 3., T); [k.arch(s, u, 11.4, .5, 2.4, DARK, T, .1, .08) for u in (-.55, .55) if lo < 11]; prism(k, s, [(-h, H-.1), (-1.6, H+.2), (-1.3, H+1.1), (-.6, H+1.75), (0, H+1.9), (.6, H+1.75), (1.3, H+1.1), (1.6, H+.2), (h, H-.1)], -1., .12, W, T); clock(k, s, H+.6, .72, T); k.box(s, -h-.1, h+.1, H-.7, H-.35, 0, .3, T)
        if front: portal(k, s, 1.7, 3.6, T, pointed=True); k.arch(s, 0, 6.4, 1., 2.8, PANE, T, .16, .08, pointed=True)
    eight(k, f, C, H+.2, -h, 2.7, 8.4, COPPER); tip(k, f, C, -h, H+8.3, 1.5)


# ---------------------------------------------------------------- Rákosszentmihály: tan brick with yellow edges, a slate spire between four clock gables, a round stair tower, red tiles
def mihaly(k):
    f = seen(k, RSM, 4.35)
    if f is None: return
    B, Y, S = (.44, .38, .30), (.62, .52, .32), (.68, .66, .60); C, E, h = 4.35, -3.62, 3.25; Q = body(k, RSM, f, B, Y, (.52, .48, .42), 1.2, 4.8, butt=(.55, .33, .22), pointed=True); H = top(f, Q[0]); front_ = k.moved(f, .02)
    for m in (-1, 1):      # stepped buttresses at the corners
        for q in (front_, f.turned(C+m*4.35, 0, m)): v = (C+m*3.75) if q is front_ else (m and -(.6*m)); k.box(q, v-.6, v+.6, 0, 9.4, 0, 1., B); k.quad(q(v-.65, 9.4, 1.05), q(v+.65, 9.4, 1.05), q(v+.65, 10.8, 0), q(v-.65, 10.8, 0), (.55, .33, .22))
    for s, front, lo in shaft(k, f, C, E, h, H, Y, (23.4, H-.55), 17.6):
        for m in (-1, 1): k.box(s, *sorted((m*(h+.05), m*(h-.75))), max(lo, 14.6), H-.3, 0, .3, B)
        louvres(k, s, 0, 16., 1.5, 6.4, Y); [k.arch(s, u, 24., .8, 1.8, DARK, Y, .14, .1, pointed=True) for u in (-.6, .6)]; k.gable(s, 0, H-.1, 5.2, 3.2, B, -1.6, .2, Y); clock(k, s, H+.95, .85, Y)
        if front: G = front_; k.box(G, 0, 8.7, 14.2, 14.7, -.1, .4, Y); disc(k, G, C, 10.6, 1.25, .1, Y, 24); disc(k, G, C, 10.6, 1., .16, (.14, .26, .24), 24); G = Front(G(C, 0, 0)[::2], G.d, 0, f.y, G.o); [k.arch(G, 0, 1., w, v, c, S, .34, e, 14, True, sill=False) for w, v, c, e in ((3.2, 5.6, S, .12), (2.3, 4.7, (.26, .15, .10), .3))]; steps(k, G, -3.4, 3.4, 0, 1., 3.2, .2, STONE, 6)
    eight(k, f, C, H, E, 3.2, 12., SLATE); tip(k, f, C, E, H+11.6, 1.5)
    p = f(-1., 0, -8.6); a = math.pi/8; k.turned(p[0], p[2], f.y-.2, [(2.2, 0), (2.2, 14.4), (2.45, 14.6), (2.45, 15.1), (2.15, 15.2), (2.15, 17.6), (2.5, 17.8), (2.5, 18.2)], B, 8, a); k.turned(p[0], p[2], f.y+17.9, [(2.6, 0), (.06, 3.4)], (.56, .27, .18), 8, a)
    for j in range(8): t = j*math.pi/4+math.atan2(f.d[1], f.d[0]); d = np.array([math.cos(t), math.sin(t)]); s = Front((p[0]+d[0]*2.03, p[2]+d[1]*2.03), (-d[1], d[0]), 0, f.y, d); k.arch(s, 0, 15.5, .7, 1.7, DARK, Y, .1, .06, pointed=True)


# ---------------------------------------------------------------- Sashalom: apricot plaster, a gabled front with a deep round portal, the tower on its right
def kiraly(k):
    f = seen(k, SAS, 14)
    if f is None: return
    W, T, L = (.64, .53, .38), (.80, .76, .68), (.52, .51, .49); C, h = 3., 3.; Q = body(k, SAS, f, W, T, (.52, .37, .27), 1.1, 5.2); H = top(f, Q[0]); m = 17.; g = k.moved(f, .06); k.gable(f, 16.2, 8.7, 20.4, 5.7, W, -4., .05, T)
    for v, a, b in ((5.6, 6.2, 27.8), (8.6, 22.6, 27.8)): k.box(g, a, b, v, v+.3, 0, .4, T)
    [k.arch(g, m+u, 7.2, .75, 2.5, PANE, T, .14, .08) for u in (-2.8, -1.4, 0, 1.4, 2.8)]; q = Front(g(m, 0, 0)[::2], g.d, 0, f.y, g.o)
    [k.arch(q, 0, .3, w, y, c, T, .3, e, 16, sill=False) for w, y, c, e in ((5., 5., W, .5), (4.2, 4.6, W, .36), (3.4, 4.2, (.74, .56, .32), .22), (2.6, 2.7, (.42, .22, .11), .3))]; steps(k, q, -2.6, 2.6, 0, .3, 1., .4, STONE, 2)
    for s, front, lo in shaft(k, f, C, -h, h, H, T, (6.2, 9.2), 8.):
        for u in (-1.55, 0, 1.55): louvres(k, s, u, 14.2, 1., 3., T)
        k.box(s, -2.5, 2.5, 13.7, 13.95, 0, .3, T); k.box(s, -h-.35, h+.35, H-.4, H+.05, -.1, .5, (.46, .30, .18)); [k.box(s, u, u+.2, H-.75, H-.4, 0, .4, (.46, .30, .18)) for u in np.arange(-2.9, 2.9, .5)]
        if lo < 9.3: louvres(k, s, 0, 9.8, 1., 2.8, T)
        if front: portal(k, s, 1.4, 3., T, (.42, .22, .11), y=.2)
    k.squared(f, C, H, -h, [(h+.55, 0), (.06, 6.6)], L); tip(k, f, C, -h, H+6.4, 1.5)


# ---------------------------------------------------------------- Mátyásföld: dark red brick, a tall tower with slate spire, a stair turret with a pointed cap
def jozsef(k):
    f = seen(k, MAT, 4.8)
    if f is None: return
    B, S, D = (.33, .20, .165), (.62, .56, .48), (.30, .14, .11); C, h = 4.8, 3.1; Q = body(k, MAT, f, B, S, (.50, .46, .40), 1.1, 4.2, butt=S, pointed=True); H = top(f, Q[0])
    for s, front, lo in shaft(k, f, C, -h, h, H, S, (7.6, 13.6), 15.2):
        for m in (-1, 1): k.box(s, *sorted((m*(h+.3), m*(h-.8))), lo, 13.4, -.3, .55, B); k.box(s, *sorted((m*(h+.1), m*(h-.75))), max(lo, 13.4), H-.2, -.1, .32, B); k.quad(s(m*(h+.3), 13.4, .55), s(m*(h-.8), 13.4, .55), s(m*(h-.8), 14.6, .2), s(m*(h+.3), 14.6, .2), S)
        [louvres(k, s, u, 14.6, .95, 5., S, True) for u in (-1.05, 1.05)]; [k.panel(s, u-.13, u+.13, 9.4, 11.6, .06, DARK) for u in (-.8, 0, .8) if lo < 9]; [k.box(s, u, u+.42, v+.3*(j % 2), v+.16+.3*(j % 2), 0, .08, D) for v in (8.2, 12.4) for j, u in enumerate(np.arange(-2.2, 2., .42)) if lo < 8]; k.gable(s, 0, H-.1, 5., 3.6, B, -1.5, .2, S); clock(k, s, H+1., .8, S)
        if front: disc(k, s, 0, 6.2, 1.15, .1, S, 20); disc(k, s, 0, 6.2, .9, .16, PANE, 20); k.box(s, -2., 2., 0, 3.4, 0, 1., B); G = k.moved(s, 1.); k.gable(G, 0, 3.3, 4., 2.6, B, -.9, .12, S); portal(k, G, 1.9, 3.5, S, pointed=True)
    eight(k, f, C, H, -h, 3.2, 14., SLATE); tip(k, f, C, -h, H+13.6, 1.5); p = f(-.1, 0, -5.6); k.turned(p[0], p[2], f.y-.2, [(1.6, 0), (1.6, 9.4), (1.8, 9.6), (1.8, 11.4), (2., 11.6)], B, 8); k.turned(p[0], p[2], f.y+11.3, [(2.1, 0), (.05, 5.8)], (.42, .47, .52), 8)


# ---------------------------------------------------------------- Pestszentlőrinc: cream plaster, three storeys of twin windows under a tall green spire with small ones at its foot; the Reformed church, red brick, a white battlement over the arch
def sziv(k):
    f = seen(k, LOR, 2.9)
    if f is None: return
    W, T = (.80, .77, .67), (.70, .66, .55); C, h = 2.85, 2.9; Q = body(k, LOR, f, W, T, (.55, .52, .46), 1.2, 4.4); H = top(f, Q[0])
    for s, front, lo in shaft(k, f, C, -h, h, H, T, (7.4, 11.6, 15.8, H-.5), 14.8, W, .6):
        [k.arch(s, u, v, .7, 2.5, DARK if v > 14 else PANE, T, .14, .1) for v in (8.2, 12.4) for u in (-.8, .8) if v > lo-3 and lo < 12]; [louvres(k, s, u, 16.5, .8, 3.4, T) for u in (-1.2, 0, 1.2)]
        if front: k.box(s, -1.9, 1.9, 0, 4., 0, .9, W); G = k.moved(s, .9); k.gable(G, 0, 3.9, 3.8, 2.4, W, -.8, .12, T); portal(k, G, 1.6, 3.2, T)
    k.squared(f, C, H, -h, [(h+.45, 0), (h*.62, 2.1), (.06, 12.6)], COPPER); tip(k, f, C, -h, H+12.3, 1.5)
    for m in (-1, 1): p = f(C+m*4.3, 0, -3.2); k.turned(p[0], p[2], f.y+8.8, [(1.5, 0), (1.5, 2.2), (1.75, 2.4)], W, 8); k.turned(p[0], p[2], f.y+11.1, [(1.8, 0), (.05, 5.)], COPPER, 8)
def kossuth(k):
    f = seen(k, KOS, 3.4)
    if f is None: return
    B, T, L = (.34, .205, .17), (.78, .77, .73), (.52, .54, .56); C, h = 3.42, 3.47; Q = body(k, KOS, f, B, T, (.46, .42, .37), 1.2, 4.8); H = top(f, Q[0]); g = Front(f(0, 0, -2.7)[::2], f.d, 0, f.y, f.o); [k.box(g, a, b, 7.2, 8.3, -.2, .25, T) for a, b in ((-4.2, -.1), (7., 11.9))]
    for s, front, lo in shaft(k, f, C, -h, h, H, T, (), 10.):
        for u in (-1.75, 0, 1.75): k.arch(s, u, H-3.3, 1.3, 1.7, DARK, B, .16, .08)
        k.box(s, -h-.25, h+.25, H-1.2, H+.1, -.1, .3, T); [k.box(s, u-.06, u+.06, 11.6, 12.2, 0, .1, T) for u in (0,)]; [k.panel(s, 1.45*math.sin(a)-.09, 1.45*math.sin(a)+.09, 12.2+1.45*math.cos(a)-.09, 12.2+1.45*math.cos(a)+.09, .1, T) for a in np.arange(12)*math.pi/6]; k.beam(s(0, 12.2, .14), s(0, 13.2, .14), .09, .05, T); k.beam(s(0, 12.2, .14), s(.6, 11.8, .14), .09, .05, T)
        if front: k.box(s, -4.6, 4.6, 0, 5.4, 0, 3.2, B, True); G = k.moved(s, 3.2); [k.box(G, u, u+.5, 5.3, 6., -.5, .1, T) for u in np.arange(-4.6, 4.3, .92)]; k.box(G, -4.7, 4.7, 5., 5.35, -.6, .14, T); k.arch(G, 0, .9, 4.6, 3.9, (.10, .08, .08), T, .6, .16, 18, sill=False); steps(k, G, -2.6, 2.6, 0, .9, 3., .3, T, 6); [k.panel(s, u-.3, u+.3, 7.4, 8.6, .1, DARK) for u in (0,)]
    k.squared(f, C, H, -h, [(h+.3, 0), (h*.66, 1.8), (.06, 14.)], L); tip(k, f, C, -h, H+13.7, 1.3); [k.gable(k.moved(s, -.9), 0, H, 1.6, 3., L, -.6, .1) for s in k.faces(f, C, 0, -h, h)]


# ---------------------------------------------------------------- Madárdomb: pale plaster, a brown tiled roof cut by glass gables along both eaves, a belfry of dark boards
def pal(k):
    f = seen(k, PAL, 8)
    if f is None: return
    W, R, B = (.76, .72, .58), (.34, .20, .15), (.27, .20, .17); Q = tall(k, PAL); C, E, h = 11.95, -3.75, 2.7
    for P, r in Q: k.blank(r); k.walls(P, r['y'], r['y']+r['h']-.02, W, .04); k.walls(P, r['y'], f.y+.7, (.52, .50, .46), .08)
    H = top(f, Q[0]); y = top(f, Q[-1])
    for s, front, lo in shaft(k, f, C, E, h, H, W, (), 8.):
        k.panel(s, -h, h, H, H+4.4, .02, B); [k.beam(s(a, H+.1, .1), s(b, H+4.3, .1), .16, .1, (.40, .29, .22)) for a, b in ((-h, 0), (0, -h), (0, h), (h, 0))]; [k.box(s, u-.09, u+.09, H, H+4.4, 0, .12, (.40, .29, .22)) for u in (-h+.1, 0, h-.1)]; k.box(s, -h-.1, h+.1, H-.2, H+.05, 0, .2, (.40, .29, .22))
        if front: k.arch(s, 0, 2.6, 1.1, 2.4, PANE, (.40, .29, .22), .14, .08)
    k.squared(f, C, H+4.3, E, [(h+.75, 0), (.06, 5.2)], R); tip(k, f, C, E, H+9.3, 1.3)
    for u, m in ((0., -1), (15.4, 1)):
        s = f.turned(u, 0, m); way = 1 if (np.array(s(1, 0, 0))-np.array(s(0, 0, 0)))[[0, 2]] @ -f.o > 0 else -1
        for e in (9.5, 15.5, 21.5, 27.5):
            c = way*e; q = [s(c-2.2, y-.4, .7), s(c+2.2, y-.4, .7), s(c, y+2.6, 1.3)]; k.tri(*q, PANE); t = s(c, y+3.2, -3.8); [k.tri(q[2], q[j], t, R) for j in (0, 1)]; [k.beam(a, b, .22, .2, (.40, .29, .22)) for a, b in ((q[0], q[2]), (q[1], q[2]), (q[0], q[1]))]; k.box(s, c-.6, c+.6, 1.6, 3.8, 0, .1, PANE); k.box(s, *sorted((c-way*2.9, c-way*3.3)), 0, y-.3, 0, .8, W)
    k.quad(f(3., 3.3, 3.4), f(8.4, 3.3, 3.4), f(8.4, 4.9, 0), f(3., 4.9, 0), R); [k.box(f, u-.12, u+.12, 0, 3.3, 3., 3.25, (.40, .29, .22), True) for u in (3.3, 8.1)]; k.box(f, 4.4, 7., 0, 2.7, 0, .12, (.36, .24, .16)); disc(k, f, 7.7, 8., 1.1, .1, PANE, 18)

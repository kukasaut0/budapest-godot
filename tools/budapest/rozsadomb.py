"""District II: the Franciscan churches on Margit körút and in Pasarét (with the curved bus terminus of 1937), Christ the King on Rózsadomb, St John of Capistrano, the pilgrimage church of Máriaremete, the Holy Spirit church
in Remetekertváros, the unfinished Hungarian Holy Land church, the synagogue between the two round corner towers in Frankel Leó út, both houses of the Mammut centre, the Fény utca market, the round hotel that is being taken
down and rebuilt, the Kaán Károly lookout. Core and the outer blocks +0-2, +1-1.
Mapped: all outlines; in Pasarét every part with its height (nave 13 m, tower 28, 36 and 41 m); Máriaremete 15 m and 54 m; the lookout 17 m; the building site of the hotel. From free photographs, only looked at: the forms and colours.
Guessed: every other height; how churches without mapped parts are divided inside their outline; the slope of the market's glass roof; the side and back walls of the shopping centre; the inside of the Holy Land church;
the hotel as it stood in spring 2026 (five storeys of the old shell on its stem and a crane): the map only says that work goes on and that it will be 63 m high in 2028."""
import math
import numpy as np, shapely
from shapely.geometry import Point, Polygon
from kit import Front, Kit, GLASS, DARK, PALE, STONE, WHITE, COPPER, GOLD, IRON
from outerpest import area, disc, frame, steps
PASARET, PNAVE, PTOWER, PCANOPY, BUS = 250846071, 688229010, 688229003, 688229005, 250846806
FRANCIS, FBODY, REMETE, RTOWER, KING, CAPISTRAN, SPIRIT, STOWER, HOLYLAND = 249858428, 1512632221, 239932448, 916462619, 267656227, 272551241, 313515477, 970094041, 268373189
FRIARY = 249858431      # beside the Franciscan church
SHUL, FLATS, MAMMUT1, MAMMUT2, BRIDGE, MARKET, ROUND, SITE, KAAN = 250919038, 250919037, 156980496, 50847315, 50847316, 50847314, 166221494, 415556517, 1562288223
PARTS = {688229000, 688229004, 688229006, 688229008, 688228992, 688228993}      # Pasarét: corridors, choir, friary
GONE = {688229001, 688229002, PCANOPY, 688228995, 688228996, 688228997, 688228998, 1512632220, 1512632222, 969558454, 969558455, 969558456, 969558457, 1009136533, STOWER}      # small parts drawn here instead
PLAIN = {PASARET, PNAVE, PTOWER, BUS, FRANCIS, FBODY, REMETE, RTOWER, KING, CAPISTRAN, SPIRIT, HOLYLAND, SHUL, MAMMUT1, MAMMUT2, MARKET, ROUND, SITE, KAAN, *PARTS}      # monuments.py leaves the fronts of these alone
FRONT = {PASARET: ((-4637.1, -2985.2), (-4644., -2972.6)), BUS: ((-4653.4, -2954.9), (-4654., -2917.9)), FRANCIS: ((-1535., -1687.), (-1540.4, -1670.2)), REMETE: ((-8255.7, -7061.5), (-8251.7, -7056.4)), KING: ((-2267.1, -1707.), (-2282.6, -1708.4)),
         CAPISTRAN: ((-2536.2, -2557.9), (-2531.9, -2547.5)), SPIRIT: ((-7197.2, -5510.1), (-7206.4, -5511.)), SHUL: ((-1302.6, -2680.9), (-1304.4, -2667.5))}      # u runs to the left of somebody who looks at the front
CREAM, SAND, YELLOW, BRICK, RUBBLE, PLASTER, GREY, ROOFRED, SLATE, GRANITE, CONCRETE = (.86, .83, .74), (.80, .72, .62), (.83, .74, .53), (.72, .60, .45), (.50, .44, .36), (.77, .70, .59), (.78, .77, .73), (.60, .34, .25), (.24, .25, .27), (.68, .59, .54), (.62, .61, .58)
OVAL = Polygon([(-6442.9, -4529.3), (-6448.6, -4535.5), (-6452.1, -4541.6), (-6454., -4547.9), (-6454.7, -4555.3), (-6451.9, -4563.2), (-6446.5, -4566.3), (-6439.1, -4565.8), (-6430.6, -4560.1), (-6423.9, -4551.7), (-6421.4, -4543.), (-6420.9, -4534.6), (-6424.2, -4528.3), (-6431.4, -4525.7)]).buffer(3).buffer(-3)
GATE = np.array((-6438., -4546.)), np.array((-.54, -.84))      # middle of the oval and the way its open side looks
RCENTRE, DRUM = (-3149., -1418.4), (-2151.2, -1205.6)


def pieces(g, least=2.): return [q for q in (shapely.geometry.polygon.orient(q, 1) for q in shapely.get_parts(g) if q.geom_type == 'Polygon') if q.area > least]
def around(x, z, a, R, y): o = (math.cos(a), math.sin(a)); return Front((x+o[0]*R, z+o[1]*R), (-o[1], o[0]), 0, y, o)      # the place on a round wall that looks towards a; u = 0 in its middle
def ring(): return OVAL.difference(OVAL.buffer(-3.2))
def opened(): c, o = GATE; s = np.array((-o[1], o[0])); return Polygon([tuple(c+o*4+s*30), tuple(c+o*40+s*30), tuple(c+o*40-s*30), tuple(c+o*4-s*30)])      # where the oval is only columns


# ---------------------------------------------------------------- on the map
def prepare(final):
    out = []
    for it in final:
        i, t, P = it['id'], it['t'], it['g']; bare = {k: v for k, v in t.items() if k not in ('building:levels', 'building:min_level', 'height', 'min_height', 'roof:height', 'roof:levels', 'roof:shape', 'roof:angle', 'roof:orientation', 'roof:direction', 'building:material')}
        put = lambda g, **q: [out.append({**it, 'g': s, 't': {**bare, **{k.replace('_', ':'): str(v) for k, v in q.items()}}}) for s in pieces(g)]
        if i in GONE: continue
        if i in PARTS: put(P, height=t['height'], roof_shape='flat', building_colour='#cdbfa8', roof_colour='#8f8d86')
        elif i == PNAVE: put(P, height=13, roof_height=1.3, roof_shape='gabled', building_colour='#cdbfa8', roof_colour='#6d6a66')
        elif i == PTOWER: put(P, height=28, roof_shape='flat', building_colour='#cdbfa8', roof_colour='#8f8d86')
        elif i == BUS: put(P, height=4.6, roof_shape='flat', building_colour='#cfc8b8', roof_colour='#8b8a85')
        elif i == FRIARY:      # ochre, two storeys, 1723: the street wing and two steps up the hill, else the whole house is as high as its top end needs
            a, b = np.array((-1552.54, -1674.28)), np.array((-1561.88, -1648.49)); d = (b-a)/np.linalg.norm(b-a); o = np.array((-d[1], d[0])); o = o if o[0] < 0 else -o; cut = lambda u, v: Polygon([tuple(a+d*q+o*w) for q, w in ((-60, u), (60, u), (60, v), (-60, v))])
            for u, v in ((-60, 0), (.05, 27), (27.05, 90)): put(P.intersection(cut(u, v)), height=12.6, roof_height=4.4, roof_shape='mansard', building_levels=2, building_colour='#cfa04c', roof_colour='#54402f')
        elif i in (FBODY, FRANCIS):
            f = frame(*FRONT[FRANCIS]); W = dict(building_colour='#d0a95c', roof_colour='#a8482e'); T = [area(f, -1, 5., -5.9, .1), area(f, 12.7, 18.6, -5.9, .1)]
            for q in T: put(P.intersection(q), height=30., roof_shape='flat', **W)
            put(P.intersection(area(f, 5.05, 12.65, -5.9, 1)), height=23.4, roof_shape='flat', **W); put(P.intersection(area(f, -1, 19, -29.7, -5.95)), height=21.8, roof_height=7.2, roof_shape='gabled', **W); put(P.intersection(area(f, -1, 19, -50, -29.75)), height=17.6, roof_height=5., roof_shape='hipped', **W)
        elif i == REMETE:
            f = frame(*FRONT[i]); W = dict(building_colour='#b7986c', roof_colour='#a8573a'); wing = [area(f, -7.4, -3.4, -27., -20.6), area(f, 8.2, 12.6, -27.2, -21.)]
            put(area(f, -3.3, 8.1, -27.1, -20.9).union(area(f, -6.2, 10.8, -20.95, -4.55)), height=15., roof_height=5.6, roof_shape='gabled', **W); [put(q, height=9.6, roof_shape='flat', **W) for q in wing]; put(P.intersection(area(f, -4, 9, -45, -27.2)), height=13.2, roof_height=5., roof_shape='hipped', **W)
        elif i == RTOWER: put(area(frame(*FRONT[REMETE]), -.05, 6.45, -6.4, 0), height=35., roof_shape='flat', building_colour='#b7986c', roof_colour='#4a4b4e')
        elif i == KING:
            f = frame(*FRONT[i]); W = dict(building_colour='#b59b78', roof_colour='#8f4f3a'); put(P.intersection(area(f, 10.65, 15.7, -5.2, .1)), height=14., roof_shape='flat', **W); put(P.intersection(area(f, -.1, 10.6, -29.8, .1)), height=14.4, roof_height=6.4, roof_shape='gabled', **W)
            put(P.intersection(area(f, 10.65, 15.7, -29.8, -5.25)), height=6.4, roof_shape='flat', **W); put(P.intersection(area(f, 0, 15, -40, -29.85)), height=11., roof_height=4., roof_shape='hipped', **W); put(P.intersection(area(f, -5, -.1, -40, 0)), height=4.8, roof_shape='flat', **W)
        elif i == CAPISTRAN:
            f = frame(*FRONT[i]); W = dict(building_colour='#dcdad4', roof_colour='#5b4640'); put(P.intersection(area(f, 1.4, 9.9, -23.7, -3.)), height=14.2, roof_height=3.4, roof_shape='gabled', **W); [put(P.intersection(area(f, a, b, -23.7, -3.)), height=6.6, roof_shape='flat', **W) for a, b in ((-4, 1.35), (9.95, 15))]
            put(P.intersection(area(f, 0, 12, -40, -23.75)), height=9., roof_shape='flat', **W)
        elif i == SPIRIT:
            f = frame(*FRONT[i]); W = dict(building_colour='#c4c1b8', roof_colour='#8a6a60'); put(area(f, 0, 9.2, -7.4, 0), height=15.4, roof_shape='flat', **W); put(area(f, -3.7, 1.85, -38.3, -32.85), height=17.5, roof_shape='flat', **W); put(area(f, -3.5, 14.2, -32.75, -4.2).difference(area(f, -.05, 9.25, -7.45, 0)), height=15., roof_height=6., roof_shape='hipped', **W)
            put(P.intersection(area(f, 1.95, 9, -40, -34.1)), height=8., roof_shape='flat', **W)
        elif i == HOLYLAND:
            W = dict(roof_shape='flat', building_colour='#a8a198', roof_colour='#7f7c75'); a = opened(); put(ring().difference(a), height=11., **W); put(ring().intersection(a.buffer(-.04)), height=4.2, **W); put(P.difference(OVAL.buffer(.1)), height=6.6, building_levels=2, roof_shape='gabled', roof_height=2.2, building_colour='#c9c3b4', roof_colour='#8a5a48')
        elif i == SHUL:
            f = frame(*FRONT[i]); W = dict(building_colour='#b58d6c', roof_colour='#7a4538'); put(P.intersection(area(f, 2.7, 10.8, -40, 1)), height=11.2, roof_height=4., roof_shape='gabled', **W); put(P.difference(area(f, 2.65, 10.85, -40, 1)), height=6.8, roof_shape='flat', **{**W, 'building_colour': '#dedacf'})
        elif i == MAMMUT2: W = dict(building='retail', building_levels=5, roof_shape='flat', building_colour='#a99287', roof_colour='#a09b92'); q = P.buffer(-5.5); put(P.difference(q.buffer(.05)), height=19.4, **W); put(q, height=24., **{**W, 'building_colour': '#7f9aa8'})
        elif i == MAMMUT1:
            W = dict(building='retail', building_levels=4, roof_shape='flat', building_colour='#b5aaa0', roof_colour='#a09b92'); c = Point(DRUM).buffer(8.2, 10); q = P.buffer(-4.5).difference(c.buffer(.1)); put(P.union(c).difference(shapely.union_all([q, c]).buffer(.05)), height=17.6, **W); put(q, height=21.6, **{**W, 'building_colour': '#7f9aa8'}); put(c, height=23., **{**W, 'building_colour': '#6f8fa0'})
        elif i == BRIDGE: out.append({**it, 't': {**t, 'building:colour': '#7f9aa8', 'roof:colour': '#8f9190'}})
        elif i == MARKET: put(P, height=9.2, building='retail', building_levels=2, roof_shape='flat', building_colour='#d2d1cb', roof_colour='#9a9c9a')
        elif i == ROUND: put(Point(RCENTRE).buffer(5.4, 8), height=27.4, roof_shape='flat', building_colour='#a3a09a', roof_colour='#8f8d88')
        elif i == SITE: put(P.union(Point(RCENTRE).buffer(14)).difference(Point(RCENTRE).buffer(5.45, 8)), height=4.8, roof_shape='flat', building_colour='#a8a59e', roof_colour='#98958e')
        elif i == KAAN: put(P.buffer(.5, join_style='mitre'), height=4.4, roof_shape='flat', building_colour='#8f8676', roof_colour='#5a4a3c')
        else: out.append(it)
    final[:] = out


def clear(g): return shapely.union_all([area(frame(*FRONT[PASARET]), 0, 15, 0, 16), area(frame(*FRONT[REMETE]), -8, 14, 0, 26), area(frame(*FRONT[REMETE]), 1, 6, 0, 60), area(frame(*FRONT[CAPISTRAN]), -4, 16, 0, 12), area(frame(*FRONT[SPIRIT]), -2, 12, 0, 40), area(frame(*FRONT[KING]), -1, 16, 0, 9),
    area(frame(*FRONT[SHUL]), 0, 14, 0, 14), OVAL, Polygon([tuple(GATE[0]+GATE[1]*a+np.array((GATE[1][1], -GATE[1][0]))*b) for a, b in ((18, -8), (34, -8), (34, 8), (18, 8))]), Point(-7508.3, -4016.1).buffer(8), Point(-3128., -1396.).buffer(5), Point(DRUM).buffer(14)])
def build(g):
    k = Kit(g); n0 = len(k.sink.v)
    for part in (pasaret, bus, francis, friary, remete, king, capistran, spirit, holyland, shul, mammut1, mammut2, market, roundhotel, kaan): part(k)
    if len(k.sink.v) > n0: print('II: tris', (len(k.sink.v)-n0)//3)
def tall(k, i): return sorted(k.at[i], key=lambda q: -(q[1]['y']+q[1]['h']))
def lattice(k, f, u0, u1, y0, y1, col, step=.62, e=.12):      # a pierced screen: small openings between bars
    for u in np.linspace(u0, u1, max(int((u1-u0)/step), 1)+1): k.box(f, u-.1, u+.1, y0, y1, 0, e, col)
    for v in np.linspace(y0, y1, max(int((y1-y0)/step), 1)+1): k.box(f, u0, u1, v-.1, v+.1, 0, e, col)


# ---------------------------------------------------------------- Pasarét, 1934: a smooth wall with three tall arches, beside it a square tower that ends in two rings of columns
def pasaret(k):
    if PNAVE not in k.at: return
    P, r = k.one(PNAVE); f = frame(*FRONT[PASARET]); f.y = r['y']; H = r['h']; C = 7.2; W, W2 = (.82, .75, .65), (.88, .84, .76); g = Front(f(0, 0, 0)[::2], f.d, f.L, k.ground(*f(C, 0, 3)[::2])-.05, f.o); H = f.y+H-g.y
    for i in (PNAVE, PTOWER, *PARTS):
        for q, s in k.at.get(i, []): k.blank(s); k.walls(q, s['y'], s['y']+s['h']-.02, W, .05); k.cornice(q, s['y']+s['h']-.12, .2, .22, (.55, .52, .48))
    k.gable(g, C, H-.05, 14.6, 1.35, W, -.3, .08, (.50, .47, .43)); F = k.moved(g, .06); k.box(F, 3.7, 10.7, 9.75, 10.15, 0, 1.25, (.52, .49, .45), True); [k.box(F, *sorted((C+m*3.05, C+m*3.45)), .3, 9.75, 0, 1.05, W2) for m in (-1, 1)]; [k.box(F, C+m*1.05-.16, C+m*1.05+.16, .3, 9.75, 0, .95, W2) for m in (-1, 1)]
    for u in (C-2.1, C, C+2.1):
        k.arch(F, u, .3, 1.76, 9.3, (.30, .25, .20), W2, 0, .03, sill=False); lattice(k, F, u-.82, u+.82, 3.75, 8.4, W2, .42, .12); k.panel(F, u-.8, u+.8, .3, 3.2, .1, (.07, .11, .10)); k.box(F, u-.88, u+.88, 3.2, 3.75, 0, .2, W2)
        S = k.moved(F, .55); H2 = k.head(u, 1.78, 8.72, 8, False); [k.quad(S(*a), S(*b), S(b[0], 9.75), S(a[0], 9.75), W2) for a, b in zip(H2, H2[1:])]
    steps(k, g, 3.2, 11.2, 0, .3, 2.6, 1.2, STONE, 2); k.box(g, 3.2, 11.2, 0, .3, 0, 1.2, STONE)
    for m in (-1, 1): u = C+m*5.; p = F(u, 3.6, .25); k.figure(p[0], p[2], p[1], 2.7, tuple(f.o), (.80, .76, .68), n=6); k.box(F, u-.5, u+.5, 3.3, 3.6, 0, .6, W2); k.box(F, u-.85, u+.85, 1.5, 2.05, 0, .1, (.12, .22, .20))
    p = g(C, H+1.2, 0); k.cross(p[0], p[2], p[1], 2.2, f.d, IRON); c = F(C, H+2.4, .02); [k.beam(g(C+.62*math.cos(a), H+2.7+.62*math.sin(a), 0), g(C+.62*math.cos(a+.79), H+2.7+.62*math.sin(a+.79), 0), .07, .07, IRON) for a in np.arange(8)*math.pi/4]
    for s in k.sides(P, r['y'], 12.):
        if abs(s.o @ f.o) > .5: continue
        n = 6
        for j in range(n): u = s.L*(j+.5)/n; [k.arch(s, u+m*.55, 6.2, .8, 3.2, GLASS, W, .1, .1, bars=0, sill=False) for m in (-1, 1)]; disc(k, s, u, 10.1, .34, .1, GLASS, 10)
        for j in range(n if s(0, 0, 0)[2] < -2985 else 0): k.arch(k.moved(s, 2.98), s.L*(j+.5)/n, .3, 2.1, 2.9, DARK, W2, .15, .1, sill=False)
    T, t = k.one(PTOWER); c = np.array(T.centroid.coords[0]); y = t['y']+t['h']; W3 = (.80, .73, .62)
    for s in k.faces(Front((0, 0), f.d, 0, 0, f.o), float(c @ f.d), t['y'], float(c @ f.o), 2.5): k.panel(s, -.16, .16, 5.5, 25., .1, W2); [k.panel(s, -.3, .3, v, v+.75, .13, DARK) for v in (6.5, 10., 13.5, 17., 20.5)]; k.panel(s, -.1, .1, 23, 27.2, .13, DARK)
    k.drum(c[0], c[1], y, 1.55, 1.55, 7.6, (.33, .27, .22), 14); k.turned(c[0], c[1], y+7., [(2.5, 0), (2.5, 1.0), (1.55, 1.0)], W3, 20); k.turned(c[0], c[1], y, [(2.5, 0), (2.5, .35), (0, .35)], W3, 20)
    for a in range(10): s = around(c[0], c[1], a*math.pi/5, 2.18, y); k.box(s, -.24, .24, .3, 7.05, -.45, .22, W3, True)
    for a in range(20): v = a*math.pi/10; k.beam((c[0]+2.18*math.cos(v), y+6.75, c[1]+2.18*math.sin(v)), (c[0]+2.18*math.cos(v+.16), y+7.05, c[1]+2.18*math.sin(v+.16)), .5, .5, W3)
    y += 8.; k.drum(c[0], c[1], y, 1.0, 1.0, 4.4, (.45, .40, .34), 12); [k.box(around(c[0], c[1], a*math.pi/5+.3, 1.4, y), -.13, .13, 0, 4.4, -.3, .12, W3, True) for a in range(10)]; k.turned(c[0], c[1], y+2.1, [(1.5, 0), (1.5, .3), (1., .3)], W3, 16); k.turned(c[0], c[1], y+4.4, [(1.62, 0), (1.62, .6), (0, .8)], (.50, .47, .43), 16); k.cross(c[0], c[1], y+5., 3.2, f.d, IRON)


def bus(k):      # the bus terminus of 1937: a crescent of glass under a thin roof
    if BUS not in k.at: return
    P, r = k.one(BUS); k.blank(r); y, h = r['y'], r['h']; k.walls(P, y, y+h-.3, (.80, .77, .69), .04); f = frame(*FRONT[BUS]); mid = np.array(f(18.5, 0, 26)[::2]); k.slab(P.buffer(1.3, join_style='mitre'), y+h-.32, y+h+.12, (.86, .84, .78))
    for s in k.sides(P, y, 3., .05):
        c = np.array(s(s.L/2, 0, 0)[::2]); inner = float((mid-c) @ s.o) > 18
        if inner: k.panel(s, .15, s.L-.15, .35, h-.5, .1, (.16, .20, .23)); [k.box(s, u-.05, u+.05, .2, h-.4, .08, .18, (.40, .43, .42)) for u in np.linspace(.15, s.L-.15, 5)]; k.box(s, 0, s.L, 2.6, 2.7, .08, .18, (.40, .43, .42)); p = s(0, 0, 1.9); k.drum(p[0], p[2], p[1]-.2, .13, .13, h, (.80, .78, .72), 8)
        elif s.L > 5: [k.window(s, s.L*(j+.5)/3, 1.9, 1.3, 1.1, GLASS, (.70, .68, .62), .08) for j in range(3)]


# ---------------------------------------------------------------- the Franciscans on Margit körút, 1770: two towers of three storeys, yellow between white pilasters
def curvy(k, F, u, y, w, h, e, col, trim):      # a baroque window: round above and below, drawn in at the waist
    P = [(u+w/2*(1-.22*math.cos(4*a)*(abs(math.sin(a)) < .75))*math.cos(a), y+h/2+h/2*math.sin(a)) for a in np.arange(28)*math.pi/14]; c = (u, y+h/2); [k.tri(F(*c, e), F(*a, e), F(*b, e), col) for a, b in zip(P, P[1:]+P[:1])]
    [k.beam(F(*a, e+.05), F(*b, e+.05), .34, .3, trim) for a, b in zip(P, P[1:]+P[:1])]; [k.panel(F, u+m*w*.17-.05, u+m*w*.17+.05, y+.25, y+h-.25, e+.04, trim) for m in (-1, 1)]; [k.panel(F, u-w*.4, u+w*.4, y+h*q-.05, y+h*q+.05, e+.04, trim) for q in (.3, .55, .78)]
def niche(k, F, u, y, w, h, d): k.arch(F, u, y, w, h, (.60, .55, .44), CREAM, .16, .07, sill=True); p = F(u, y+.1, .3); k.figure(p[0], p[2], p[1], h*.78, d, (.55, .50, .42), n=6)
def francis(k):
    i = FBODY if FBODY in k.at else FRANCIS
    if i not in k.at: return
    f = frame(*FRONT[FRANCIS]); Q = tall(k, i); f.y = k.ground(*f(8.8, 0, 3)[::2])-.1; W, Y, D = CREAM, (.82, .66, .36), tuple(f.o); base = (.60, .55, .46)
    for P, r in Q: k.blank(r); k.walls(P, r['y'], r['y']+r['h']-.02, Y, .04)
    hb = Q[0][1]['y']+Q[0][1]['h']-f.y; c0, c1, c2 = 4.6, 15.6, hb-6.6      # three cornices of the towers
    F = Front(f(0, 0, -1.5)[::2], f.d, f.L, f.y, f.o); C = 8.85
    for P, r in Q:
        if r['h'] > 19: continue
        for s in k.sides(P, f.y, 8.):
            if abs(s.o @ f.o) > .5: continue
            top = r['y']+r['h']-f.y; k.box(s, 0, s.L, top-.8, top-.05, 0, .55, W); n = 4; [k.box(s, j*s.L/n-.45, j*s.L/n+.45, 0, top-.8, 0, .22, W) for j in range(n+1)]; [k.arch(s, (j+.5)*s.L/n, 7., 1.8, 4.4, GLASS, W, .25, bars=2) for j in range(n)]
    for u in (2.05, 15.65):      # towers
        for s in k.faces(f, u, 0, -2.95, 2.86, 2.98):
            back = s.o @ f.o < -.9; lo = c1 if back else 0; h2 = s.L/2
            if not back: k.box(s, -h2-.1, h2+.1, 0, 1., 0, .3, base); k.box(s, -h2-.25, h2+.25, c0, c0+.35, 0, .42, base); k.box(s, -h2-.35, h2+.35, c1, c1+.55, 0, .55, W); k.box(s, -h2-.65, h2+.65, c1+.55, c1+1.05, 0, .85, W); k.box(s, -h2-.3, h2+.3, c1+2.5, c1+2.9, 0, .45, base)
            k.box(s, -h2-.5, h2+.5, c2, c2+.75, 0, .8, W); k.box(s, -h2-.3, h2+.3, c2+.75, c2+1.2, 0, .5, W)
            for m in (-1, 1):
                a, b = sorted((m*h2, m*(h2-1.15)))
                if not back: k.box(s, a, b, 0, c0, 0, .3, W); k.box(s, a, b, c0+.35, c1, 0, .32, W); k.box(s, a, b, c1+2.9, c2, 0, .32, W); k.box(s, a-.1, b+.1, c2-1.0, c2-.25, 0, .5, (.62, .57, .46))
                k.box(s, a, b, c2+1.2, hb-1., 0, .3, W); k.box(s, a-.1, b+.1, hb-1.7, hb-1.05, 0, .46, (.62, .57, .46))
            k.arch(s, 0, c2+1.9, 1.5, 3.1, (.10, .12, .12), W, .22, .08); [k.panel(s, -.7, .7, c2+2.+j*.32, c2+2.08+j*.32, .12, (.30, .32, .30)) for j in range(8)]
            for j in range(8): a, b = -h2-.45+j*(s.L+.9)/8, -h2-.45+(j+1)*(s.L+.9)/8; z = lambda q: hb-1.+.75*max(0, math.cos(q/(h2+.45)*math.pi*.62)); k.quad(s(a, z(a), .75), s(b, z(b), .75), s(b, z(b)+.6, .75), s(a, z(a)+.6, .75), W); k.quad(s(a, z(a)+.6, .75), s(b, z(b)+.6, .75), s(b, z(b)+.6, -.5), s(a, z(a)+.6, -.5), W); k.quad(s(a, z(a), .75), s(b, z(b), .75), s(b, z(b), 0), s(a, z(a), 0), W)
            if back: continue
            k.arch(s, 0, c1+3.8, 1.5, 3.2, (.16, .19, .18), W, .22, .08); k.box(s, -1.1, 1.1, c1+3.1, c1+3.8, 0, .4, base)
            if s.o @ f.o > .9: k.window(s, 0, 7.1, 1.5, 2.6, (.14, .15, .15), base, .16, .08); k.gable(s, 0, 9.95, 2.3, .7, base, 0, .4); niche(k, s, 0, 11.3, 1.3, 2.7, D); k.arch(s, 0, 1.7, 1.4, 1.7, (.14, .15, .15), base, .18, .08)
            else: k.window(s, 0, 7.1, 1.3, 2.6, (.14, .15, .15), base, .16, .08)
        k.squared(f, u, hb-.1, -2.95, [(2.9, 0), (2.7, .6), (1.7, 1.5), (1.05, 2.3), (.5, 3.2), (.08, 4.)], (.38, .50, .45) if u > 9 else (.27, .30, .32)); p = f(u, hb+3.8, -2.95); k.spike(p[0], p[2], p[1], 1.4, GOLD); k.cross(p[0], p[2], p[1]+1.2, 1.5, f.d, IRON)
    top = 23.4; a, b = 5., 12.7
    k.box(F, a, b, 0, 1., 0, .25, base); k.box(F, a, b, c0, c0+.35, 0, .35, base); k.box(F, a, b, c1, c1+1.05, 0, .7, W); k.box(F, a, b, c1+2.5, c1+2.9, 0, .4, base); k.box(F, a, b, top-.6, top, 0, .6, W); k.gable(F, C, top, b-a, 1.9, W, -.5, .5, (.70, .66, .56)); k.gable(F, C, top+.35, b-a-1.6, 1.15, Y, .4, .56)
    for u in (5.5, 7.05, 10.65, 12.2): k.box(F, u-.35, u+.35, 0, c1, 0, .2, W); k.box(F, u-.35, u+.35, c1+2.9, top-.6, 0, .2, W); k.box(F, u-.45, u+.45, top-1.3, top-.65, 0, .32, (.62, .57, .46))
    curvy(k, F, C, 7., 2.5, 4.3, .14, (.20, .23, .26), W); niche(k, F, C, c1+3.4, 1.2, 2.5, D); k.box(F, C-1.75, C+1.75, 0, 4.9, 0, .45, base); G = k.moved(F, .45); k.arch(G, C, .3, 1.9, 3.9, (.07, .20, .16), base, .3, .08); k.gable(G, C, 4.9, 3.9, .9, base, 0, .35); p = G(C, 5.6, .2); k.figure(p[0], p[2], p[1], 1.3, D, (.50, .46, .38), n=6)
    k.box(f, C-2.4, C+2.4, 0, .25, -1.5, .4, STONE)


# ---------------------------------------------------------------- the friary beside it: green dormers and a raised gable over the street
def friary(k):
    if FRIARY not in k.at: return
    P, r = k.one(FRIARY); f = k.side(P, (.94, .34), r['y']); top = r['h']; far = f(0, 0)[2] > f(f.L, 0)[2]; at = lambda u: f.L-u if far else u      # u is counted from the church
    GREEN, TILE, W, Y = (.15, .29, .21), (.33, .25, .19), (.86, .82, .70), tuple(r['c'])
    for u in (3.2, 6.2, 8.4, 11.6, 15.2, 26.6, 30.6): k.dormer(f, at(u), top+.55, -.35, 1.05, 1.45, GREEN, GREEN, 1.6, (.14, .19, .17))
    c, w, n, h, back = at(20.6), 3.7, 2.7, 3.05, -1.35; A, B, C, D = f(c-w, top-.05, .12), f(c+w, top-.05, .12), f(c+n, top+h, .12), f(c-n, top+h, .12)
    k.quad(A, B, C, D, Y); [k.tri(f(c+m*w, top-.05, .12), f(c+m*n, top+h, .12), f(c+m*n, top+h, back), TILE) for m in (-1, 1)]
    for m in (-1, 1): k.beam(f(c+m*w, top, .2), f(c+m*n, top+h, .2), .22, .2, GREEN); k.window(f, c+m*1.25, top+.75, 1.0, 1.55, (.16, .20, .22), W, .16, .16)
    k.box(f, c-n-.25, c+n+.25, top+h-.05, top+h+.15, back, .45, GREEN); L, R, H1, H2 = f(c-n-.25, top+h+.15, .45), f(c+n+.25, top+h+.15, .45), f(c-n+1.2, top+h+1.2, -2.6), f(c+n-1.2, top+h+1.2, -2.6)
    k.quad(L, R, H2, H1, TILE); k.tri(L, H1, f(c-n-.25, top+h, -2.6), TILE); k.tri(R, f(c+n+.25, top+h, -2.6), H2, TILE)


# ---------------------------------------------------------------- Máriaremete, 1899: brick with stone frames, one tall tower in front
def remete(k):
    if REMETE not in k.at: return
    f = frame(*FRONT[REMETE]); f.y = k.ground(*f(3.2, 0, 2)[::2])-.1; W = (.80, .77, .70); C, e0 = 3.2, -3.2; T, t = k.one(RTOWER); H = t['y']+t['h']-f.y; B2 = (.66, .50, .36)
    for i in (REMETE, RTOWER):
        for P, r in k.at.get(i, []):
            k.blank(r); y, h = r['y'], r['h']; k.walls(P, y, y+h-.02, BRICK, .05)
            for s in k.sides(P, y, 1.8):
                if i == RTOWER or s.o @ f.o > .9 and s.L > 9: continue
                m = s(s.L/2, 0, .4)
                if any(q is not P and q.contains(Point(m[0], m[2])) for j in (REMETE, RTOWER) for q, _ in k.at.get(j, [])): continue
                k.box(s, 0, s.L, 0, 1.1, 0, .2, W); k.box(s, 0, s.L, h-.5, h-.05, 0, .35, W); n = max(round(s.L/5.2), 1); [k.arch(s, (j+.5)*s.L/n, 3., 1.3, 5., GLASS, W, .2, .09, pointed=True, bars=1) for j in range(n) if s.L > 3]
                if s.L > 7: [k.box(s, j*s.L/n-.45, j*s.L/n+.45, 0, h*.72, 0, .9, BRICK) for j in range(n+1)]; [k.box(s, j*s.L/n-.5, j*s.L/n+.5, h*.72, h*.72+.25, 0, 1., W) for j in range(n+1)]
    for m, u in ((-1, -7.35), (1, 12.5)):      # gabled arms
        s = Front(f(u, 0, -23.8)[::2], (-f.o[0]*m, -f.o[1]*m), 0, f.y, f.d*m); s = Front(s.a, s.d, 0, k.ground(s.a[0]+s.o[0]*2, s.a[1]+s.o[1]*2)-.1, s.o); d = f.y-s.y; k.gable(s, 0, 9.6+d, 6.4, 4.4, BRICK, -.3, .06, W); disc(k, s, 0, 11.2+d, .8, .12, GLASS, 14); [k.beam(s(.95*math.cos(a), 11.2+d+.95*math.sin(a), .12), s(.95*math.cos(a+.4), 11.2+d+.95*math.sin(a+.4), .12), .2, .16, W) for a in np.arange(16)*math.pi/8]
        k.saddle(s, -3.4, 3.4, -9., .15, 9.6+d, 4.5, ROOFRED, 'e')
    for u0, u1 in ((-6.3, 0), (6.4, 10.85)):      # shoulders of the nave beside the tower
        s = Front(f(0, 0, -4.55)[::2], f.d, 0, f.y, f.o); c = (u0+u1)/2; k.arch(s, c, 2.6, .8, 4.2, GLASS, W, .16, .1, pointed=True); disc(k, s, c+(.8 if u0 < 0 else -.8), 9.9, .42, .12, GLASS, 12); k.box(s, u0, u1, 0, 1.1, 0, .2, W)
    N = Front(f(0, 0, -4.5)[::2], f.d, 0, f.y, f.o); k.gable(N, 2.27, 9.35, 17.3, 6.1, BRICK, -.3, .04, W); [k.box(N, *sorted((u, u+m*1.1)), 0, 8.6, 0, 1.3, BRICK) or k.box(N, *sorted((u-.05*m, u+m*1.15)), 8.6, 8.9, 0, 1.4, (.36, .50, .44)) for m, u in ((1, -6.4), (-1, 10.95))]
    F = Front(f(0, 0, .06)[::2], f.d, 0, f.y, f.o)
    for m in (-1, 1): [k.box(F, *sorted((C+m*(3.3+q*.0), C+m*(4.5-j*.35))), j*5.3, (j+1)*5.3, -1.2, 1.1-j*.3, BRICK, True) for j, q in enumerate((0, 0, 0))]; k.box(F, *sorted((C+m*3.2, C+m*4.6)), 15.9, 16.3, -1.3, 1., (.36, .50, .44), True)
    k.box(F, C-3.3, C+3.3, 0, 1.2, 0, .25, W); k.arch(F, C, .5, 2.2, 4.2, (.18, .11, .07), W, .45, .1); k.box(F, C-2.2, C-1.6, .5, 5., 0, .9, W); k.box(F, C+1.6, C+2.2, .5, 5., 0, .9, W); k.gable(F, C, 5., 5., 3.1, W, 0, .9, (.30, .31, .33)); p = F(C, 8.1, .5); k.cross(p[0], p[2], p[1], 1.3, f.d, W); k.arch(F, C, 10.3, .8, 2.2, DARK, W, .2, .1); steps(k, F, C-3., C+3., 0, .5, 2.6, 1.4, STONE, 3); k.box(F, C-3., C+3., 0, .5, 0, 1.4, STONE)
    for s in k.faces(f, C, 0, e0, 3.25):
        low = 16.6 if s.o @ f.o > -.9 else 15.
        k.box(s, -3.35, 3.35, 16.4, 16.8, 0, .4, (.36, .50, .44)); k.box(s, -3.35, 3.35, 26.2, 26.55, 0, .25, W); k.arch(s, 0, 18., .85, 6.8, DARK, W, .24, .1, pointed=False); [k.panel(s, -.4, .4, v, v+.07, .14, W) for v in np.arange(18.6, 24.4, .45)]
        for u in (-1.05, 1.05): k.arch(s, u, 27.6, 1.15, 4., DARK, W, .22, .1, pointed=True); [k.panel(s, u-.5, u+.5, v, v+.07, .14, (.33, .29, .25)) for v in np.arange(28., 31., .35)]
        k.gable(s, 0, H-.6, 6.7, 4.9, BRICK, -.5, .1, W); disc(k, s, 0, 33.6, .98, .16, W, 18); disc(k, s, 0, 33.6, .8, .2, (.90, .89, .84), 18); k.beam(s(0, 33.6, .26), s(0, 34.25, .26), .08, .05, IRON); k.beam(s(0, 33.6, .26), s(.45, 33.4, .26), .08, .05, IRON); [k.box(s, *sorted((m*3.3, m*2.75)), H-1., H+1.4, -.4, .3, W) for m in (-1, 1)]
        k.tri(s(-3.35, H-.6, .1), s(3.35, H-.6, .1), s(0, H+4.3, -3.2), SLATE); [k.quad(s(m*3.35, H-.6, .1), s(0, H+4.3, .1), s(0, H+4.3, -3.2), s(m*3.35, H-.6, -3.2), SLATE) for m in (-1, 1)]
    p = f(C, 0, e0); k.turned(p[0], p[2], f.y+H+.4, [(3.0, 0), (2.1, 4.), (1.05, 10.), (.12, 16.6)], SLATE, 8, math.pi/8); k.spike(p[0], p[2], f.y+H+16.8, 1.6, GOLD); k.cross(p[0], p[2], f.y+H+18., 1.6, f.d, IRON)


# ---------------------------------------------------------------- Christ the King, Rózsadomb, 1926: rough brown stone at the edges, plaster between, a great round doorway
def quoins(k, f, u, m, y0, y1, e, col, w=(1.5, 1.), step=.75):      # stones that end in steps, from the edge u towards m
    for j in range(int((y1-y0)/step)): k.panel(f, *sorted((u, u+m*w[j % 2])), y0+j*step, y0+(j+1)*step, e, tuple(c*(1-.05*(j % 3)) for c in col))
def king(k):
    if KING not in k.at: return
    f = frame(*FRONT[KING]); Q = tall(k, KING); f.y = k.ground(*f(5.3, 0, 4)[::2])-.1; R, L = RUBBLE, PLASTER; C = 5.3; N = max(Q, key=lambda q: q[0].area); top = N[1]['y']+N[1]['h']-f.y; TW = min(Q, key=lambda q: abs(q[1]['h']-14)); TH = TW[1]['y']+TW[1]['h']-f.y
    for P, r in Q:
        k.blank(r); y, h = r['y'], r['h']; k.walls(P, y, y+h-.02, L, .04); k.walls(P, y, f.y+2.2, R, .12)
        for s in k.sides(P, f.y, 4.):
            if s.o @ f.o > .9 or P is TW[0]: continue
            H = y+h-f.y; n = max(round(s.L/4.6), 1); m = s(s.L/2, 0, .5); hid = any(q is not P and q.contains(Point(m[0], m[2])) and q0['h'] > 7 for q, q0 in Q)
            if hid: continue
            k.box(s, 0, s.L, H-.35, H-.05, 0, .4, ROOFRED); [k.arch(s, (j+.5)*s.L/n, 3., .95, min(2.8, H-4), GLASS, R, .3, .08, bars=1) for j in range(n)]; [k.box(s, j*s.L/n-.5, j*s.L/n+.5, 0, H*.7, 0, .8, R) for j in range(n+1)]
    F = Front(f(0, 0, .05)[::2], f.d, 0, f.y, f.o); k.gable(F, C, top, 10.9, 6.6, L, -.4, .06, R)
    for u, m in ((0, 1), (10.6, -1)): quoins(k, F, u, m, 2.2, top, .1, R)
    for j in range(9):
        for m in (-1, 1): v = top+j*.72; w = 5.45*(1-(v-top)/6.6); k.quad(F(C+m*w, v, .1), F(C+m*max(w-1.05-(j % 2)*.35, 0), v, .1), F(C+m*max(w-1.05-(j % 2)*.35, 0), v+.6, .1), F(C+m*max(w-.5, 0), v+.6, .1), tuple(c*(1-.05*(j % 3)) for c in R))
    k.box(F, C-4.2, C+4.2, 0, 4.4, 0, .12, R)
    for j, (w, h, e, c) in enumerate(((7., 6.9, .14, (.58, .51, .42)), (5.9, 6.3, .2, (.47, .41, .34)), (4.9, 5.7, .26, (.56, .49, .40)), (3.9, 5.1, .32, (.45, .39, .32)))): k.arch(F, C, 1.4, w, h, c, (.66, .56, .43), .22, e, 14, sill=False)
    k.arch(F, C, 1.4, 2.5, 4.1, (.05, .045, .04), (.66, .56, .43), .22, .4, 12, sill=False); steps(k, F, C-3.6, C+3.6, 0, 1.4, 4., 1.2, (.66, .58, .46), 8); k.box(F, C-3.6, C+3.6, 0, 1.4, 0, 1.2, (.66, .58, .46))
    for m in (-1, 1): k.beam(F(C+m*3.4, .9, 4.), F(C+m*2.4, 2.4, 1.2), .07, .07, IRON)
    disc(k, F, C, 10., 1.8, .12, (.58, .48, .37), 20); disc(k, F, C, 10., 1.15, .18, (.20, .22, .22), 20)
    for a in range(20): v = a*math.pi/10; k.beam(F(C+1.5*math.cos(v), 10+1.5*math.sin(v), .2), F(C+1.5*math.cos(v+.33), 10+1.5*math.sin(v+.33), .2), .5, .22, (.66, .56, .43)); a % 2 or k.beam(F(C, 10, .22), F(C+1.15*math.cos(v), 10+1.15*math.sin(v), .22), .07, .05, R)
    for m in (-1, 1): [disc(k, F, C+m*(2.1+j*.62), 8.7-j*.42, .42, .16+.03*(j % 2), (.63, .53, .41), 10) for j in range(4)]
    p = F(C, top+6.5, -.1); k.cross(p[0], p[2], p[1], 1.4, f.d, R); x = 13.1      # the tower: leaning walls, an eight-sided belfry, a pointed cap
    for s in k.faces(f, x, 0, -2.6, 2.55):
        if s.o @ f.o < -.9: k.panel(s, -2.55, 2.55, 6, TH, .06, L); continue
        for y0, y1, a, b in ((-.5, TH, 1.0, .0),): k.quad(s(-2.55-a, y0, a), s(2.55+a, y0, a), s(2.55+b, y1, b+.06), s(-2.55-b, y1, b+.06), R)
        k.quad(*(s(u, v, 1.02*(1-(v+.5)/(TH+.5))+.1) for u, v in ((-1.5, 6.2), (1.5, 6.2), (1.35, TH-1.2), (-1.35, TH-1.2))), L)
        for m in (-1, 1): [k.quad(*(s(m*u, v, 1.02*(1-(v+.5)/(TH+.5))+.12) for u, v in ((1.55, y), (.95, y), (.95, y+.6), (1.55, y+.6))), R) for y in np.arange(6.2, TH-1.3, 1.25)]
        E = k.moved(s, .45); k.arch(E, 0, TH-4.6, .7, 1.7, DARK, R, .35, .1); s.o @ f.o > .9 and k.arch(k.moved(s, .95), 0, .3, 1.1, 2.7, (.10, .08, .06), (.62, .52, .40), .2, .1, pointed=True)
    p = f(x, TH, -2.6); k.turned(p[0], p[2], p[1]-.1, [(3.7, 0), (3.7, .3), (2.5, .5), (2.4, 2.9), (2.7, 3.), (2.7, 3.3)], R, 8, math.pi/8)
    for a in range(8): s = around(p[0], p[2], a*math.pi/4, 2.26, p[1]+.6); k.arch(s, 0, .3, 1.05, 1.5, DARK, (.62, .52, .40), .14, .06)
    k.turned(p[0], p[2], p[1]+3.2, [(2.6, 0), (1.9, 1.6), (.12, 7.)], ROOFRED, 8, math.pi/8); k.spike(p[0], p[2], p[1]+10., 1.2, GOLD); k.cross(p[0], p[2], p[1]+11., 1., f.d, GOLD)


# ---------------------------------------------------------------- St John of Capistrano, Tövis utca: white walls, a band of windows between two roofs, four white beams as a tower
def capistran(k):
    if CAPISTRAN not in k.at: return
    f = frame(*FRONT[CAPISTRAN]); Q = tall(k, CAPISTRAN); N = Q[0]; f.y = k.ground(*f(5.6, 0, 3)[::2])-.1; W, B = (.86, .86, .83), (.30, .19, .16); top = N[1]['y']+N[1]['h']-f.y; C = 5.65
    for P, r in Q: k.blank(r); k.walls(P, r['y'], r['y']+r['h']-.02, W, .04)
    F = Front(f(0, 0, -2.95)[::2], f.d, 0, f.y, f.o); G = k.moved(F, .05); lo = [r['y']+r['h']-f.y for P, r in Q if 60 < P.area < 130 and r['h'] < 7]; lo = max(lo) if lo else 6.6
    for m, a, b in ((-1, 1.4, -3.5), (1, 9.9, 14.8)):      # lean-to roofs against the raised middle
        k.quad(F(a, lo+2.3, .25), F(b+m*.3, lo, .25), F(b+m*.3, lo, -20.8), F(a, lo+2.3, -20.8), B); [k.tri(F(a, lo, e), F(b, lo, e), F(a, lo+2.2, e), W) for e in (.06, -20.6)]
        s = Front(F(a, 0, 0)[::2], -f.o, 0, f.y, f.d*m); [k.panel(s, q, q+2.7, lo+2.5, top-.35, .08, GLASS) for q in np.arange(1., 19., 3.)]; k.beam(F(a+m*.35, top, .3), F(a+m*.35, top, -20.9), .7, .22, B)
        s = Front(F(b, 0, 0)[::2], -f.o, 0, f.y, f.d*m); [k.panel(s, q, q+1., 2., 4.6, .08, GLASS) for q in (4., 8.5, 13., 17.)]
    k.gable(G, C, top, 9., 3.6, W, -.2, .06, B); p = F(C, top+3.5, 0); k.cross(p[0], p[2], p[1], 1.7, f.d, (.55, .54, .52))
    for u in (-2.05, 0, 2.05): k.window(G, C+u, 4.7, 1.0, 4.8, (.17, .15, .16), (.45, .30, .27), .1, .08)
    for j in range(9): a = -1.1+j*.28; k.beam(G(C+.9*math.sin(a), top-.4+j*.05, .1), G(C+3.0*math.sin(a), top+.9+1.6*math.cos(a), .1), .06, .05, (.55, .55, .53))
    k.slab(area(f, .2, 11.1, -3., .2), f.y+3.4, f.y+4., W); [k.box(f, u-.22, u+.22, 0, 3.4, -.5, -.05, W, True) for u in (.7, 10.6)]; k.panel(G, C-2.6, C+2.6, .15, 3.1, .1, (.12, .10, .10)); [k.panel(G, C+u-.05, C+u+.05, .15, 3.1, .14, (.50, .36, .30)) for u in (-2.6, -1.3, 0, 1.3, 2.6)]; k.slab(area(f, -.6, 11.9, -3., .6), f.y-.6, f.y+.12, STONE)
    p = f(C, 0, -20.); yy = f.y+top+2.2; k.squared(f, C, top+1.5, -20., [(2.2, 0), (2.2, 2.2), (2.5, 2.2), (2.5, 2.5), (0, 2.9)], W); T = (p[0], yy+9.8, p[2])
    for s in k.faces(f, C, top+1.5, -20., 2.22): k.panel(s, -1.7, 1.7, .9, 1.8, .05, GLASS)
    for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)): q = f(C+a*1.9, 0, -20.+b*1.9); k.beam((q[0], yy+1.6, q[2]), (T[0]+(q[0]-p[0])*.16, T[1], T[2]+(q[2]-p[2])*.16), .34, .34, W)
    k.beam((p[0], T[1]-.3, p[2]), (p[0], T[1]+.1, p[2]), 1.1, 1.1, W); k.cross(p[0], p[2], T[1], 2.6, f.d, IRON)


# ---------------------------------------------------------------- the Holy Spirit church, Remetekertváros: a high block with three pointed hollows, a square tower behind it
def spirit(k):
    if SPIRIT not in k.at: return
    f = frame(*FRONT[SPIRIT]); Q = tall(k, SPIRIT); f.y = k.ground(*f(4.6, 0, 3)[::2])-.1; W, S = (.78, .77, .73), (.66, .65, .61); C = 4.6; RF = (.50, .39, .36); TOWER = min(Q, key=lambda q: Point(f(-.9, 0, -35.6)[::2]).distance(q[0].centroid)); BLOCK = min(Q, key=lambda q: Point(f(4.6, 0, -3.7)[::2]).distance(q[0].centroid)); H = BLOCK[1]['y']+BLOCK[1]['h']-f.y
    for P, r in Q:
        k.blank(r); k.walls(P, r['y'], r['y']+r['h']-.02, W, .04)
        for s in k.sides(P, r['y'], 9.):
            if P is TOWER[0] or P is BLOCK[0] or abs(s.o @ f.o) > .5: continue
            n = 5; [k.window(s, (j+.5)*s.L/n, 3.2, 1., 4.2, GLASS, S, .12, .08) for j in range(n)]; k.box(s, 0, s.L, r['h']-.3, r['h']-.02, 0, .5, RF)
    F = Front(f(0, 0, .06)[::2], f.d, 0, f.y, f.o)
    for u in (C-2.9, C, C+2.9):
        k.arch(F, u, 3.7, 2.1, 10., S, W, .1, .03, 12, True, sill=False)
        for m in (-1, 1): k.quad(F(u+m*1.05, 3.7, .06), F(u, 3.7, .06), F(u, 13.6, .06), F(u+m*1.05, 11.8, .06), tuple(c*(1 if m > 0 else .86) for c in S))
        k.panel(F, u-.24, u+.24, 4.6, 10.4, .1, (.17, .22, .29)); [k.panel(F, u-.24, u+.24, v, v+.06, .12, S) for v in np.arange(5.2, 10.3, .6)]; k.panel(F, u-1.05, u+1.05, .3, 3.2, .1, (.10, .11, .13)); k.box(F, u-1.2, u+1.2, 3.2, 3.7, 0, .3, W)
    for u in (C-4.35, C-1.45, C+1.45, C+4.35): k.box(F, u-.3, u+.3, 0, 3.6, 0, .5, (.60, .56, .49)); p = F(u, 3.6, .3); k.figure(p[0], p[2], p[1], 2.7, tuple(f.o), (.62, .58, .51), n=6)
    k.slab(BLOCK[0].buffer(.35, join_style='mitre'), f.y+H-.05, f.y+H+.2, (.36, .33, .32)); k.frustum(f, (-.3, 9.5, -7.7, .3), (3.6, 5.6, -4.1, -3.3), H+.2, H+4.4, RF, RF); g = k.ground(*f(C, 0, 16)[::2])-f.y; n = max(int(abs(g)/.17), 3)
    k.slab(area(f, -1.5, 10.7, 0, 3.), f.y-1.5, f.y+.3, STONE); steps(k, f, C-3.6, C+3.6, min(g, -.2), .3, 12. if g < -1 else 4.6, 3., STONE, min(n, 24)); [k.beam(f(C+m*3.6, 1.3, 3.), f(C+m*3.6, min(g, -.2)+1., 12. if g < -1 else 4.6), .07, .07, IRON) for m in (-1, 1)]
    P, r = TOWER; y = r['y']; h = r['h']; c = P.centroid; t = Front((c.x, c.y), f.d, 0, y, f.o); k.slab(P.buffer(.25, join_style='mitre'), y+h-.05, y+h+.25, (.36, .33, .32)); k.squared(t, 0, h+.25, 0, [(2.7, 0), (.1, .9)], RF); k.cross(c.x, c.y, y+h+.9, 3., f.d, GOLD)
    for s in k.faces(t, 0, 0, 0, 2.77):
        k.panel(s, -1.6, 1.6, h-7.4, h-3.1, .08, DARK); [k.box(s, -1.6, 1.6, v, v+.2, .05, .2, W) for v in np.arange(h-7.4, h-3.2, .5)]
        for a in range(12): v = a*math.pi/6; k.beam(s(1.15*math.cos(v), h-1.6+1.15*math.sin(v), .1), s(.9*math.cos(v), h-1.6+.9*math.sin(v), .1), .12, .06, IRON)
        k.beam(s(0, h-1.6, .12), s(0, h-.75, .12), .08, .05, IRON); k.beam(s(0, h-1.6, .12), s(-.5, h-1.3, .12), .08, .05, IRON)


# ---------------------------------------------------------------- the Hungarian Holy Land church, begun 1940 and never finished: an oval of concrete without a roof, columns where the gate is
def holyland(k):
    if HOLYLAND not in k.at: return
    Q = k.at[HOLYLAND]; y = min(r['y'] for _, r in Q); W, D = (.60, .57, .53), (.47, .44, .40); H = max(r['h'] for _, r in Q)
    for P, r in Q:
        if not OVAL.buffer(.2).contains(P.representative_point()): continue
        k.blank(r); k.walls(P, r['y'], r['y']+r['h']-.02, (.70, .67, .62) if r['h'] < 6 else W, .04)
    top = max(r['y']+r['h'] for _, r in Q); a = opened(); rim = ring().intersection(a.buffer(1.)); k.slab(rim, top-2.5, top, W); [k.flat(q, top-2.5, D) for q in k.polys(rim)]; k.slab(ring().buffer(.35).difference(OVAL.buffer(-2.9)), top, top+.25, D); k.slab(OVAL.buffer(-3.2), y-1., y+.15, (.52, .50, .46))
    c, o = GATE
    for L, sign in ((OVAL.exterior, 1), (OVAL.buffer(-3.2).exterior, -1)):
        n = int(L.length/3.7); q = [np.array(L.interpolate(j*L.length/n).coords[0]) for j in range(n)]
        for j in range(n):
            p, w = q[j], q[(j+1) % n]; d = (w-p)/np.hypot(*(w-p)); m = (p+w)/2; e = np.array((d[1], -d[0])); e = e if e @ (m-c)*sign > 0 else -e; s = Front(p, d, float(np.hypot(*(w-p))), top-2.5, e); open_ = a.contains(Point(*p))
            if open_: b = Point(*p).buffer(.1); x = p-e*.45; k.drum(x[0], x[1], y+4., .42, .40, top-y-6.4, (.55, .50, .44), 10)
            else: k.box(Front(p, d, 0, y, e), -.25, .25, 0, top-y-.1, 0, .35, D)
            for v in (.45, 1.35): k.panel(s, .3, s.L-.3, v, v+.65, .1, DARK if not open_ else (.24, .22, .20)); k.panel(s, s.L/2-.12, s.L/2+.12, v, v+.65, .14, W)
            if sign < 0 and not open_: k.window(Front(p, d, 0, y, e), s.L/2, 1.2, 1.4, 1.2, GLASS, D, .1, .08)
    s = np.array((-o[1], o[0])); L = OVAL.exterior; t = max((np.array(L.interpolate(v).coords[0]) for v in np.arange(0, L.length, .5)), key=lambda q: float((q-c) @ o)-.05*abs(float((q-c) @ s))); g = Front(t, s, 0, k.ground(*(t+o*2))-.1, o)
    k.box(g, -2.9, 2.9, 0, 4., -1.2, .2, (.66, .63, .58)); k.panel(g, -2.3, 2.3, 0, 3.6, .24, (.24, .10, .10)); [k.panel(g, u-.04, u+.04, 0, 3.6, .27, (.16, .07, .07)) for u in np.linspace(-2.3, 2.3, 9)]
    F = [np.array(OVAL.buffer(-.4).exterior.interpolate(v, True).coords[0]) for v in np.linspace(0, 1, 160)]; F = [q for q in F if a.contains(Point(*q))]
    for p, w in zip(F, F[1:]):
        if np.hypot(*(p-w)) < 2: [k.beam((p[0], y+h, p[1]), (w[0], y+h, w[1]), .05, .05, WHITE) for h in (4.4, 6.)]; [k.beam((*(p+(w-p)*v),)[:1]+(y+4.2,)+(*(p+(w-p)*v),)[1:], (*(p+(w-p)*v),)[:1]+(y+6.,)+(*(p+(w-p)*v),)[1:], .03, .03, WHITE) for v in (0, .33, .66)]


# ---------------------------------------------------------------- the synagogue of Újlak, 1888: a stepped gable of yellow and red brick, squeezed between the round corners of a block of flats
def shul(k):
    if SHUL not in k.at: return
    f = frame(*FRONT[SHUL]); Q = tall(k, SHUL); f.y = k.ground(*f(6.7, 0, 3)[::2])-.1; C = 6.75; W, Y, R = (.86, .84, .78), (.63, .56, .44), (.55, .40, .33); H = max(r['y']+r['h'] for _, r in Q)-f.y
    for P, r in Q: k.blank(r); k.walls(P, r['y'], r['y']+r['h']-.02, Y if r is Q[0][1] else W, .04)
    F = Front(f(0, 0, .3)[::2], f.d, 0, f.y, f.o); w = 4.05; k.box(F, C-w, C+w, 0, H, -.6, 0, Y, True)
    for j in range(7): a = w*(1-j/7.6); k.box(F, C-a, C+a, H+j*.62, H+(j+1)*.62, -.6, .02, R if j < 5 else W, True); k.box(F, C-a-.12, C+a+.12, H+(j+1)*.62-.16, H+(j+1)*.62+.06, -.7, .16, W, True)
    for m in (-1, 1): k.box(F, *sorted((C+m*w, C+m*(w-.85))), 0, H, 0, .28, Y); k.arch(F, C+m*2.75, 1.4, .55, 3.8, GLASS, (.30, .29, .28), .14, .06, pointed=True); [k.panel(F, *sorted((C+m*w, C+m*(w-.85))), v, v+.14, .32, (.30, .29, .28)) for v in np.arange(1.2, H, 1.5)]
    k.arch(F, C, 1., 3.6, H+1.6, R, W, .32, .1, 14, True, sill=False); k.arch(F, C, H-1.8, 1.7, 3.4, (.33, .35, .35), W, .1, .2, 12, True, sill=False)
    for u in (-.95, .95): k.arch(F, C+u, 1.2, 1., 6.4, R, W, .2, .24, 10, True, sill=False); k.box(F, C+u*1.95-.16, C+u*1.95+.16, 1., 5.6, 0, .5, W)
    k.arch(F, C, 2., .9, 7.2, (.55, .36, .28), W, .2, .32, 10, True, sill=False); k.box(F, C-w, C+w, 0, .9, 0, .4, W); p = F(C, H+4.5, -.3); k.spike(p[0], p[2], p[1], 2.2, IRON, .12); k.cross(p[0], p[2], p[1]+.4, .1, f.d, IRON)
    G = Front(f(0, 0, .06)[::2], f.d, 0, f.y, f.o)
    for u in (1.35, 12.15): k.arch(G, u, 2.4, 1.1, 2.5, DARK, W, .16, .06, pointed=True); k.window(G, u, .7, 1.2, .8, DARK, W, .1, .06); k.box(G, u-1.3, u+1.3, 6.3, 7.1, 0, .25, W)
    p = G(12.2, 1.6, .5); [k.beam(G(12.15+v, 1.3+abs(v)*.15, .5), G(12.15+v, 2.4, .5), .07, .07, (.80, .78, .72)) for v in np.linspace(-.7, .7, 7)]; k.beam(G(11.45, 1.5, .5), G(12.85, 1.5, .5), .08, .08, (.80, .78, .72)); k.beam(G(12.15, .5, .5), G(12.15, 1.5, .5), .1, .1, (.80, .78, .72))
    k.box(f, -1., 14.5, 0, .5, 6.2, 6.45, W, True); [k.beam(f(u, .5, 6.3), f(u, 2., 6.3), .04, .04, IRON) for u in np.arange(-1., 14.6, .3)]; k.beam(f(-1, 1.9, 6.3), f(14.5, 1.9, 6.3), .06, .06, IRON)
    if FLATS in k.at:
        r = k.one(FLATS)[1]; top = r['y']+r['h']-f.y; X = (.55, .52, .46)
        for u in (-1.35, 14.85):
            p = f(u, 0, 1.35); k.turned(p[0], p[2], f.y+4., [(.7, 0), (1.7, .5), (2.4, 1.6)], X, 18); k.turned(p[0], p[2], f.y+5.6, [(2.4, 0), (2.4, top-6.4), (2.95, top-6.2), (2.95, top-5.7), (2.1, top-5.1), (0, top-4.7)], X, 18); [k.turned(p[0], p[2], f.y+v, [(2.46, 0), (2.52, .1), (2.46, .3)], (.46, .44, .40), 18) for v in np.arange(5.9, top-1, 3.1)]
            for a in (-1.05, 0, 1.05):
                s = around(p[0], p[2], math.atan2(f.o[1], f.o[0])+a, 2.4, f.y); [k.window(s, 0, v, 1.05, 1.7, (.30, .33, .34), (.78, .76, .70), .1, .06) for v in np.arange(6.9, top-2.2, 3.1)]


# ---------------------------------------------------------------- the two shopping houses at Széna tér: stone in flat bands, glass at the foot and set back on top
def bands(k, P, y, h, col, line, foot, strip=None, green=None, free=None):
    for s in k.sides(P, y, 1.2, .1):
        m = s(s.L/2, 0, 0)
        if free is not None and free.contains(Point(m[0], m[2])): continue
        ivy = green is not None and s.o @ green > .8 and s.L > 20; k.panel(s, 0, s.L, 0, foot, .06, (.17, .24, .29))
        if s.L > 5: n = max(round(s.L/6.5), 1); [k.box(s, u-.3, u+.3, 0, foot, 0, .35, (.55, .53, .50)) for u in np.linspace(.3, s.L-.3, n+1)]; [k.box(s, 0, s.L, foot*.62, foot*.62+.12, 0, .14, (.45, .47, .48))]
        k.box(s, 0, s.L, foot, h, 0, .22, (.21, .29, .15) if ivy else col); k.box(s, 0, s.L, foot-.25, foot+.1, 0, .5, line); k.box(s, 0, s.L, h-.25, h+.25, 0, .4, line)
        if ivy:
            rng = np.random.default_rng(5); [k.box(s, u, u+rng.uniform(.8, 2.4), v, v+rng.uniform(.5, 1.6), .2, .3+rng.uniform(0, .25), tuple(np.array((.21, .30, .14))*rng.uniform(.75, 1.25))) for u, v in zip(rng.uniform(0, s.L-2.5, int(s.L*3)), rng.uniform(foot, h-1.7, int(s.L*3)))]; continue
        [k.panel(s, 0, s.L, v, v+.07, .25, line) for v in np.arange(foot+1.35, h-.5, 1.35)]
        if strip and s.L > 3: k.panel(s, .2, s.L-.2, strip, strip+1.15, .28, (.24, .36, .44)); [k.panel(s, u-.05, u+.05, strip, strip+1.15, .31, (.60, .62, .62)) for u in np.arange(.2, s.L, 1.6)]
def glazed(k, P, y0, y1, col=(.27, .35, .40), bar=(.66, .69, .70), step=2.2):
    k.walls(P, y0, y1, col, .08)
    for s in k.sides(P, y0, 1., .05): [k.panel(s, u-.05, u+.05, 0, y1-y0, .14, bar) for u in np.linspace(0, s.L, max(round(s.L/step), 1)+1)]; [k.panel(s, 0, s.L, v, v+.08, .14, bar) for v in np.arange(1.6, y1-y0, 1.6)]; k.box(s, 0, s.L, y1-y0-.25, y1-y0+.1, 0, .3, bar)
def shops(k, i):
    Q = k.at.get(i, [])
    if not Q: return None
    [k.blank(r) for _, r in Q]; low = max(Q, key=lambda q: q[0].exterior.length); high = [q for q in Q if q is not low]; y = min(r['y'] for _, r in Q); U = shapely.union_all([q.buffer(.1) for q, _ in Q]).buffer(-.1); return low, high, y, Polygon(max(shapely.get_parts(U), key=lambda q: q.area).exterior)
def mammut1(k):
    q = shops(k, MAMMUT1)
    if not q: return
    low, high, y, U = q; bands(k, U, y, low[1]['y']+low[1]['h']-y, (.70, .65, .59), (.60, .55, .50), 4.6, 13.6, None, Point(DRUM).buffer(8.6))
    for P, r in high: glazed(k, P, low[1]['y']+low[1]['h'] if P.area > 400 else y+4.2, r['y']+r['h'])
    top = max(r['y']+r['h'] for _, r in high); x, z = DRUM; ST = (.62, .55, .50); k.turned(x, z, top-5.4, [(8.45, 0), (8.45, 1.7)], (.55, .14, .16), 40); k.turned(x, z, top-.1, [(8.9, 0), (8.9, .5), (6.2, .55)], (.62, .65, .66), 40); k.turned(x, z, top+.4, [(6.2, 0), (6.2, 1.8)], (.26, .38, .46), 32); k.turned(x, z, top+2.2, [(6.6, 0), (6.6, .3), (6.1, .4), (5.2, 1.7), (3.4, 2.8), (0, 3.4)], (.63, .67, .69), 32)
    a0 = math.atan2(1., 1.); [k.box(around(x, z, a, 8.3, y), -.9, .9, 0, top-y-5.6, -.4, .35, ST) for a in (a0-1.55, a0+1.0)]; s = around(x, z, a0-.28, 8.2, y); k.box(s, -5.4, 5.4, 4.2, 4.7, -1.5, 2.4, (.40, .47, .50), True); k.turned(x, z, y-.3, [(8.34, 0), (8.34, 4.6)], (.16, .20, .23), 40); [k.box(around(x, z, a, 8.34, y), -.07, .07, 0, 4.2, 0, .1, (.55, .57, .57)) for a in np.arange(0, 6.28, .2)]; k.beam((x, top+5.5, z), (x, top+10., z), .1, .1, IRON)
def mammut2(k):
    q = shops(k, MAMMUT2)
    if not q: return
    low, high, y, U = q; bands(k, U, y, low[1]['y']+low[1]['h']-y, GRANITE, (.56, .48, .44), 5., 16., np.array((.69, -.72)))
    for P, r in high: glazed(k, P, low[1]['y']+low[1]['h'], r['y']+r['h'])
    a, b = np.array((-2109., -1233.)), np.array((-2068., -1281.)); L = float(np.hypot(*(b-a))); d = (b-a)/L; f = Front(a, d, L, y, (-d[1], d[0])); top = low[1]['y']+low[1]['h']-y+1.4      # the front to Széna tér, after photographs: two tall glass bays, a ribbed metal field
    G, BAR = (.20, .28, .36), (.62, .66, .68)
    for u0, u1 in ((15., 24.), (45., 51.)):
        k.box(f, u0, u1, 4.6, top, 0, .5, G)
        [k.box(f, u-.06, u+.06, 4.6, top, .5, .62, BAR) for u in np.linspace(u0, u1, round((u1-u0)/1.5)+1)]; [k.box(f, u0, u1, v, v+.1, .5, .6, BAR) for v in np.arange(6.4, top, 1.8)]; k.box(f, u0-.2, u1+.2, top, top+.4, 0, .9, BAR)
    k.box(f, 51., 60., 9.5, top, 0, .35, (.55, .56, .57)); [k.box(f, u-.12, u+.12, 9.5, top, .35, .55, (.66, .67, .68)) for u in np.arange(51.4, 60., .8)]


# ---------------------------------------------------------------- the market in Fény utca, 1998: white galleries, over the middle one sloping sheet of glass
def market(k):
    if MARKET not in k.at: return
    P, r = k.one(MARKET); k.blank(r); y, h = r['y'], r['h']; W, G = (.83, .83, .80), (.42, .47, .49); k.walls(P, y, y+h, W, .04)
    for s in k.sides(P, y, 4.):
        k.box(s, 0, s.L, h-.9, h+.35, 0, .25, W); k.panel(s, .3, s.L-.3, .3, 3.3, .08, (.15, .18, .20)); k.panel(s, .3, s.L-.3, 5., h-1., .08, G); [k.box(s, u-.09, u+.09, 0, h-.9, .05, .3, W) for u in np.linspace(.3, s.L-.3, max(round(s.L/4.2), 1)+1)]; [k.panel(s, .3, s.L-.3, v, v+.06, .12, W) for v in (5.8, 6.7, 7.6)]; k.box(s, 0, s.L, 3.5, 4.8, 0, .5, W)
    a, b = np.array((-2236., -1303.)), np.array((-2296., -1238.)); L = float(np.hypot(*(b-a))); d = (b-a)/L; f = Front(a, d, L, y, (d[1], -d[0])); hw = 8.5; lo, hi = h+1.2, h+8.4
    k.quad(f(0, lo, -hw), f(L, lo, -hw), f(L, hi, hw), f(0, hi, hw), (.58, .67, .72)); F = lambda u, q, up=0.: f(u, lo+(hi-lo)*(q+hw)/(2*hw)+up, q)
    [k.beam(F(u, -hw, .08), F(u, hw, .08), .12, .16, W) for u in np.linspace(0, L, 25)]; [k.beam(F(0, q, .1), F(L, q, .1), .1, .12, W) for q in np.linspace(-hw, hw, 9)]; [k.beam(F(u, -hw, -.3), F(u, hw, -.3), .3, .35, W) for u in np.linspace(.5, L-.5, 7)]
    for u in np.linspace(.5, L-.5, 7): k.beam(f(u, h, hw-.4), F(u, hw-.4, -.3), .3, .3, W); k.beam(f(u, h, -hw+.4), F(u, -hw+.4, -.3), .3, .3, W)


# ---------------------------------------------------------------- the round hotel in Szilágyi Erzsébet fasor, 1967: in 2026 five storeys of the shell on their stem, a crane beside them
def roundhotel(k):
    if ROUND not in k.at: return
    P, r = k.one(ROUND); k.blank(r); x, z = RCENTRE; W, D = (.90, .89, .86), (.20, .19, .18); Q = k.at.get(SITE, []); [k.blank(q) for _, q in Q]; y = max(q['y']+q['h'] for _, q in Q) if Q else r['y']+4; top = r['y']+r['h']; k.walls(P, r['y'], top, CONCRETE, .04); n = 40
    for P, q in Q: k.walls(P, q['y'], q['y']+q['h'], (.60, .59, .56), .03); k.slab(P.buffer(.1).difference(P.buffer(-.3)), q['y']+q['h'], q['y']+q['h']+1., (.66, .62, .52))
    k.turned(x, z, y, [(5.5, 0), (6.2, 1.2), (9.6, 2.6), (13.4, 3.8), (13.4, 4.1)], (.50, .48, .45), n); y += 4.1; hs = min((top-1.-y)/5, 3.05)
    for j in range(5):
        v = y+j*hs; k.turned(x, z, v, [(13.3, -.05), (14.15, 0), (14.3, .3), (14.3, 1.1), (14.05, 1.2), (12.2, 1.2)], W, n); k.turned(x, z, v+1.2, [(12.2, 0), (12.2, hs-1.2), (14.2, hs-1.2)], D, n)
        for a in range(24): s = around(x, z, a*math.pi/12, 13.4, v+1.2); k.box(s, -.12, .12, 0, hs-1.2, -1.3, 0, (.56, .54, .51), True)
    k.turned(x, z, y+5*hs, [(14.2, 0), (14.2, .35), (0, .35)], (.62, .60, .56), n); rng = np.random.default_rng(3)
    for a in np.arange(0, 2*math.pi, .4): k.beam((x+13.8*math.cos(a), y+5*hs+.3, z+13.8*math.sin(a)), (x+13.8*math.cos(a), y+5*hs+1.4, z+13.8*math.sin(a)), .06, .06, IRON)
    crane(k, -3127.4, -1395.4, k.ground(-3127.4, -1395.4)+4.4, 56., math.radians(205), 46., (.74, .73, .70), (.62, .20, .18))
def crane(k, x, z, y, H, a, R, col, red):      # a tower crane: open mast, long arm, counterweight, two ties
    w = .8; c = [(x+w*i, z+w*j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [k.beam((p[0], y, p[1]), (p[0], y+H, p[1]), .16, .16, col) for p in c]
    for j in range(int(H/2)): v = y+j*2; [k.beam((p[0], v+(0 if (i+j) % 2 else 2), p[1]), (q[0], v+(2 if (i+j) % 2 else 0), q[1]), .08, .08, col) for i, (p, q) in enumerate(zip(c, c[1:]+c[:1]))]
    d = (math.cos(a), math.sin(a)); f = Front((x, z), d, 0, y+H, (d[1], -d[0])); n = int(R/2)
    for u0, u1 in ((-13., 0), (0, R)): [k.beam(f(u0, 0, e), f(u1, 0, e), .14, .14, red if u1 > 0 else col) for e in (-.6, .6)]
    k.beam(f(0, 1.2, 0), f(R, .9, 0), .14, .14, red)
    for j in range(n): u = j*R/n; [k.beam(f(u, 0, e), f(u+R/n/2, 1.1, 0), .07, .07, red if j % 4 < 2 else col) or k.beam(f(u+R/n/2, 1.1, 0), f(u+R/n, 0, e), .07, .07, red if j % 4 < 2 else col) for e in (-.6, .6)]
    k.box(f, -1.1, 1.1, -1.2, 2., -1., 1., (.70, .68, .62), True); [k.beam(f(u, 0, 0), f(0, 7., 0), .2, .2, col) for u in (-1., 1.)]; k.beam(f(0, 7, 0), f(R*.62, 1.1, 0), .07, .07, IRON); k.beam(f(0, 7, 0), f(-12, .1, 0), .07, .07, IRON); k.box(f, -12.8, -10., -2.6, .1, -.7, .7, (.50, .49, .47), True); k.beam(f(R*.55, 0, 0), f(R*.55, -18, 0), .05, .05, IRON); k.box(f, R*.55-.3, R*.55+.3, -18.9, -18, -.2, .2, red, True)


# ---------------------------------------------------------------- Kaán Károly lookout on Nagy-Hárs-hegy: four decks of dark boards on posts over an old stone foot
def kaan(k):
    if KAAN not in k.at: return
    P, r = k.one(KAAN); k.blank(r); y, h = r['y'], r['h']; c = P.centroid; q = np.array(P.minimum_rotated_rectangle.exterior.coords); d = (q[1]-q[0])/np.hypot(*(q[1]-q[0])); f = Front((c.x, c.y), d, 0, y, (d[1], -d[0])); D, B, S = (.23, .17, .13), (.30, .23, .18), (.54, .50, .43); w = 2.45
    k.walls(P, y, y+h, S, .04)
    for s in k.faces(f, 0, 0, 0, 3.3):
        for m in (-1, 1): [k.box(s, *sorted((m*3.7, m*(2.3-j*.2))), j*1.3-.6, (j+1)*1.3-.6, -1., .95-j*.3, tuple(np.array(S)*(1-.06*(j % 2))), True) for j in range(3)]
        for a, b in ((-1, 0), (.4, 1.4), (1.9, 2.6)): k.box(s, a, b, h-.4, h+.5+.3*a, -.7, .05, S, True)
    for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)): k.box(f, a*w-.17, a*w+.17, h-1., 16.2, b*w-.17, b*w+.17, D, True)
    for v in (5.2, 7.9, 10.6, 13.3):
        k.slab(Polygon([f(a*(w+.35), 0, b*(w+.35))[::2] for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1))]), y+v-.16, y+v, B)
        for s in k.faces(f, 0, v, 0, w+.35): [k.box(s, u, u+.27, -.35, 1.15, 0, .07, tuple(np.array(D)*(1+.12*(j % 3)))) for j, u in enumerate(np.arange(-w-.35, w+.3, .3))]; k.box(s, -w-.42, w+.42, 1.1, 1.24, -.1, .14, B)
        for j in range(9): k.box(f, -1.7+j*.38, -1.7+(j+1)*.38, v-2.7+j*.3, v-2.55+j*.3, -.5, .5, B, True)
    k.frustum(f, (-w-1.1, w+1.1, -w-1.1, w+1.1), (-.1, .1, -.1, .1), 16.1, 17.7, (.26, .20, .16), (.26, .20, .16)); k.slab(Polygon([f(a*(w+1.1), 0, b*(w+1.1))[::2] for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1))]), y+15.95, y+16.1, D)

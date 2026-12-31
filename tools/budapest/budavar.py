"""District I with Tabán and Víziváros: the market hall on Batthyány tér, Ybl's kiosk and the Castle Garden Bazaar, the tower of St Mary Magdalene, Gül Baba's tomb, the Postal Palace,
Hotel Clark, the French Institute, the former Ministry of Finance on Szentháromság tér, the Turkish baths Rác, Király and Veli Bej. All of it lies in the core.
Mapped: the outlines and the tower's 50 m. From free photographs, only looked at: the forms and colours. Guessed: every other height, how the outlines are divided, the sides that no photograph shows,
where the domes of Király and Rác Baths stand (no free photograph from above was found)."""
import math
import numpy as np, shapely
from shapely.geometry import Point, Polygon
from shapely.geometry.polygon import orient
from kit import Front, Kit, GLASS, DARK, PALE, STONE, WHITE, COPPER, GOLD, IRON
from outerpest import area, biggest, disc, frame, steps
MARKET, KIOSK, TOWER, STUMP, TOMB, COURT = 50880840, 250256587, 258354256, 1554003553, 37126204, 165809
NORTH, STAIR, RAMP, NICHE, SOUTH = 429676478, 429676480, 375466379, 250256594, 375466378      # the Castle Garden Bazaar from north to south
POST, ROUND, WINGS, CLARK, FRENCH, VELI, KIRALY, PALACE, RAC, GUARD = 2891166, 532777781, 7654318, 293068529, 250065234, 37126186, 481583655, 5639456, 3363212, 6392859
PLAIN = {MARKET, KIOSK, TOWER, STUMP, TOMB, COURT, NORTH, STAIR, RAMP, NICHE, SOUTH, POST, ROUND, WINGS, CLARK, FRENCH, VELI, KIRALY, PALACE, RAC, GUARD}      # monuments.py leaves the fronts of these alone
FRONT = {MARKET: ((-1275.6, -978.), (-1279., -933.4)), KIOSK: ((-867.9, 397.7), (-858.4, 393.2)), TOWER: ((-1970.3, -707.7), (-1957.1, -696.9)),
         NORTH: ((-971.6, 170.6), (-950.3, 215.3)), STAIR: ((-950.3, 215.3), (-942.1, 238.1)), RAMP: ((-945.4, 239.1), (-911.1, 332.6)), NICHE: ((-911.1, 332.6), (-902.3, 356.2)), SOUTH: ((-903.3, 356.5), (-889.7, 403.6)),
         PALACE: ((-1622.8, -498.5), (-1639.5, -481.8)), RAC: ((-868.4, 754.8), (-852.2, 749.1))}
LINE = [FRONT[NORTH][0], FRONT[NORTH][1], FRONT[STAIR][1], FRONT[RAMP][1], FRONT[NICHE][1], FRONT[SOUTH][1]]; TERRACE, STREET = 18.9, 10.4      # the bazaar's front; heights of the garden behind it and of the pavement before it
YELLOW, RED, LIME, ZINC, SLATE = (.70, .59, .38), (.56, .30, .22), (.80, .77, .69), (.44, .48, .47), (.20, .22, .24)
RUBBLE, PATCH, LEAD, SHELL = (.66, .60, .51), (.55, .34, .26), (.27, .29, .31), (.78, .74, .66)


def pieces(g, least=8.): return [q for q in (orient(q, 1) for q in shapely.get_parts(g) if q.geom_type == 'Polygon') if q.area > least]


# ---------------------------------------------------------------- on the map
def prepare(final):
    out = []
    for it in final:
        i, t, P = it['id'], it['t'], it['g']; bare = {k: v for k, v in t.items() if k not in ('building:levels', 'height', 'roof:height', 'roof:shape')}
        put = lambda g, **q: [out.append({**it, 'part': True, 'g': s, 't': {**bare, **{k.replace('_', ':') if k != 'start_date' else k: str(v) for k, v in q.items()}}}) for s in pieces(g)]
        f = frame(*FRONT[TOWER if i == STUMP else i]) if i in FRONT or i == STUMP else None
        if i == MARKET: put(P, height=9.4, roof_shape='flat', building='retail', building_levels=2, building_colour='#b39761', building_material='brick', roof_colour='#7c8280')
        elif i == TOWER: put(P.buffer(-1.1, join_style='mitre'), height=43., roof_shape='flat', building_colour='#a89a83', roof_colour='#6f9a85')
        elif i == STUMP: put(area(f, 4.9, 15.5, -9.9, .3).difference(TOWER_AT.buffer(.05)), height=19., roof_shape='flat', building_colour='#a89a83', roof_colour='#8f8473')
        elif i in (NORTH, STAIR, RAMP, NICHE, SOUTH, KIOSK): continue      # the bazaar and the kiosk: tools/blender/varkert.py, felix.py
        elif i == POST and not it['part']: put(P, height=27., roof_shape='flat', building='office', building_levels=7, building_colour='#d3c8b8', roof_colour='#6d6a66')
        elif i in (POST, ROUND, WINGS): continue
        elif i == CLARK: put(P, height=24.6, roof_shape='flat', building_colour='#5e4b46', roof_colour='#807c78'); put(biggest(P.buffer(-2.)), height=28., roof_shape='flat', building_colour='#5f7f90', roof_colour='#77787a')
        elif i == FRENCH: put(P, height=24.6, roof_height=4.6, roof_shape='hipped', building_colour='#75877f', roof_colour='#4b5350')
        elif i == PALACE: out.append({**it, 'g': biggest(P.difference(area(f, 4.72, f.L-4.72, -2.62, 2))), 't': {**bare, 'height': '25.4', 'roof:height': '7.4', 'roof:shape': 'hipped', 'building:colour': '#dbd4c1', 'roof:colour': '#69302b'}})
        elif i == GUARD: put(P, height=16.4, roof_shape='flat', building_colour='#cbb27e', roof_colour='#7f8785')
        elif i == RAC:
            cube, glass = P.intersection(area(f, -.3, 17.3, -8.9, .6)), P.intersection(area(f, 17.3, 70, -70, 12)); put(cube, height=12.6, roof_shape='flat', building_colour='#dcd8cb', roof_colour='#9b9c98'); put(glass.difference(cube), height=8.6, roof_shape='flat', building_colour='#d3d1c8', roof_colour='#8d8f8e')
            put(P.difference(shapely.union_all([cube, glass]).buffer(.05)), height=8., roof_shape='flat', building_colour='#d6d0bf', roof_colour='#8d8f8a')
        elif i == VELI: put(P, height=6.2, roof_shape='flat', building_colour='#a4957d', roof_colour='#56625c')
        elif i == KIRALY: put(P, height=5.4, roof_shape='flat', building_colour='#c8ad76', roof_colour='#7b776c')
        elif i in (TOMB, COURT): pass      # replaced by the model in landmarks.py
        else: out.append(it)
    final[:] = out
TOWER_AT = Polygon([(-1963.54, -702.89), (-1960.29, -699.89), (-1960.14, -696.19), (-1963.38, -692.7), (-1967.07, -692.55), (-1970.32, -695.56), (-1970.46, -699.24), (-1967.23, -702.75)])


def level(hgt, xs, zs):
    """the steep terrace behind the bazaar is smoothed into a slope in the elevation data: bring its foot down to the level of the street in front. Called by build_data.py"""
    from shapely.geometry import LineString
    l = LineString(LINE); out = hgt.copy(); X, Z = np.meshgrid(xs, zs)
    for j, i in np.argwhere(shapely.dwithin(l, shapely.points(X, Z), 75.)):
        p = np.array((xs[i], zs[j])); s = l.project(Point(p)); a, b = (np.array(l.interpolate(min(max(s+q, 0), l.length)).coords[0]) for q in (-8, 8)); d = (b-a)/np.hypot(*(b-a)); q = np.array(l.interpolate(s).coords[0]); e = float((p-q) @ np.array((d[1], -d[0])))
        o = abs(float((p-q) @ d)); w = max(0., 1-o/22); y = float(hgt[j, i]); top = STREET+.06*o      # past the two ends the street climbs by 6 % at most until it meets the data
        w *= min(1., max(0., (10-e)/10)); out[j, i] = min(y, top+(3 if e <= -11.5 else 0)) if y > STREET and -19 < e < 24 else STREET*w+y*(1-w) if -11.5 < e < 10 else y      # up to 3 m higher where the terrace and its lawn hide it; higher points would show through the ramps
    return out
def clear(g): return shapely.union_all([Polygon([*LINE, (-900, 408), (-925, 355), (-975, 240), (-990, 175)]).buffer(4), area(frame(*FRONT[KIOSK]), -5, 16, -37, 7), area(frame(*FRONT[MARKET]), 14, 30, 0, 12)])
def build(g):
    k = Kit(g); n0 = len(k.sink.v)
    for part in (market, magdalene, bazaar, post, clark, french, baths, palace, racz): part(k)
    print('Buda: tris', (len(k.sink.v)-n0)//3)
def skin(k, P, r, col): k.walls(P, r['y']-.5, r['y']+r['h']-.03, col, .02)      # the baker gives some kinds of houses walls of its own colour
def stripes(k, f, u0, u1, y0, y1, e, step=1.15, h=.38, col=RED): [k.panel(f, u0, u1, y, min(y+h, y1), e, col) for y in np.arange(y0, y1-.1, step)]


# ---------------------------------------------------------------- the market hall: yellow brick with red bands, a high nave with a great arched window between two wings
def market(k):
    P, r = k.one(MARKET)
    if P is not None: k.blank(r)      # fronts, nave and roofs are in tools/blender/halls.py


# ---------------------------------------------------------------- St Mary Magdalene: all that is left of the church. A battered square foot, eight sides above it, a flat copper hat
def magdalene(k):
    P, r = k.one(TOWER)
    if P is None: return
    for i in (TOWER, STUMP): [k.blank(q) for _, q in k.at.get(i, [])]
    y = r['y']; f = frame(*FRONT[TOWER], y); M, E = 10.2, -4.6; G = -.6; c = f(M, 0, E); rng = np.random.default_rng(43)
    k.frustum(f, (4.4, 16., -10.4, .8), (4.9, 15.5, -9.9, .3), G, 2.2, RUBBLE); k.frustum(f, (4.7, 15.7, -10.1, .5), (5.1, 15.3, -9.7, .1), 2.2, 19.2, RUBBLE); k.frustum(f, (5.1, 15.3, -9.7, .1), (5.5, 14.9, -9.3, -.3), 19.2, 20.6, STONE)      # foot
    k.frustum(f, (5.5, 14.9, -9.3, -.3), (5.6, 14.8, -9.2, -.4), 20.6, 28.6, RUBBLE); k.frustum(f, (5.6, 14.8, -9.2, -.4), (7.6, 12.8, -7.2, -2.4), 28.6, 31.4, STONE)
    for m in (-1, 1):      # stepped buttresses at the corners
        for e in (.4, -9.9):
            u, d = M+m*5.1, 1 if e > 0 else -1; k.box(f, u-.9, u+.9, G, 13., e-.6*d if d > 0 else e-1.3, e+1.3 if d > 0 else e+.6, RUBBLE, True); k.box(f, u-.75, u+.75, 13., 21., e-.6*d if d > 0 else e-.7, e+.7 if d > 0 else e+.6, RUBBLE, True); k.box(f, u-.55, u+.55, 21., 27., e-1.2 if d > 0 else e, e if d > 0 else e+1.2, RUBBLE, True)
            for v, a, b in ((13., 1.3, .7), (21., .7, 0)): k.quad(f(u-.9, v, e+a*d), f(u+.9, v, e+a*d), f(u+.75, v+1., e+b*d), f(u-.75, v+1., e+b*d), STONE)
    n = 8; R = 5.35; rot = math.atan2(f.d[1], f.d[0])+math.pi/8; k.turned(c[0], c[2], y, [(R, 28.), (R, 36.2), (R+.25, 36.3), (R+.25, 36.7), (R, 36.8), (R, 42.9), (R+.5, 43.2), (R+.6, 43.9)], RUBBLE, n, rot)
    k.turned(c[0], c[2], y+43.9, [(R+.75, 0), (R+.3, .5), (R*.86, 1.3), (R*.62, 2.4), (R*.36, 3.1), (.75, 3.4), (.75, 4.1), (1., 4.2), (.4, 4.7), (0, 5.1)], COPPER, n, rot); k.spike(c[0], c[2], y+48.8, 1.6, IRON, .12)
    for j in range(n):
        q = rot+(j+.5)*math.pi/4; o = np.array((math.cos(q), math.sin(q))); d = np.array((-o[1], o[0])); w = Front(np.array((c[0], c[2]))+o*R*math.cos(math.pi/8), d, 0, y, o)
        for v, h in ((32., 2.9), (37.6, 4.1)): k.arch(w, 0, v, 1.15, h, (.12, .12, .12), STONE, .3, pointed=True, bars=1)
        for _ in range(5): a, v = rng.uniform(-1.6, .6), rng.uniform(31.5, 42); k.panel(w, a, a+rng.uniform(.5, 1.2), v, min(v+rng.uniform(.6, 1.6), 42.8), .02, PATCH)
    for j, w in enumerate((f, *(Front(f(*a)[::2], b, 0, y, o) for a, b, o in (((15.4, 0, 0), -f.o, f.d), ((4.9, 0, 0), -f.o, -f.d), ((0, 0, -9.9), f.d, -f.o))))):
        u = M if j in (0, 3) else 4.7; e = .55 if j == 0 else .35 if j < 3 else .3
        if j == 0: k.arch(w, u, .1, 2.9, 7., DARK, STONE, .55, e=e+.02, pointed=True, sill=False); k.panel(w, u-1.3, u+1.3, .2, 3., e+.06, GLASS); k.arch(w, u, 9., 2.7, 8.2, GLASS, STONE, .45, e=e, pointed=True, bars=2); [k.turned(*w(u, 0, e+.3)[::2], y+10+v*.9, [(.05, .5), (.16, .35), (.28, 0)], (.35, .30, .20), 8) for v in range(6)]
        k.arch(w, u, 21.6, 1.7, 5.8, GLASS if j == 0 else (.12, .12, .12), STONE, .35, e=-.1 if j in (0, 3) else -.25, pointed=True, bars=1)
        for _ in range(16): a, v = u+rng.uniform(-4.4, 3.4), rng.uniform(1.5, 17.5); (abs(a+.6-u) > 2.1 or v > 18) and k.panel(w, a, a+rng.uniform(.6, 1.7), v, v+rng.uniform(.4, 1.5), e-.2+(v < 2.2)*.3, PATCH if rng.random() < .45 else tuple(q*rng.uniform(.86, 1.12) for q in RUBBLE))
    top = [(20.8, 5.2), (19.2, 6.4), (17.6, 8.6), (16.4, 10.8), (15.4, 11.6)]      # the broken west wall beside it, and a plastered lean-to on the other side
    for (a, p), (b, q) in zip(top, top[1:]):
        for e in (-1.2, -2.9): k.quad(f(a, G, e), f(b, G, e), f(b, q, e), f(a, p, e), RUBBLE)
        k.quad(f(a, p, -1.2), f(b, q, -1.2), f(b, q, -2.9), f(a, p, -2.9), STONE)
    k.quad(f(20.8, G, -1.2), f(20.8, G, -2.9), f(20.8, 5.2, -2.9), f(20.8, 5.2, -1.2), RUBBLE); k.arch(k.moved(f, -1.2), 17.8, .4, 1.6, 4., (.45, .41, .35), STONE, .3, pointed=True)
    WALL = (.80, .70, .46); C = [(-1.1, 6.4), (4.95, 10.6)]
    for e in (0, -8.4): k.quad(f(C[0][0], G, e), f(C[1][0], G, e), f(C[1][0], C[1][1], e), f(C[0][0], C[0][1], e), WALL)
    k.quad(f(-1.1, G, 0), f(-1.1, G, -8.4), f(-1.1, 6.4, -8.4), f(-1.1, 6.4, 0), WALL); k.quad(f(-1.5, 6.2, .4), f(-1.5, 6.2, -8.8), f(4.95, 10.7, -8.8), f(4.95, 10.7, .4), (.45, .27, .20)); w = Front(f(-1.1, 0, 0)[::2], -f.o, 8.4, y, -f.d); [k.window(w, u, 1.6, 1., 1.7, trim=WHITE) for u in (2.4, 6.)]
    k.box(f, 5.2, 14.3, G, 5.8, -14.8, -9.6, RUBBLE, True); k.saddle(f, 4.9, 14.6, -15.1, -9.6, 5.8, 3.4, (.45, .27, .20), 'e', RUBBLE); w = Front(f(0, 0, -14.8)[::2], f.d, 0, y, -f.o); k.arch(w, 9.75, .2, 2., 3.8, DARK, STONE, .4, pointed=True, sill=False)


# ---------------------------------------------------------------- the Castle Garden Bazaar: arcades with shops, ramps up to the garden's terrace, a pergola, a gloriette with two green domes
CREAM, STRAW, ONION, INK, ROOFT = (.83, .80, .71), (.76, .68, .47), (.36, .56, .49), (.14, .15, .34), (.55, .30, .22)
def rail(k, f, a, b, e, h=1., col=LIME):      # a balustrade that climbs from a = (u, y) to b
    n = max(int(abs(b[0]-a[0])/.55), 1); y = lambda u: a[1]+(b[1]-a[1])*(u-a[0])/(b[0]-a[0])
    for v, t in ((h-.1, .3), (.1, .26)): k.beam(f(a[0], a[1]+v, e), f(b[0], b[1]+v, e), t, .2, col)
    for i in range(n+1): u = a[0]+(b[0]-a[0])*i/n; w = .24 if i % 9 == 0 or i == n else .07; k.box(f, u-w, u+w, y(u), y(u)+h-.1+(.25 if w > .2 else 0), e-w*.6, e+w*.6, col, True)
def urn(k, f, u, y, e, s=1., col=LIME): p = f(u, y, e); k.turned(p[0], p[2], p[1], [(.18*s, 0), (.10*s, .18*s), (.34*s, .5*s), (.38*s, .8*s), (.22*s, .9*s), (.3*s, 1.*s), (0, 1.1*s)], col, 8)
def bazaar(k):      # the bazaar itself is modelled in tools/blender/varkert.py; here the lawn behind it and the guard's house
    def front(i): f = frame(*FRONT[i]); p = f(f.L/2, 0, .8); f.y = k.ground(p[0], p[2]); return f, TERRACE-f.y
    for i, e in ((NORTH, -9.6), (STAIR, -13.), (RAMP, -13.), (NICHE, -8.6), (SOUTH, -8.2)):      # lawn from the terrace back to the slope
        f, H = front(i); U = np.linspace(-.6, f.L+.6, max(int(f.L/6), 2)); low = lambda u, e: min(k.ground(*f(u, 0, e)[::2]), TERRACE)-f.y+.04
        for a, b in zip(U, U[1:]): k.quad(f(a, H-.12, e+.3), f(b, H-.12, e+.3), f(b, low(b, -29), -29), f(a, low(a, -29), -29), (.23, .33, .12))
    P, q = k.one(GUARD)
    if P is not None:
        k.blank(q); skin(k, P, q, (.78, .69, .49)); y, h = q['y']+q['h']-12.6, 12.6; k.cornice(P, y+h-.6, .6, .55, LIME); [k.balustrade(s, .2, s.L-.2, h, -.1, .9, LIME) for s in k.sides(P, y, 3.)]
        for s in k.sides(Polygon(P.exterior), y, 3.):
            n = max(round(s.L/3.6), 1); w = s.L/n; k.box(s, 0, s.L, 6.6, 7., 0, .25, LIME); k.box(s, 0, s.L, -4.5, 1.4, 0, .2, STONE); [k.box(s, u-.4, u+.4, 1.4, h-.6, 0, .2, LIME) for u in (.4, s.L-.4)]
            for j in range(n): k.arch(s, (j+.5)*w, 2.1, 1.6, 3.6, GLASS, LIME, .32, bars=1); k.window(s, (j+.5)*w, 7.9, 1.4, 2.5, trim=LIME, hood=True)


# ---------------------------------------------------------------- the Postal Palace: brick with white scratched ornament, battlements, a round tower at the corner
def post(k):
    P, r = k.one(POST)
    if P is None: return
    k.blank(r); y, h = r['y'], r['h']; BRK, CHALK = (.55, .39, .32), (.86, .82, .74); MIX = (.72, .57, .50); hole = P.interiors[0] if P.interiors else None
    for s in k.sides(Polygon(P.exterior), y, 9., .8):
        n = max(round(s.L/3.7), 1); w = s.L/n; big = max(n//3, 3); FH = 3.75
        for v in (4.4, 23.4): k.box(s, 0, s.L, v, v+.45, 0, .3, CHALK); [k.panel(s, u, u+.35, v-.75, v-.15, .05, CHALK) for u in np.arange(.2, s.L-.4, .7)]
        k.box(s, 0, s.L, 0, 1.1, 0, .25, STONE)
        for j in range(n):
            u = (j+.5)*w; wide = (j % big) == big//2
            k.arch(s, u, 1.4, w*.55, 2.6, GLASS, CHALK, .25, bars=1); k.arch(s, u, 24.3, w*.40, 2.3, GLASS, CHALK, .34, bars=1)
            for q in range(5): k.window(s, u, 5.5+q*FH*.96, w*(.62 if wide else .44), 2.1, trim=CHALK, t=.26); k.panel(s, u-w*.3, u+w*.3, 7.95+q*FH*.96, 8.6+q*FH*.96, .05, MIX) if q < 4 else None
            k.panel(s, u-w*.27, u+w*.27, 7.95, 8.6, .07, CHALK)
        for j in range(n+1):
            u = min(max(j*w, .35), s.L-.35); k.box(s, u-.24, u+.24, 4.8, h, 0, .28, BRK); [k.panel(s, u-.17, u+.17, v, v+.34, .3, CHALK) for v in np.arange(5.4, h-1, .95)]
            up = 2.6 if j % big in (0, big-1) else 1.5; k.box(s, u-.38, u+.38, h-.2, h+up, -.4, .34, BRK, True); k.box(s, u-.5, u+.5, 23.9, h-.1, 0, .22, BRK); k.box(s, u-.46, u+.46, h+up, h+up+.35, -.5, .42, CHALK, True); q = s(u, h+up+.35, -.03); k.turned(q[0], q[2], q[1], [(.3, 0), (.12, .7), (0, .9)], CHALK, 6)
        for j in range(n):      # battlements, higher in steps over every third part
            m = j % big; up = 1.9-abs(m-(big-1)/2)*.35 if big > 2 else 1.
            k.box(s, j*w+.3, (j+1)*w-.3, h-.2, h+max(up, .8), -.35, .15, BRK, True); k.box(s, j*w+.25, (j+1)*w-.25, h+max(up, .8), h+max(up, .8)+.22, -.42, .22, CHALK, True); k.arch(s, (j+.5)*w, h+.1, .8, max(up, .8)-.3, CHALK, CHALK, 0, e=.18)
    c, R = (-2316.2, -976.7), 4.1; k.turned(c[0], c[1], y-3, [(R, 0), (R, h+3.2)], BRK, 24)
    k.turned(c[0], c[1], y+h, [(R+.1, 0), (R+.1, 2.6)], CHALK, 24); k.turned(c[0], c[1], y+h+2.6, [(R+.35, 0), (R+.35, .4), (R, .5), (R, 4.2), (R+.3, 4.5), (R+.9, 5.4), (R+.9, 6.7), (R+.4, 6.7), (R+.4, 5.6), (0, 5.6)], CHALK, 24); k.turned(c[0], c[1], y+h+3.2, [(R+.03, 0), (R+.03, 3.3)], BRK, 24)
    for a in np.arange(12)*math.pi/6:
        o = np.array((math.cos(a), math.sin(a))); w = Front(np.array(c)+o*(R*.99), (-o[1], o[0]), 0, y, o)
        for q in range(5): (a > 3.4 or a < 1.2) and (k.window(w, 0, 5.5+q*3.6, 1.05, 2., trim=CHALK, t=.26, e=.1), k.panel(w, -.6, .6, 7.8+q*3.6, 8.7+q*3.6, .1, CHALK))
        [k.panel(w, m, m+.4, h+.3+(j % 2)*.9, h+1.+(j % 2)*.9, .16, BRK) for j, m in enumerate((-1., -.35, .3))]; k.arch(w, 0, h+3.4, 1.15, 2.7, GLASS, CHALK, .25, e=.1, bars=1); k.arch(w, 0, h+7.1, 1.5, 1., BRK, CHALK, 0, e=.95); k.panel(w, -1., 1., h+9.25, h+9.4, .97, BRK); k.box(w, -.62, .62, h+9.2, h+10.4, .35, .92, CHALK, True)
    k.spike(c[0], c[1], y+h+8.2, 6.4, IRON, .35)


# ---------------------------------------------------------------- Hotel Clark: a bent grid of brown concrete, a glass storey and a floating roof on top
def clark(k):
    Q = sorted(k.at.get(CLARK, []), key=lambda q: -q[0].area)
    if not Q: return
    [k.blank(r) for _, r in Q]; P, r = Q[0]; y, h = r['y'], r['h']; UMBER, PANE = (.40, .32, .30), (.42, .55, .62); top = y+h
    for s in k.sides(P, y, 3., .02):
        if s.o @ (-1, 0) > .5: continue
        n = max(round(s.L/3.1), 1); w = s.L/n
        for j in range(n):
            u = (j+.5)*w; k.panel(s, u-w*.38, u+w*.38, .3, 4.6, .05, GLASS)
            for q in range(6): v = 5.5+q*3.2; k.panel(s, u-w*.36, u+w*.36, v, v+2.5, .05, PANE if (j+q) % 4 else (.62, .66, .66)); k.panel(s, u-.04, u+.04, v, v+2.5, .07, IRON)
        for j in range(n+1): k.box(s, j*w-.22, j*w+.22, 0, h, 0, .42, UMBER)
        for q in range(7): k.box(s, 0, s.L, 4.75+q*3.2, 5.2+q*3.2, 0, .34, UMBER)
        k.panel(s, 0, s.L, h, h+1., -.15, (.60, .70, .74))
    if len(Q) > 1:
        g = Q[1][0]
        for s in k.sides(g, top, 2., .02): n = max(round(s.L/1.6), 1); [k.box(s, j*s.L/n-.05, j*s.L/n+.05, 0, 3.4, 0, .1, IRON) for j in range(n+1)]
    k.slab(biggest(P.buffer(-.6)), top+3.9, top+4.15, (.52, .54, .55)); [k.beam((x, top+.2, z), (x, top+3.9, z), .16, .16, (.45, .46, .47)) for x, z in shapely.segmentize(P.buffer(-1.1).exterior, 6.).coords]


# ---------------------------------------------------------------- the French Institute: green stone, square holes in a row under the roof, a metal shell bulging over the corner
def french(k):
    P, r = k.one(FRENCH)
    if P is None: return
    k.blank(r); skin(k, P, r, (.42, .50, .47)); y, h = r['y'], r['h']; SLAB, TIN, CLARET = (.40, .48, .45), (.62, .65, .66), (.52, .16, .20); k.cornice(P, y+h-.25, .3, .25, SLAB)
    for s in k.sides(P, y, 5.):
        n = max(round(s.L/3.6), 1); w = s.L/n; [k.panel(s, 0, s.L, v, v+.05, .03, (.33, .40, .37)) for v in np.arange(1.6, h-1, 1.6)]
        for j in range(n):
            u = (j+.5)*w; k.panel(s, u-w*.32, u+w*.32, h-3.2, h-.9, .04, GLASS); k.panel(s, u-w*.40, u+w*.40, h-6.3, h-4., .04, (.45, .55, .60)); k.box(s, u-w*.40, u+w*.40, h-6.5, h-6.3, 0, .2, WHITE); k.panel(s, u-.4, u+.4, h-9.2, h-8.4, .04, GLASS)
            if j % 3 == 1: k.panel(s, u-w*.44, u+w*.44, 3.8, h-10.4, .04, GLASS); [k.panel(s, u-w*.44, u+w*.44, v, v+.1, .06, WHITE) for v in np.arange(5., h-10.4, 1.4)]
        k.panel(s, s.L*.1, s.L*.9, .3, 3.2, .05, GLASS)
    c, R = (-1135.2, -409.6), 6.2; k.turned(c[0], c[1], y+6.4, [(R*.9, 0), (R, 0), (R, 7.2), (R*.9, 7.2)], TIN, 28); k.turned(c[0], c[1], y+.2, [(R*.86, 0), (R*.86, 6.2)], GLASS, 28)
    for a in np.arange(28)*math.pi/14: k.beam((c[0]+R*.875*math.cos(a), y+.2, c[1]+R*.875*math.sin(a)), (c[0]+R*.875*math.cos(a), y+6.4, c[1]+R*.875*math.sin(a)), .12, .12, CLARET)
    for v in np.arange(.9, 7.2, .9): k.turned(c[0], c[1], y+6.4+v, [(R+.02, 0), (R+.02, .05)], (.45, .48, .49), 28)
    f = k.side(P, (0, 1), y); q = [f(f.L*.42, 5.2, 0), f(f.L*.66, 5.2, 0), f(f.L*.62, 5.6, 7.), f(f.L*.46, 5.6, 7.)]; k.quad(*q, CLARET); k.quad(*[(a[0], a[1]+.35, a[2]) for a in q], CLARET); [k.beam(a, b, .2, .5, CLARET) for a, b in zip(q, q[1:]+q[:1])]; [k.beam((a[0], f.y, a[2]), a, .14, .14, TIN) for a in q[2:]]


# ---------------------------------------------------------------- two Turkish baths: domes sheathed in copper over walls of rubble
def turkish(k, x, z, y, R, h, sides, drum, col):
    rot = math.pi/8; k.turned(x, z, y-.3, [(R*1.12, 0), (R*1.12, drum+.3), (R*1.2, drum+.3), (R*1.2, drum+.5)], RUBBLE, sides, rot); prof = [(R*1.2, 0), (R*1.02, .18), (R*.95, h*.35), (R*.80, h*.62), (R*.56, h*.84), (R*.28, h*.97), (0, h)]; k.turned(x, z, y+drum+.5, prof, col, 24)
    for a in np.arange(24)*math.pi/12: q = [(x+p*1.006*math.cos(a), y+drum+.52+v, z+p*1.006*math.sin(a)) for p, v in prof[:-1]]; [k.beam(m, o, .07, .07, tuple(v*1.25 for v in col)) for m, o in zip(q, q[1:])]
    for t, m in ((.80, 8), (.45, 6)):
        for a in np.arange(m)*2*math.pi/m+.2: v = float(np.interp(t, [p/R for p, _ in prof[::-1]], [v for _, v in prof[::-1]])); k.turned(x+t*R*math.cos(a), z+t*R*math.sin(a), y+drum+.5+v, [(.2, -.1), (.2, .12), (0, .28)], (.62, .74, .72), 6)      # glass bulbs that let the light in
    k.spike(x, z, y+drum+.5+h, 1.1, GOLD, .12)
def vault(k, f, u, e, w, L, y, h, col, along='e'):      # a half barrel of copper
    T = np.linspace(0, math.pi, 9); at = (lambda t, m: f(u+w/2*math.cos(t), y+h*math.sin(t), e+m*L/2)) if along == 'e' else (lambda t, m: f(u+m*L/2, y+h*math.sin(t), e+w/2*math.cos(t)))
    for a, b in zip(T, T[1:]): k.quad(at(a, -1), at(b, -1), at(b, 1), at(a, 1), col); [k.tri(at(math.pi/2, m)[:1]+(at(0, m)[1],)+at(math.pi/2, m)[2:], at(a, m), at(b, m), RUBBLE) for m in (-1, 1)]
def baths(k):
    P, r = k.one(VELI); PATINA, DULL = (.27, .34, .31), (.30, .37, .34)
    if P is not None:
        k.blank(r); y, h = r['y'], r['h']; f = max(k.sides(P, y, 5.), key=lambda s: s.L); M, D = f.L/2, P.area/f.L; k.cornice(P, y+h-.2, .25, .3, DULL); c = f(M, 0, -D/2); turkish(k, c[0], c[2], y+h, 5., 3.6, 8, 1.3, PATINA)
        for s in (-1, 1):
            for e in (-D*.2, -D*.8): c = f(M+s*f.L*.34, 0, e); turkish(k, c[0], c[2], y+h, 2.5, 1.7, 8, .4, DULL)
            vault(k, f, M+s*f.L*.33, -D/2, 4., 5.6, h+.1, 1.5, PATINA, 'u'); vault(k, f, M, -D/2+s*D*.40, 6.4, 3., h+.1, 1.3, PATINA, 'e')
        rng = np.random.default_rng(5)
        for s in k.sides(P, y, 5.): [k.panel(s, u, u+rng.uniform(.6, 1.8), v, v+rng.uniform(.3, .9), .02, PATCH if rng.random() < .5 else STONE) for u in np.arange(.5, s.L-2, 1.5) for v in (rng.uniform(.5, 5.),)]
    P, r = k.one(KIRALY)
    if P is not None:
        k.blank(r); y, h = r['y'], r['h']; k.cornice(P, y+h-.4, .4, .35, LIME)
        for x, z, R, t, n in ((-1274.7, -1486.2, 4.2, 3.2, 8), (-1280.6, -1477., 2., 1.4, 8), (-1271.3, -1477., 2., 1.4, 8), (-1281.4, -1483.2, 1.7, 1.2, 8)): turkish(k, x, z, y+h, R, t, n, 1.2 if R > 4 else .3, PATINA)
        for s in k.sides(P, y, 5.): n = max(round(s.L/3.6), 1); [k.arch(s, (j+.5)*s.L/n, 1.4, 1.3, 2.4, GLASS, LIME, .22, bars=1) for j in range(n)]


# ---------------------------------------------------------------- the former Ministry of Finance on Szentháromság tér, rebuilt after the plans of 1903: white stone, two openwork spires, a loggia, patterned tiles
ASHLAR, CARVED, SHUTTER, GLAZE = (.87, .85, .78), (.90, .88, .82), (.48, .27, .16), (.42, .19, .17)
def ogee(k, s, u, y, w, h, e=.06, shutters=0., bars=2):      # a pointed window with tracery, a curved hood with a finial, brown shutters below
    k.arch(s, u, y, w, h, GLASS, CARVED, .3, e=e, pointed=True, bars=bars)
    if shutters: k.panel(s, u-w/2+.05, u+w/2-.05, y+.05, y+shutters, e+.05, SHUTTER); [k.box(s, u-w/2, u+w/2, v-.1, v+.1, 0, e+.2, CARVED) for v in (y+shutters, y+shutters*.62)]; [k.box(s, u+q*w/(bars+1)-w/2-.08, u+q*w/(bars+1)-w/2+.08, y, y+shutters, 0, e+.18, CARVED) for q in range(1, bars+1)]
    top = y+h; [k.beam(s(u+m*(w/2+.45), top-w*.5, e+.2), s(u+m*w*.18, top+.35, e+.2), .2, .22, CARVED) for m in (-1, 1)]; [k.beam(s(u+m*w*.18, top+.35, e+.2), s(u, top+1.2, e+.2), .16, .2, CARVED) for m in (-1, 1)]; k.box(s, u-.22, u+.22, top+1.15, top+1.45, 0, e+.35, CARVED); k.box(s, u-.09, u+.09, top+1.2, top+2.1, 0, e+.22, CARVED)
def pinnacle(k, f, u, y, e, h, r=.32): k.squared(f, u, y, e, [(r, 0), (r, h*.5), (r*1.35, h*.52), (r*1.35, h*.58), (r*.8, h*.6), (.05, h*.97), (.14, h*.98), (0, h*1.03)], CARVED)
def tracery(k, f, u0, u1, y, h, e):      # an openwork parapet
    k.box(f, u0, u1, y, y+.2, e-.15, e+.2, CARVED, True); k.box(f, u0, u1, y+h-.2, y+h, e-.15, e+.2, CARVED, True); n = max(round((u1-u0)/.8), 1); w = (u1-u0)/n
    for j in range(n+1): k.box(f, u0+j*w-.07, u0+j*w+.07, y, y+h, e-.1, e+.12, CARVED, True)
    for j in range(n): c = u0+(j+.5)*w; k.beam(f(c-w/2, y+h*.55, e), f(c, y+h-.2, e), .1, .12, CARVED); k.beam(f(c+w/2, y+h*.55, e), f(c, y+h-.2, e), .1, .12, CARVED); k.beam(f(c-w/2, y+h*.5, e), f(c, y+.2, e), .08, .1, CARVED); k.beam(f(c+w/2, y+h*.5, e), f(c, y+.2, e), .08, .1, CARVED)
def palace(k):
    P, r = k.one(PALACE)
    if P is None: return
    f = frame(*FRONT[PALACE]); q = f(f.L/2, 0, 1.5); k.blank(r); y = max(k.ground(q[0], q[2]), r['y']); H = r['y']+r['h']-y; f.y = y; L, C = f.L, f.L/2; rot = math.atan2(f.d[1], f.d[0])+math.pi/8
    k.tiled(r, [(.96, .74, (.74, .66, .48)), (.62, .34, (.26, .38, .32))], 3.4, 3.4, .6, (.26, .38, .32))
    for s in k.sides(Polygon(P.exterior), y, 2.):
        m = np.array(s(s.L/2, 0)[::2])-f.a; u, e = m @ f.d, m @ f.o
        if -.5 < u < L+.5 and -3.5 < e < .5 and (abs(s.o @ f.o) > .9 or s.L < 3.2): continue
        n = max(round(s.L/5.4), 1); w = s.L/n; k.box(s, 0, s.L, 0, 1.5, 0, .28, STONE); k.box(s, 0, s.L, 5.4, 5.7, 0, .22, CARVED); k.box(s, 0, s.L, 13.1, 13.4, 0, .22, CARVED); k.box(s, 0, s.L, H-.6, H, 0, .45, CARVED); tracery(k, s, 0, s.L, H, 1.1, .25)
        for j in range(n):
            u = (j+.5)*w
            if w < 2.6: k.arch(s, u, 6.6, w*.5, 4.6, GLASS, CARVED, .22, pointed=True, bars=1); continue
            [k.arch(s, u+m*.95, 2.1, 1.2, 2.5, GLASS, CARVED, .2, bars=1) for m in (-1, 1)]; ogee(k, s, u, 6.3, min(2.5, w*.55), 5.2, shutters=3.1); [k.window(s, u+m*.92, 14.2, .62, 2.1, trim=CARVED, t=.12) for m in (-1.5, -.5, .5, 1.5)]
            if j % 3 == 1: k.dormer(s, u, H+1.4, -1.9, 1.5, 1.9, (.36, .50, .44), ASHLAR, 2.6)
        for u in (.3, s.L-.3): pinnacle(k, s, u, H+.9, .1, 2.6)
    for hole in P.interiors:
        for q in k.sides(Polygon(hole), y, 3.): s = Front(q.a, q.d, q.L, y, -q.o); n = max(round(s.L/3.8), 1); w = s.L/n; [k.window(s, (j+.5)*w, v, 1.5, 2.3, trim=CARVED, t=.16) for j in range(n) for v in (1.4, 6., 10.2, 14.)]
    T = H+1.5; k.box(f, 0, L, 0, 14.2, -3, .08, ASHLAR); k.box(f, 0, L, 18.6 if T > 18.6 else T, T, -3, .08, ASHLAR, True); A, B = 4.7, L-4.7      # the middle, a little higher than the rest
    for a, b in ((0, A), (B, L)): k.box(f, a, b, 14.2, T, -5., .08, ASHLAR, True)
    k.panel(k.moved(f, -2.6), A, B, 14., T, 0, (.55, .50, .43)); k.quad(f(A, 14.2, .08), f(B, 14.2, .08), f(B, 14.2, -2.6), f(A, 14.2, -2.6), ASHLAR); w = (B-A)/3
    for j in range(3):      # loggia: three times two round arches
        a = A+j*w; k.arcade(f, a+.45, a+w-.45, 2, 14.2, 16.6, T, -.5, .08, .36, ASHLAR, CARVED, True); k.box(f, a, a+.5, 14.2, T, -.5, .08, ASHLAR, True); k.box(f, a+w-.5, a+w, 14.2, T, -.5, .08, ASHLAR, True); c = a+w/2; ogee(k, f, c, 6.7, 3., 5.6, e=.12, shutters=3.3)
        k.arch(f, c, .1, 3.2, 5., DARK, CARVED, .4, e=.12, pointed=True, sill=False)
    for v in (5.9, 13.7): k.box(f, 0, L, v, v+.3, 0, .34, CARVED)
    for a, b, e in ((A-1., B+1., 1.2), (A-.4, B+.4, 1.7), (A+.4, B-.4, 2.)): k.box(f, a, b, 6., 6.35, 0, e, CARVED, True)
    k.quad(f(A-.6, 5.95, .1), f(B+.6, 5.95, .1), f(B-.2, 6.05, 1.9), f(A+.2, 6.05, 1.9), CARVED); tracery(k, f, A+.3, B-.3, 6.35, 1.05, 1.8); [k.beam(f(u, 4.6, .1), f(u, 6., 1.4), .3, .4, CARVED) for u in (A, A+w, B-w, B)]
    tracery(k, f, A, B, T, 1.35, 0.); tracery(k, f, A, B, T+1.35, 1.35, 0.); [pinnacle(k, f, A+j*w/2, T, .1, 4.3 if j % 2 == 0 else 3.5, .26) for j in range(7)]
    ridge = T+7.6; R = [(-15., T-.6), (-8., ridge), (-1.2, T+.6)]      # the steep roof of the middle between two stepped gables
    for (e0, a), (e1, b) in zip(R, R[1:]): paint = lambda i, j: ((.74, .66, .48) if (i+j) % 6 in (0, 1) and (i-j) % 6 in (0, 1) else (.26, .38, .32) if (i+j) % 6 == 0 or (i-j) % 6 == 0 else GLAZE); A0, B0 = (e0, a), (e1, b); lo, hi = (A0, B0) if a < b else (B0, A0); k.tiles(f(2.2, lo[1], lo[0]), f(L-2.2, lo[1], lo[0]), f(L-2.2, hi[1], hi[0]), f(2.2, hi[1], hi[0]), 44, 18, paint)
    [k.beam(f(u, ridge, -8.), f(u, ridge+1.1, -8.), .06, .06, (.30, .42, .36)) for u in np.arange(2.6, L-2.2, .6)]; k.beam(f(2.4, ridge+.7, -8.), f(L-2.4, ridge+.7, -8.), .06, .06, (.30, .42, .36)); [k.dormer(f, u, T+2.2, -2.2, 1.3, 1.7, (.30, .42, .36), ASHLAR, 2.4) for u in (C-3.4, C+3.4)]
    for u in (1.9, L-1.9):
        for e0, e1, v in ((-15.2, -12.6, 2.2), (-12.6, -10., 5.4), (-10., -6., 9.), (-6., -3.4, 5.4), (-3.4, -.8, 2.2)): k.box(f, u-.35, u+.35, T-4., T+v, e0, e1, ASHLAR, True); k.quad(f(u-.35, T+v, e0), f(u+.35, T+v, e0), f(u+.35, T+v, e1), f(u-.35, T+v, e1), CARVED); [pinnacle(k, f, u, T+v-.5, e, 3.4, .3) for e in (e0+.3, e1-.3)]
    for c in (A/2, L-A/2):      # the two spires
        k.arch(f, c, 7., 1.8, 6.2, GLASS, CARVED, .3, e=.12, pointed=True, bars=1); disc(k, f, c, 11.9, .5, .3, CARVED, 6); q = f(c, 3.4, .12); [disc(k, f, c+.42*math.cos(a), 3.6+.42*math.sin(a), .34, .12, DARK, 8) for a in np.arange(5)*1.2566+.3]
        [k.box(f, c+m-.42, c+m+.42, 14.6, 15.6, 0, .24, CARVED) for m in (-1.1, 1.1)]; k.gable(f, c, T-1.2, A+.3, 5.2, ASHLAR, -.3, .22, CARVED); ogee(k, f, c, 16.4, 1.7, 2.3, e=.3, bars=1); E = -A/2+.2; p = f(c, T, E); Y = p[1]
        k.squared(f, c, T-.2, E, [(A/2-.1, 0), (A/2-.1, 1.2), (1.95, 1.3)], ASHLAR); k.turned(p[0], p[2], Y+1., [(2., 0), (2., 3.4), (2.25, 3.5), (2.25, 3.8), (1.5, 3.8)], ASHLAR, 8, rot)
        for j in range(8):
            a = rot+(j+.5)*math.pi/4; o = np.array((math.cos(a), math.sin(a))); g = Front(np.array((p[0], p[2]))+o*2.*math.cos(math.pi/8), (-o[1], o[0]), 0, Y+1., o); k.arch(g, 0, .7, .75, 2.2, DARK, CARVED, .14, pointed=True); k.gable(g, 0, 3., 1.7, 2.2, ASHLAR, -.1, .2, CARVED)
        prof = [(1.75, 0), (1.85, 1.6), (1.8, 3.2), (1.6, 4.8), (1.2, 6.4), (.72, 7.8), (.3, 9.)]; at = lambda j, R, v: (p[0]+R*math.cos(rot+j*math.pi/4), Y+4.8+v, p[2]+R*math.sin(rot+j*math.pi/4))
        for j in range(8):
            a = rot+j*math.pi/4; pinnacle(k, Front((p[0]+2.15*math.cos(a), p[2]+2.15*math.sin(a)), f.d, 0, Y+1., f.o), 0, 1.6, 0, 4.6, .2)
            for (R0, v0), (R1, v1) in zip(prof, prof[1:]):
                k.beam(at(j, R0, v0), at(j, R1, v1), .2, .24, CARVED); k.beam(at(j, R0, v0), at(j+1, R0, v0), .13, .16, CARVED); m0 = tuple((x+z)/2 for x, z in zip(at(j, R0, v0), at(j+1, R0, v0))); t = tuple((x+z)/2 for x, z in zip(at(j, R1, v1), at(j+1, R1, v1))); k.beam(at(j, R0, v0), t, .08, .1, CARVED); k.beam(at(j+1, R0, v0), t, .08, .1, CARVED)
                for q in (.25, .75): k.turned(*[(at(j, R0+(R1-R0)*q+.18, v0+(v1-v0)*q))[i] for i in (0, 2, 1)], [(.05, -.1), (.13, .02), (0, .16)], CARVED, 5)
        k.turned(p[0], p[2], Y+13.6, [(.34, 0), (.24, .8), (.5, 1.1), (.5, 1.5), (.3, 1.6), (.3, 2.1), (0, 2.1)], CARVED, 8); k.figure(p[0], p[2], Y+15.7, 2.2, f.o, (.16, .17, .16)); q = (p[0]+f.d[0]*.4, p[2]+f.d[1]*.4); k.beam((q[0], Y+15.7, q[1]), (q[0], Y+19.2, q[1]), .06, .06, IRON)


# ---------------------------------------------------------------- Rác Baths: Ybl's white house with two silver domes, a wing of dark glass, the Turkish dome behind
def racz(k):
    if RAC not in k.at: return
    f = frame(*FRONT[RAC]); f.y = k.ground(*f(f.L/2, 0, 1.)[::2]); PLASTER, SILVER = (.86, .85, .80), (.66, .69, .70); Q = k.at[RAC]
    for P, r in Q:
        k.blank(r); y, h = r['y'], r['h']
        if h > 11: k.cornice(P, y+h-.5, .6, .6, PLASTER)
        elif abs(h-8.6) < .3 or P.centroid.x > -851:      # glass between white bands
            for s in k.sides(P, y, 3.):
                n = max(round(s.L/1.2), 1); [k.panel(s, 0, s.L, a, b, .05, (.22, .30, .33)) for a, b in ((.9, 4.1), (5., 8.))]; [k.box(s, j*s.L/n-.04, j*s.L/n+.04, a, b, 0, .16, IRON) for j in range(n+1) for a, b in ((.9, 4.1), (5., 8.))]
        else:
            k.cornice(P, y+h-.4, .4, .4, PLASTER)
            for s in k.sides(Polygon(P.exterior), y, 5.): n = max(round(s.L/3.3), 1); [(k.window(s, (j+.5)*s.L/n, 1.2, 1.2, 2., trim=PLASTER), k.window(s, (j+.5)*s.L/n, 4.8, 1.2, 1.9, trim=PLASTER)) for j in range(n)]
    L, C, H = f.L, f.L/2, max(r['y']+r['h'] for _, r in Q)-f.y; k.box(f, 0, L, 5.6, 6., 0, .35, WHITE); k.box(f, 0, L, 0, .8, 0, .2, STONE); [k.box(f, 0, L, v, v+.06, 0, .1, WHITE) for v in np.arange(1.2, 5.4, .55)]
    for u in (.6, 4.9, L-4.9, L-.6): k.box(f, u-.45, u+.45, 6., H-.7, 0, .28, WHITE)
    for u in (2.7, L-2.7): k.arch(f, u, 1., 1.7, 3.6, GLASS, WHITE, .3, bars=1); [k.arch(f, u+m*.62, 6.9, .85, 2.5, (.10, .11, .11), WHITE, .16) for m in (-1, 1)]; disc(k, f, u, 10., .5, .12, WHITE, 12)
    for u in (C-2., C, C+2.): k.arch(f, u, 6.9, 1.1, 2.6, (.10, .11, .11), WHITE, .22); k.arch(f, u, .3, 1.3, 3.2, (.30, .24, .18), WHITE, .2, sill=False)
    k.balustrade(f, 0, L, H, .1, .9, WHITE); [urn(k, f, u, H+.8, .1, 1.1, SILVER) for u in (.5, 4.9, C, L-4.9, L-.5)]; k.box(f, C-3.2, C+3.2, H-.1, H+1.7, -.4, .3, WHITE, True)
    for u, R in ((3.6, 2.1), (L-3.6, 2.1)):
        p = f(u, H, -3.9); k.turned(p[0], p[2], p[1], [(R*1.15, 0), (R*1.15, 1.7), (R*1.3, 1.8), (R*1.3, 2.1), (R, 2.1)], WHITE, 8, math.pi/8); k.turned(p[0], p[2], p[1]+2.1, [(R*1.12, 0), (R, .3), (R*.93, .9), (R*.7, 1.6), (R*.3, 2.1), (.35, 2.15), (.3, 2.6), (0, 2.9)], SILVER, 24); k.spike(p[0], p[2], p[1]+4.8, 2.2, IRON, .12)
        for w in k.faces(f, u, H, -3.9, R*1.09): disc(k, w, 0, .9, .4, .08, GLASS, 12)
    a = [f(C+3.*math.cos(t), 4.6+1.5*math.sin(t), 0) for t in np.linspace(0, math.pi, 9)]; b = [f(C+3.*math.cos(t), 4.1+1.5*math.sin(t), 3.4) for t in np.linspace(0, math.pi, 9)]      # the iron canopy
    for i in range(8): k.quad(a[i], a[i+1], b[i+1], b[i], (.42, .47, .48)); k.beam(b[i], b[i+1], .1, .1, IRON)
    [k.beam(p, q, .07, .07, IRON) for p, q in zip(a, b)]; [k.beam((q[0], f.y, q[2]), q, .12, .12, IRON) for q in (b[0], b[-1])]
    old = [q for q in Q if q[1]['h'] < 8.4 and q[0].centroid.x < -850] or Q; P, r = max(old, key=lambda q: q[0].area); top = r['y']+r['h']; turkish(k, -873., 777., top, 4.6, 3.4, 8, 1.4, (.36, .44, .41)); k.turned(-860., 781., top, [(4.2, 0), (4.2, 2.4), (4.5, 2.5), (4.5, 2.9), (3.6, 3.4), (1.6, 4.6), (1.5, 5.4), (0, 6.)], (.60, .63, .63), 8, math.pi/8)

"""Districts VIII and IX: the Museum of Applied Arts, the market hall on Rákóczi tér, Erkel Theatre, the church on Bakáts tér, and in the cemetery on Fiumei út
the mausoleums of Kossuth, Deák, Batthyány and Ganz and the two arcades. The cemetery lies in a block, the rest in the core; build() draws whatever is there.
Other buildings mapped as tombs become plain stone houses with a bronze door.
Mapped: all outlines. From free photographs, only looked at: the forms and colours.
Guessed: every height (no source gives one), how the market hall is divided, the pattern of the museum's tiles (simplified), the inside of the arcades; figures without likeness."""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Polygon
from shapely.geometry.polygon import orient
from kit import Front, Kit, GLASS, DARK, PALE, STONE, WHITE, COPPER, GOLD, IRON
MUSEUM, MARKET, ERKEL, BAKATS = 240902171, 4514296, 26829510, 54246264
KOSSUTH, DEAK, BATTHYANY, GANZ, ARCADES = 166167090, 166167091, 188827706, 166167074, (188827765, 188827766)
PLAIN = {MUSEUM, MARKET, ERKEL, KOSSUTH, DEAK, BATTHYANY, GANZ, *ARCADES}      # monuments.py leaves the fronts of these alone
BROWN, YELLOW, GREEN, OCHRE, RUST = (.40, .35, .30), (.80, .72, .53), (.20, .44, .34), (.80, .66, .30), (.66, .40, .22)
BRICK, TRIM, ZINC, LIME, BRONZE, VERD = (.60, .36, .27), (.80, .73, .60), (.47, .50, .51), (.78, .75, .68), (.16, .15, .14), (.24, .37, .33)
ROUGH, SAND, ROOF = (.56, .47, .36), (.76, .67, .50), (.40, .27, .22)


# ---------------------------------------------------------------- on the map
def frame(a, b, y=0.):      # the wall from a to b; it looks to the left of that way (o = (dz, -dx))
    a, b = np.array(a, float), np.array(b, float); L = float(np.hypot(*(b-a))); return Front(a, (b-a)/L, L, y)
def area(f, u0, u1, e0, e1): return Polygon([(p[0], p[2]) for p in (f(u0, 0, e0), f(u1, 0, e0), f(u1, 0, e1), f(u0, 0, e1))])
def biggest(g): return orient(max(shapely.get_parts(g), key=lambda q: q.area), 1)
FRONT = {MUSEUM: ((982.4, 1233.1), (1050.6, 1283.5)), MARKET: ((1351.7, 551.3), (1326.2, 480.1))}
STAGE = Polygon([(1634.2, 95.8), (1669.3, 83.), (1682.9, 119.6), (1646.6, 132.7)])
BODY = {KOSSUTH: Polygon([(2641.7, 479.2), (2658.9, 481.2), (2656.5, 499.4), (2639.4, 497.1)]), DEAK: Polygon([(2781.9, 356.8), (2803.7, 357.9), (2802.4, 378.9), (2780.6, 377.8)]), BATTHYANY: Polygon([(2534.3, 255.9), (2541.1, 256.3), (2540.2, 270.4), (2533.5, 270.)])}
HIGH = {KOSSUTH: 9.2, DEAK: 2.4, BATTHYANY: 6.4, GANZ: 6.6}


def prepare(final):
    out = []
    for it in final:
        i, t, P = it['id'], it['t'], it['g']; put = lambda g, **q: out.append({**it, 'g': orient(g, 1), 't': {**t, **{k.replace('_', ':') if k != 'start_date' else k: str(v) for k, v in q.items()}}})
        if i in PLAIN | {BAKATS} and it['part']: continue
        if i == MUSEUM: put(P, height=24.5, roof_height=7, roof_shape='gabled', building_colour='#c9b98c', roof_colour='#4d7a5c')
        elif i == MARKET:
            f = frame(*FRONT[i]); D = 71.; t = {k: v for k, v in t.items() if k != 'building:levels'}
            corners = [biggest(P.intersection(area(f, *u, *e))) for u in ((-3, 14), (f.L-14, f.L+3)) for e in ((-14, 3), (-D-6, -D+14))]
            for q in corners: put(q, height=11.6, roof_height=2.4, roof_shape='hipped', building='commercial', building_levels=2, building_colour='#bfa56f', building_material='brick', roof_colour='#6f7375')
            put(biggest(P.difference(shapely.union_all([q.buffer(.04) for q in corners]))), height=6.4, roof_shape='flat', building='commercial', building_levels=1, building_colour='#bfa56f', building_material='brick', roof_colour='#6f7375')
        elif i == ERKEL:
            t = {k: v for k, v in t.items() if k != 'building:levels'}; S = biggest(P.intersection(STAGE.buffer(.1))); put(S, height=22.5, roof_shape='flat'); put(biggest(P.difference(S.buffer(.03))), height=16.4, roof_shape='flat')
        elif i == BAKATS: put(P, height=8.6, roof_shape='flat', building_colour='#bd6638', roof_colour='#80888f')      # tools/blender/bakats.py is the church itself
        elif i in HIGH: put(BODY.get(i, P), height=HIGH[i], roof_shape='flat', building_colour='#c9c2b2', roof_colour='#a9a498', building_material='stone')
        elif t.get('historic') == 'tomb' and t.get('building') == 'yes': put(P, building='shrine', height=min(3.6+math.sqrt(P.area)*.16, 6), roof_shape='flat', building_colour='#bdb6a7', roof_colour='#8d8a83', building_material='stone')
        elif i in ARCADES: put(P, height=7.4, roof_shape='flat', building_colour='#cfc6b2', roof_colour='#8d8a83')
        else: out.append(it)
    final[:] = out


def clear(g): return shapely.union_all([BODY[KOSSUTH].buffer(9), BODY[DEAK].buffer(10), BODY[BATTHYANY].buffer(11), *(LineString(l).buffer(8) for l in (((2640, 488), (2602, 482)), ((2795, 350), (2797, 326)), ((2534, 263), (2508, 261)))), Polygon([(2555, 172), (2634, 174), (2632, 209), (2554, 206)])])
def build(g):
    k = Kit(g); n0 = len(k.sink.v)
    for part in (market, erkel, kossuth, deak, batthyany, ganz, arcades, tombs): part(k)
    if len(k.sink.v) > n0: print('VIII and IX: tris', (len(k.sink.v)-n0)//3)
def disc(k, f, u, y, r, e, col, n=20):
    q = [f(u+r*math.cos(a), y+r*math.sin(a), e) for a in np.arange(n)*2*math.pi/n]; [k.tri(q[0], q[j], q[j+1], col) for j in range(1, n-1)]
def steps(k, f, u0, u1, y0, y1, e0, e1, col, n=None):      # a flight from (y0, e0) up to (y1, e1)
    n = n or max(int((y1-y0)/.17), 1); [k.box(f, u0, u1, y0-.6, y0+(y1-y0)*(j+1)/n, e1, e0+(e1-e0)*j/n, col) for j in range(n)]


# ---------------------------------------------------------------- the market hall: a high nave of iron and brick between low aisles, houses at the corners
def market(k):
    for g_, q in k.at.get(MARKET, ()):      # the fronts, the nave and the roofs are in tools/blender/halls.py
        if q['h'] > 8: k.cornice(g_, q['y']+q['h']-.5, .5, .45, TRIM)


# ---------------------------------------------------------------- the theatre: a bent front with tall panes over a long canopy
def erkel(k):
    if ERKEL not in k.at: return
    for P, r in k.at[ERKEL]:
        k.blank(r); y, h = r['y'], r['h']
        for s in k.sides(P, y, 2.):
            if s.o @ np.array((-.35, -.94)) > .86 and s.L > 9 and h < 20:      # the bend towards the square
                n = max(round(s.L/3.3), 1); w = s.L/n
                k.box(s, 0, s.L, 4.5, 5., 0, 3.2, WHITE); k.panel(s, 0, s.L, 3.8, 4.5, .1, PALE); k.box(s, 0, s.L, 0, .3, 0, 1.4, LIME)
                for j in range(n):
                    u = (j+.5)*w; k.panel(s, u-w*.42, u+w*.42, .3, 3.7, .08, GLASS); k.panel(s, u-.05, u+.05, .3, 3.7, .12, WHITE); k.panel(s, u-w*.36, u+w*.36, 6., 12.2, .08, GLASS)
                    k.panel(s, u-w*.27, u+w*.27, 7., 11.7, .14, ((.42, .20, .22), (.24, .30, .42), (.55, .47, .33), (.26, .36, .34))[(j+int(s.a[0])) % 4])
                    k.box(s, u-w*.42, u-w*.36, 5.8, 12.4, 0, .3, LIME); k.box(s, u+w*.36, u+w*.42, 5.8, 12.4, 0, .3, LIME); k.panel(s, u-w*.44, u+w*.44, 13.9, 14.9, .08, DARK)
            elif s.L > 5:
                n = max(int(s.L/5.5), 1); [k.window(s, (j+.5)*s.L/n, v, 1.1, 1.5, trim=LIME, t=.12) for j in range(n) for v in np.arange(1.6, min(h, 17)-2, 3.6)]
        k.cornice(P, y+h-.35, .4, .3, LIME)


# ---------------------------------------------------------------- the mausoleums
def winged(k, x, z, y, h, d, col):      # a genius: wings, one arm up
    s = (-d[1], d[0]); k.figure(x, z, y, h, d, col); p = lambda a, v, b=0.: (x+s[0]*a*h+d[0]*b*h, y+v*h, z+s[1]*a*h+d[1]*b*h)
    for m in (-1, 1): k.quad(p(m*.05, .84, -.08), p(m*.24, 1.04, -.18), p(m*.22, .55, -.2), p(m*.07, .38, -.1), col)
    k.beam(p(.1, .78), p(.2, 1.16, .1), .07*h, .07*h, col)
def beast(k, f, u, y, e, l, col):      # a lying lion or panther that looks along the wall's outside
    for a in ((-.16, .16, 0, .30, -.95, 0.), (-.20, .20, .02, .42, -1., -.62), (-.15, .15, .1, .52, -.34, -.04), (-.20, -.08, 0, .12, 0, .26), (.08, .20, 0, .12, 0, .26), (-.12, .12, .42, .72, -.16, .12)): k.box(f, u+a[0]*l, u+a[1]*l, y+a[2]*l, y+a[3]*l, e+a[4]*l, e+a[5]*l, col, True)
def torch(k, p, h, col=BRONZE): k.turned(p[0], p[2], p[1], [(.42, 0), (.18, h*.15), (.13, h*.6), (.34, h*.68), (.38, h*.8), (.26, h)], col, 8)


def kossuth(k):      # terraces like a hill, a temple of columns, a bronze genius on top
    P, r = k.one(KOSSUTH)
    if P is None: return
    k.blank(r); y = r['y']; f = frame((2639.4, 497.1), (2641.7, 479.2), y); M, D = f.L/2, 17.2
    for s in k.sides(P, y): k.box(s, -.1, s.L+.1, 0, 1.2, 0, .5, LIME); k.box(s, 0, s.L, 8.6, 9.2, 0, .5, LIME); [k.box(s, 0, s.L, v, v+.08, 0, .06, STONE) for v in np.arange(2.2, 8.4, 1.)]; k.balustrade(s, .5, s.L-.5, 9.2, -.3, 1.1, LIME)
    for w in (k.moved(f, 0), Front(f(0, 0, -D)[::2], f.d, f.L, y, -f.o)):      # flights in front and behind
        steps(k, w, M-3.6, M+3.6, 0, 2.6, 8.8, 5.2, LIME); k.box(w, M-3.6, M+3.6, 0, 2.6, 0, 5.2, LIME); k.quad(w(M-3.6, 2.6, 0), w(M+3.6, 2.6, 0), w(M+3.6, 2.6, 5.2), w(M-3.6, 2.6, 5.2), LIME)
        k.panel(w, M-1.1, M+1.1, 2.6, 5.6, .06, BRONZE); k.box(w, M-1.7, M+1.7, 5.7, 6.3, 0, .6, LIME)
        k.box(w, M-1.5, M+1.5, 6.3, 7.9, 0, 1.6, LIME, True); c = w(M, 0, .9); k.box(w, M-.8, M+.8, 7.9, 9., 0, 1.5, PALE, True); k.figure(c[0], c[2], y+8.6, 2.7, w.o, PALE)
        for s in (-1, 1):
            a, b = sorted((M+s*3.6, M+s*7.6))
            for j in range(6): k.box(w, a, b, 0, 3.6+j*.95, 0, 6.2-j*1.05, LIME); k.quad(w(a, 3.6+j*.95, 0), w(b, 3.6+j*.95, 0), w(b, 3.6+j*.95, 6.2-j*1.05), w(a, 3.6+j*.95, 6.2-j*1.05), LIME)
            a, b = sorted((M+s*3.6, M+s*5.8)); k.box(w, a, b, 0, 2.7, 0, 9.4, LIME); k.quad(w(a, 2.7, 0), w(b, 2.7, 0), w(b, 2.7, 9.4), w(a, 2.7, 9.4), LIME); beast(k, w, (a+b)/2, 2.7, 8.4, 2.5, PALE)
    e = -D/2; k.box(f, M-5.4, M+5.4, 9.2, 10.6, e-5.4, e+5.4, LIME, True); k.quad(f(M-5.4, 10.6, e-5.4), f(M+5.4, 10.6, e-5.4), f(M+5.4, 10.6, e+5.4), f(M-5.4, 10.6, e+5.4), LIME)
    q = (-3.3, -1.1, 1.1, 3.3)
    for a in q:
        for b in q:
            if max(abs(a), abs(b)) > 3: k.pillar(f, M+a, 10.6, 6.4, .52, e+b, LIME, 12)
    k.squared(f, M, 17., e, [(0, 0), (3.9, 0), (3.9, 1.1), (4.5, 1.2), (4.5, 1.6), (3.4, 1.9), (3., 2.3), (1.5, 2.3), (1.5, 3.), (0, 3.)], LIME); c = f(M, 0, e); beast(k, k.moved(f, e), M+.7, 20., .9, 2.4, BRONZE); winged(k, c[0], c[2], y+20., 3.7, f.o, BRONZE)
    for a, b in ((.7, -.7), (f.L-.7, -.7), (.7, .7-D), (f.L-.7, .7-D)): k.box(f, a-.7, a+.7, 9.2, 10.9, b-.7, b+.7, LIME, True); torch(k, f(a, 10.9, b), 1.9)


def deak(k):      # a square tomb with a door to the north, a scaled dome and an angel
    P, r = k.one(DEAK)
    if P is None: return
    k.blank(r); y = r['y']; f = frame((2803.7, 357.9), (2781.9, 356.8), y); M, e, T = f.L/2, -f.L/2+.4, 2.4
    for w in k.sides(P, y):
        m = w.L/2; k.box(w, 0, w.L, T-.3, T+.05, 0, .25, LIME); k.box(w, 0, w.L, 0, .5, 0, .3, LIME); steps(k, w, m-4.2, m+4.2, 0, T, 6.6, 0, LIME)
        for s in (-1, 1): a, b = sorted((m+s*4.2, m+s*5.5)); k.box(w, a, b, 0, T-.5, 0, 7., LIME); k.quad(w(a, T-.5, 0), w(b, T-.5, 0), w(b, T-.5, 7.), w(a, T-.5, 7.), LIME); k.balustrade(w, *sorted((m+s*5.4, m+s*(m-.3))), T, -.3, 1., LIME); torch(k, w((a+b)/2, T-.5, 6.2), 2.2)
    k.squared(f, M, T, e, [(6.6, 0), (6.6, .8), (6.3, 1.), (5.9, 8.6), (6.2, 8.8), (6.6, 9.3), (6.6, 9.8), (5.9, 9.8), (5.8, 10.8), (0, 10.8)], PALE)
    for j, w in enumerate(k.faces(f, M, T, e, 6.15)):
        k.panel(w, -1.2, 1.2, 1., 4.8, .16, BRONZE if w.o @ f.o > .9 else STONE); k.box(w, -2.2, 2.2, 5.2, 5.8, -.2, .75, PALE); k.gable(w, 0, 5.8, 4.6, 1.2, PALE, -.3, .75); [k.pillar(w, s*1.75, 1., 4.2, .24, .45, PALE) for s in (-1, 1)]
        torch(k, w(5., 10.8, -1.1), 1.8)
    c = f(M, 0, e); z = y+T+10.8; k.turned(c[0], c[2], z, [(5.3, 0), (5.3, .5), (4.9, .5), (4.9, 2.6), (5.4, 2.8), (5.4, 3.3), (5., 3.4)], PALE, 24)
    for j in range(8): a = j*math.pi/4+.39; d = np.array((math.cos(a), math.sin(a))); w = Front(np.array(c[::2])+d*4.9, (-d[1], d[0]), 0, z, d); k.panel(w, -.5, .5, 1., 2.2, .06, DARK)
    R = [(5.1*math.cos(q), 3.4+5.3*math.sin(q)) for q in np.linspace(0, 1.36, 8)]; k.turned(c[0], c[2], z, R, (.66, .68, .67), 24)
    for j in range(8): a = j*math.pi/4; d = (math.cos(a), math.sin(a)); [k.beam((c[0]+d[0]*p*1.01, z+u, c[2]+d[1]*p*1.01), (c[0]+d[0]*q*1.01, z+v, c[2]+d[1]*q*1.01), .28, .22, WHITE) for (p, u), (q, v) in zip(R, R[1:])]
    k.turned(c[0], c[2], z+8.4, [(1.3, 0), (1.1, .6), (.7, .9), (.7, 1.3), (0, 1.3)], PALE, 12); winged(k, c[0], c[2], z+9.7, 3.3, f.o, VERD)


def batthyany(k):      # a wall with a tablet at the end of a walk, arms sloping down on both sides, lions
    P, r = k.one(BATTHYANY)
    if P is None: return
    k.blank(r); y = r['y']; f = frame((2533.5, 270.), (2534.3, 255.9), y); M = f.L/2
    k.box(f, -.1, f.L+.1, 0, .8, 0, .4, LIME); k.box(f, -.2, f.L+.2, 5.7, 6.4, -.2, .6, LIME); k.balustrade(f, 1.6, f.L-1.6, 6.4, -.2, 1., LIME); k.box(f, M-1.9, M+1.9, .8, 5.7, 0, .3, PALE); k.panel(f, M-1.2, M+1.2, 2.6, 5., .34, WHITE)
    k.box(f, M-1.5, M+1.5, 6.4, 7.6, -.9, .3, LIME, True); k.box(f, M-1.1, M+1.1, 7.6, 9.3, -.7, .2, LIME, True); k.gable(f, M, 9.3, 2.7, .9, LIME, -.8, .3); disc(k, f, M, 8.5, .7, .24, STONE)
    for s in (-1, 1):
        u = M+s*(M-.8); k.box(f, u-.9, u+.9, 0, 6.9, -.9, .7, LIME, True); k.squared(f, u, 6.9, -.1, [(1.05, 0), (1.05, .4), (.6, .5), (.6, .9), (.45, 1.), (.12, 3.2), (0, 3.5)], LIME); k.panel(f, M+s*4.1-1.1, M+s*4.1+1.1, 2.6, 4.6, .06, STONE)
        q = [(M+s*(M+a), b) for a, b in ((0, -5.4), (2.2, -4.8), (4.2, -3.4), (6., -1.), (7.2, 1.4))]
        for (a0, b0), (a1, b1), h0, h1 in zip(q, q[1:], (5.8, 4.7, 3.6, 2.5), (4.7, 3.6, 2.5, 1.4)):
            for x in (0., .7): k.quad(f(a0, 0, b0-x), f(a1, 0, b1-x), f(a1, h1, b1-x), f(a0, h0, b0-x), LIME)
            k.quad(f(a0, h0, b0+.1), f(a1, h1, b1+.1), f(a1, h1, b1-.8), f(a0, h0, b0-.8), PALE)
        a, b = sorted((M+s*2.6, M+s*5.2)); k.box(f, a, b, 0, 1.4, 0, 6.6, LIME); k.quad(f(a, 1.4, 0), f(b, 1.4, 0), f(b, 1.4, 6.6), f(a, 1.4, 6.6), LIME); k.balustrade(f, a, b, 1.4, 6.4, .9, LIME)
        u = M+s*3.5; k.box(f, u-.9, u+.9, 0, 3., 7., 9.4, LIME, True); k.box(f, u-1.05, u+1.05, 3., 3.25, 6.8, 9.6, LIME, True); k.quad(f(u-1.05, 3.25, 6.8), f(u+1.05, 3.25, 6.8), f(u+1.05, 3.25, 9.6), f(u-1.05, 3.25, 9.6), LIME); beast(k, f, u, 3.25, 8.7, 1.7, PALE); torch(k, f(M+s*5.6, 1.4, 6.2), 2.)
    steps(k, f, M-2.6, M+2.6, 0, 1.6, 7.2, 1., LIME)


def ganz(k):
    P, r = k.one(GANZ)
    if P is None: return
    k.blank(r); k.cornice(P, r['y']+r['h']-.6, .7, .4, LIME); c = P.centroid; y = r['y']+r['h']; k.turned(c.x, c.y, y, [(2.6, 0), (2.6, .9), (2.9, 1.), (2.6, 1.1), (2.3, 2.2), (1.4, 3.1), (.3, 3.5), (.3, 4.), (0, 4.4)], LIME, 16); f = k.side(P.minimum_rotated_rectangle, (-.5, .85), r['y']); k.arch(f, f.L/2, .2, 1.4, 3.2, BRONZE, LIME, .35)


def tombs(k):
    for it, r in zip(k.g['kept'], k.g['rec']):
        if it['t'].get('building') != 'shrine' or it['t'].get('historic') != 'tomb' or it['id'] in PLAIN: continue
        P, h = it['g'], r['h']; k.blank(r); k.cornice(P, r['y']+h-.35, .4, .25, LIME); f = max(k.sides(P.minimum_rotated_rectangle, r['y']), key=lambda s: s.L); w = min(f.L*.7, 4.)
        k.gable(f, f.L/2, h, w+.6, w*.25, LIME, -.3, .3); k.panel(f, f.L/2-.55, f.L/2+.55, .1, 2.3, .08, BRONZE); [k.box(f, f.L/2+s*w*.4-.15, f.L/2+s*w*.4+.15, 0, h-.3, 0, .2, LIME) for s in (-1, 1)]


def arcades(k):      # two rows of round arches that face each other across the lawn
    for i, o in zip(ARCADES, ((0, -1), (0, 1))):
        P, r = k.one(i)
        if P is None: continue
        k.blank(r); y, h = r['y'], r['h']; f = k.side(P, o, y); n = 15; w = f.L/n; k.cornice(P, y+h-.5, .6, .5, LIME)
        for j in range(n):
            u = (j+.5)*w; big = j in (0, n//2, n-1); k.arch(f, u, .3, w*.72, 5.2+.5*big, (.24, .22, .20), LIME, .35, sill=False); k.panel(f, u-w*.26, u+w*.26, .4, 1.5, .1, STONE); k.panel(f, u-w*.13, u+w*.13, 1.5, 3.7, .1, PALE if j % 3 else BRONZE)
            if big: k.box(f, u-w*.5, u+w*.5, h, h+1., -1.2, .3, LIME, True); k.gable(f, u, h+1., w*1.1, 1.5, LIME, -1.2, .35)
        for j in range(n+1): u = min(max(j*w, .35), f.L-.35); k.box(f, u-.35, u+.35, 0, h-.4, 0, .3, LIME)
        k.box(f, 0, f.L, 0, .3, 0, 1.2, LIME)

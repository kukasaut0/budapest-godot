"""The Jewish quarter's synagogues: Dohány utca with the museum wing, Heroes' Temple, its arcades and the willow memorial; Rumbach utca; Kazinczy utca.
Called by build_data.py, in the inner city only: prepare() completes the map's tags, build() adds what outlines cannot give.
Mapped: all outlines and the height of the Dohány utca towers (43 m, to the top). From free photographs (looked at only): striped brick, onion domes with a gold zigzag, clocks, arcade and corner turrets of the museum wing; the Temple's white block,
three tall arches, battlements and ribbed dome; the willow with its black double arch; Rumbach utca's colours (its street front is a model of its own, tools/hybrid/rumbach_model.py; the eight-sided hall behind from a section drawn in 1871); Kazinczy utca's brick wall
with its round window, five arches, stone frieze and scalloped top. Guessed: all other heights, sizes and colours, number of windows in the wings, the front between the Dohány utca towers. The frieze carries no real text."""
import math
from pathlib import Path
import numpy as np
from shapely.geometry import Point
from kit import Front, Kit, GLASS, DARK, PALE, STONE, WHITE, COPPER, GOLD, IRON
DOHANY, TOWERS, MUSEUM, TEMPLE, ARCADES, RUMBACH, HALL, KAZINCZY, OFFICE = 223530620, (223530621, 223530622), 385832061, 223530623, (223530625, 223530626), 259555837, 259555819, 259153134, 259153145
PLAIN = {DOHANY, *TOWERS, MUSEUM, TEMPLE, *ARCADES, RUMBACH, HALL, KAZINCZY}      # monuments.py leaves the fronts of these alone
WILLOW = np.array((462., 122.))
BUFF, RED, TRIM, METAL, LIME, BRICK, SAND = (.80, .64, .42), (.60, .33, .23), (.74, .60, .43), (.24, .26, .25), (.86, .84, .78), (.62, .37, .27), (.74, .66, .51)


def prepare(final):
    striped = {'building:colour': '#cca36b', 'roof:colour': '#79838a'}
    T = {DOHANY: {**striped, 'roof:height': '4.5'}, **{i: {'height': '33.2', 'roof:shape': 'flat', **striped} for i in TOWERS}, MUSEUM: {**striped, 'height': '14', 'roof:shape': 'flat'},
         TEMPLE: {'height': '13.5', 'roof:shape': 'flat', 'building:colour': '#dbd6c7', 'roof:colour': '#a9a59a'}, **{i: {'height': '6.2', 'roof:shape': 'flat', 'building:colour': '#dbd6c7', 'roof:colour': '#a9a59a'} for i in ARCADES},
         RUMBACH: {'height': '19', 'roof:height': '1.5', 'roof:shape': 'hipped', 'start_date': '1872', 'building:colour': '#bdac78', 'roof:colour': '#6f7477'}, HALL: {'height': '13', 'roof:shape': 'flat', 'building:colour': '#bdac78', 'roof:colour': '#6f7477'},
         KAZINCZY: {'height': '21.5', 'roof:height': '3.5', 'roof:shape': 'hipped', 'building:colour': '#a4664b', 'roof:colour': '#6f7477'}, OFFICE: {'building:colour': '#ab7058'}}
    for it in final:
        if it['id'] in T: it['t'] = {**it['t'], **T[it['id']]}


def clear(g): return Point(*WILLOW).buffer(9)      # no trees on the memorial


def build(g):      # the Great Synagogue and the museum wing are in tools/blender/synagogue.py
    k = Kit(g); n0 = len(k.sink.v)
    for part in (temple, willow, rumbach, kazinczy): part(k)
    print('jewish quarter: tris', (len(k.sink.v)-n0)//3)


def battlements(k, f, y, col, w=.55, gap=.55, h=.7, e=(-.3, .1)):
    n = max(int(f.L/(w+gap)), 1); s = f.L/n
    for i in range(n): u = s*(i+.5); k.box(f, u-w/2, u+w/2, y, y+h, *e, col, True); k.box(f, u-w/4, u+w/4, y+h, y+h*1.5, *e, col, True)
def onion(k, x, z, y, r, col, gold=True, n=16):
    """dome on a neck, r = widest radius; returns the height of its top"""
    pr = [(.72, 0), (.92, .35), (1., .85), (.96, 1.25), (.78, 1.7), (.46, 2.05), (.16, 2.3), (.10, 2.6)]; k.turned(x, z, y, [(a*r, b*r) for a, b in pr], col, n)
    if gold:
        P = lambda j, rr, h: (x+math.cos(2*math.pi*j/n)*rr*r, y+h*r, z+math.sin(2*math.pi*j/n)*rr*r)
        for j in range(n): k.tri(P(j, 1.03, .85), P(j+1, 1.03, .85), P(j+.5, .985, 1.28), GOLD); k.tri(P(j, 1.03, .85), P(j+1, 1.03, .85), P(j+.5, .97, .46), GOLD)
    k.spike(x, z, y+2.55*r, r*.9); return y+3.45*r
def twin(k, f, u, y, w, h, trim=TRIM, frame=RED):      # two narrow arches under a common one
    k.arch(f, u, y, w, h, frame, trim, .28, .07, 10); [k.arch(f, u+s*w*.24, y+.1, w*.38, h-w*.36, GLASS, trim, .12, .11, 8, sill=False) for s in (-1, 1)]; rose(k, f, u, y+h-w*.33, w*.13, .12, GLASS, trim, 10)
def rose(k, f, u, y, r, e, glass=GLASS, trim=TRIM, n=20, spokes=0):
    c = f(u, y, e); a = np.linspace(0, 2*math.pi, n+1); R = [f(u+r*math.cos(t), y+r*math.sin(t), e) for t in a]; O = [f(u+r*1.28*math.cos(t), y+r*1.28*math.sin(t), e+.04) for t in a]
    for p, q, s, t in zip(R, R[1:], O, O[1:]): k.tri(c, p, q, glass); k.quad(p, q, t, s, trim)
    for j in range(spokes): t = 2*math.pi*j/spokes; k.beam(f(u, y, e+.05), f(u+r*math.cos(t), y+r*math.sin(t), e+.05), .1, .06, trim)
def stripes(k, f, y0, y1, col=RED, step=.95, h=.26): k.courses(f, 0, f.L, np.arange(y0, y1-h, step), h, col, .05)
def star(k, x, z, y, r, d):
    for s in (0, math.pi):
        P = [(x+d[0]*r*math.cos(a), y+r*math.sin(a), z+d[1]*r*math.cos(a)) for a in (math.pi/2+s+2*math.pi*j/3 for j in range(3))]; [k.beam(p, q, .12, .12, GOLD) for p, q in zip(P, P[1:]+P[:1])]


def temple(k):      # the block with the dome is in tools/blender/temple.py; here only the arcades
    for i in ARCADES:
        A, r = k.one(i)
        if A is None: continue
        y, Y = r['y'], r['h']; k.blank(r)
        for f in k.sides(A, y, 4):
            b = Point(f(f.L/2, 0, 1.)[::2])
            if any(q[0].contains(b) for i_ in (DOHANY, TEMPLE, MUSEUM, *ARCADES) for q in k.at.get(i_, ())): continue
            battlements(k, f, Y, LIME, .5, .4, .5); k.box(f, 0, f.L, Y-.3, Y, 0, .2, LIME, True); n = max(round(f.L/3.1), 1)
            if f.L > 12 and f.o @ (np.array((415., 150.))-np.array(A.centroid.coords[0])) > 0: [k.arch(f, f.L*(j+.5)/n, 0, 2.2, 4.7, (.33, .32, .30), LIME, .18, .05, 12, sill=False) for j in range(n)]


def willow(k):
    """weeping willow of steel over a red stone bed, black double arch in front"""
    g = k.ground(*WILLOW); o = np.array((.6, -.8)); f = Front(WILLOW, (o[1], -o[0]), 0, g, o); L = (.71, .73, .74); rnd = np.random.default_rng(1991)
    k.box(f, -4.6, 4.6, -.4, .75, -2.2, 2.2, (.33, .19, .17), True); k.beam(f(0, .7, 0), f(0, 2.4, 0), .5, .5, (.50, .47, .44)); h = k.moved(f, 1.7)
    for u in (-1.05, -.12, .81): k.box(h, u, u+.24, .75, 5.0, -.15, .15, (.08, .08, .09), True)
    k.box(h, -1.05, 1.05, 5., 5.9, -.15, .15, (.08, .08, .09), True); k.panel(h, -.8, .8, 5.25, 5.6, .16, GOLD)
    for b in range(9):      # boughs, each ending in a bunch of hanging strands
        a = 2*math.pi*b/9+.2; s = 1.6+1.5*rnd.random(); e = (math.cos(a)*s*1.3, 3.5+1.5*rnd.random(), math.sin(a)*s*.7); q = (e[0]*.5, 2.4+(e[1]-2.4)*.75, e[2]*.5); k.beam(f(0, 2.2, 0), f(*q), .22, .22, (.55, .52, .48)); k.beam(f(*q), f(*e), .15, .15, (.55, .52, .48))
        for j in range(17):
            t = 2*math.pi*(j+rnd.random()*.6)/17; w = .7+.7*rnd.random(); low = 1.0+.9*rnd.random(); pts = [e, (e[0]+math.cos(t)*w*.45, e[1]+.55, e[2]+math.sin(t)*w*.45), (e[0]+math.cos(t)*w*.85, e[1]+.2, e[2]+math.sin(t)*w*.85), (e[0]+math.cos(t)*w, e[1]-.9, e[2]+math.sin(t)*w), (e[0]+math.cos(t)*w*1.03, low, e[2]+math.sin(t)*w*1.03)]
            for m, (p, q) in enumerate(zip(pts, pts[1:])): k.beam(f(*p), f(*q), .03 if m < 3 else .05, .03, L)


def rumbach(k):
    YEL, BR, BAND = (.74, .67, .46), (.50, .30, .24), (.63, .43, .32); P, r = k.one(RUMBACH)
    if P is None: return
    import landmarks
    y, Y = r['y'], r['h']; k.blank(r); k.walls(P, y-1, y+Y, YEL)
    # the street front with its towers is tools/hybrid/rumbach_model.py, in the city's own x and z
    if not landmarks.skinned('rumbach', (0, y, 0), (1., 0.), k.g['OUT']):
        m = np.load(Path(__file__).parent/'models/rumbach.npz')
        for t, c in zip(m['v'][m['f']], m['c']/255): k.tri(*[(float(p[0]), float(p[1])+y, float(p[2])) for p in t], tuple(c))
    P, r = k.one(HALL)
    if P is None: return
    y, Y = r['y'], r['h']; k.blank(r); x, z = P.centroid.coords[0]; k.cornice(P, y+Y-.5, .5, .4, BR); a = math.pi/8
    for f in k.sides(P, y, 7): stripes(k, f, 1.2, Y-.8, BAND, .8, .24); rose(k, f, f.L/2, Y*.66, 1.5, .1, GLASS, BR, 20, 8)
    R = 8.; k.turned(x, z, y+Y, [(R, 0), (R, 4.6), (R+.5, 4.7), (R+.5, 5.2)], YEL, 8, a); k.turned(x, z, y+Y+5.2, [(R+.5, 0), (1.9, 2.4), (1.9, 4.), (2.3, 4.1), (.1, 5.4)], (.43, .46, .47), 8, a); k.spike(x, z, y+Y+10.4, 1.6)
    for j in range(8): v = j*math.pi/4; d = np.array((math.cos(v), math.sin(v))); q = R*math.cos(a); w = Front((x+d[0]*q, z+d[1]*q), (d[1], -d[0]), 0, y+Y, d); [k.arch(w, u, .9, 1.2, 2.9, GLASS, BR, .2) for u in (-1.7, 0, 1.7)]


def kazinczy(k):
    P, r = k.one(KAZINCZY)
    if P is None: return
    y, Y = r['y'], r['h']; k.blank(r); F = k.side(P, (-.75, .66), y); m = F.L/2; f = k.moved(F, .25); T = Y+2.6; k.box(F, 0, F.L, -1, T, -1.2, .25, BRICK, True); k.box(f, 0, F.L, -1, 2.6, 0, .12, LIME)
    k.box(f, 0, F.L, T-.1, T+2.5, -1.4, .22, SAND, True); g = k.moved(f, .22); rnd = np.random.default_rng(1913); n = 11; w = F.L/n      # frieze with two rows of plain relief, scalloped top
    for h in (.0, 1.15, 2.35): k.box(g, 0, F.L, T+h-.1, T+h+.08, 0, .14, STONE, True)
    for h in (.22, 1.38):
        u = .5
        while u < F.L-.9: d = .28+.3*rnd.random(); k.box(g, u, u+d, T+h, T+h+.72, 0, .09, (.60, .55, .45)); u += d+.22
    for j in range(n):
        u = w*(j+.5); t = np.linspace(0, math.pi, 9); q = [(u+w*.47*math.cos(v), T+2.5+w*.52*math.sin(v)) for v in t]
        for (a, b), (c, d) in zip(q, q[1:]): k.tri(f(u, T+2.5, .2), f(a, b, .2), f(c, d, .2), SAND); k.tri(f(u, T+2.5, -.6), f(a, b, -.6), f(c, d, -.6), SAND); k.quad(f(a, b, -.7), f(c, d, -.7), f(c, d, .34), f(a, b, .34), STONE); k.beam(f(u, T+2.6, .24), f((a+u)/2, (b+T+2.5)/2, .24), .07, .06, RED)
    rose(k, f, m, T-2.6, .95, .1, (.24, .34, .52), SAND, 20, 6); k.box(f, m-5.1, m+5.1, 12.3, 12.7, 0, .4, SAND, True)
    for j in range(5): u = m+(j-2)*1.9; k.arch(f, u, 12.8, 1.35, 3.3, GLASS, SAND, .3, .1, 12, sill=False)
    for j in range(6): k.pillar(f, m+(j-2.5)*1.9, 12.7, 2.6, .2, .25, SAND, 8)
    k.box(f, m-5.4, m+5.4, 7.0, 7.4, 0, .35, SAND, True); k.box(f, m-5.4, m+5.4, 10.9, 11.3, 0, .35, SAND, True)
    for u in (-4., -2.2, 2.2, 4.): k.panel(f, m+u-.7, m+u+.7, 7.4, 10.9, .08, GLASS); [k.box(f, m+u+s*.88-.14, m+u+s*.88+.14, 7.4, 10.9, 0, .22, SAND) for s in (-1, 1)]; [k.box(f, m+u-.7, m+u+.7, h, h+.07, .08, .12, IRON) for h in (8.5, 9.7)]
    k.box(f, m-1.2, m+1.2, 7.4, 10.6, 0, .4, SAND, True); [k.arch(k.moved(f, .4), m+s*.5, 7.8, .85, 2.5, WHITE, STONE, .08, .05, 8) for s in (-1, 1)]; [k.arch(f, m+u, 11.3, .5, .7, SAND, STONE, .08, .2, 6, sill=False) for u in (-.9, -.3, .3, .9)]
    for u in (-5., 0, 5.): k.arch(f, m+u, 0, 2.4, 4.9, DARK, LIME, .5, .14, 14, pointed=True, sill=False)
    [k.panel(f, m+s*7.6-.45, m+s*7.6+.45, h, h+2.4, .06, GLASS) for s in (-1, 1) for h in (4., 8.4, 13.2)]
    for s in k.sides(P, y, 4):
        if s.o @ F.o > .9: continue
        k.box(s, 0, s.L, Y-.4, Y+.5, 0, .35, SAND, True); n = max(round(s.L/4.6), 1)
        for j in range(n): u = s.L*(j+.5)/n; k.arch(s, u, 9.5, 1.7, 6.5, GLASS, SAND, .22, bars=2); k.arch(s, u, 3., 1.5, 3.2, GLASS, SAND, .2)

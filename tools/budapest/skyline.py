"""Tall things and lines of the whole city: chimneys, water towers, tanks, silos, cooling towers, masts, floodlights, lookouts, cranes, pipes above
ground, sign gantries, and the power lines with their pylons and poles. Map data: t.json (mapdata.py).
prepare(final) takes tanks, chimneys and the like out of the houses; build(globals()) draws into props and writes wires.bin; masts(put) hands the
pylons and poles to streets.py, which bake_city.gd draws from prop_kit.gd (DIMS below must fit the models there).
Mapped: place, outline, kind, often height, material and voltage. Guessed: heights without a tag (a chimney 15 times as tall as wide), all shapes,
the type of a pylon (from voltage and number of cables), sag, height of pipes, boards on the gantries (no text). Left out: what is made by hand elsewhere."""
import json, math, re, clearway
from pathlib import Path
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.strtree import STRtree
from kit import Kit, Front
CONCRETE, LIGHT, BRICK, STEEL, ZINC, RED, WHITE, IRON, TIN, WOOD, ALU, BOARD, BOARD2 = (.66, .65, .62), (.78, .77, .74), (.56, .34, .26), (.50, .53, .54), (.68, .70, .71), (.66, .16, .12), (.86, .86, .84), (.16, .17, .18), (.80, .81, .80), (.46, .34, .22), (.72, .74, .75), (.10, .27, .55), (.07, .36, .24)
TAKE = {'storage_tank', 'silo', 'gasometer', 'chimney', 'water_tower', 'cooling_tower'}; SZAVA = 188139144; MASTS = {135593548, 40664440, 1110038812, SZAVA}      # radio towers mapped as houses
OLD = {120176561, 123837132, 264554446, 264554447, 1290473358, 1327035685, 1331402938, 994901383, 290164979}      # brick water towers
SVAB = (-7150, -1400, -4430, 570); LAKI = 4737127297      # masts there are drawn by svabhegy.py and szechenyi.py; the Lakihegy aerial lies outside the city, but is seen from it
# unit height, arms (sideways, height) of three wires in one circuit, of a circuit on one side of a double pylon, height of the earth wire
DIMS = dict(pylon1=(30., [(-3.6, 18.4), (3.0, 22.9), (3.6, 18.4)], None, 29.), pylon2=(30., [(-8.5, 20.), (0., 20.), (8.5, 20.)], None, 27.5), pylon3=(30., [(3.6, 15.9), (5.0, 19.9), (3.6, 23.9)], True, 30.), pole=(10.5, [(-.8, 10.0), (0., 10.6), (.8, 10.0)], None, 0.), lvpole=(8.5, [(0., 8.1)], None, 0.), portal=(12., [(-3.2, 10.6), (0., 10.6), (3.2, 10.6)], None, 0.))
taken, lines = globals().get('taken', []), {'masts': []}


def hand(memo=[]):      # everything other modules draw by hand
    if not memo: memo.append({int(k) for f in ('monuments', 'landmarks', 'castle', 'kissvab', 'sashegy', 'svabhegy', 'szechenyi', 'orom', 'citypark', 'gellert', 'island', 'arenas', 'ruins', 'stations', 'obuda', 'kobanya', 'southpest', 'ujpest', 'airport', 'eastpest', 'memento', 'southbuda') for k in re.findall(r'\b\d{5,}\b', Path(__file__).with_name(f+'.py').read_text())})
    return memo[0]
def num(v, d=None):
    m = re.match(r'\s*(\d+(?:[.,]\d+)?)', str(v or '')); return float(m[1].replace(',', '.')) if m else d
def dice(x, z): return np.random.default_rng((abs(int(x*2)), abs(int(z*2)), 40))


def prepare(final):
    taken.clear(); out = []
    for it in final:
        t, i = it['t'], it['id']; k = t.get('man_made'); k = 'cooling_tower' if t.get('tower:type') == 'cooling' else k or (t.get('building') if t.get('building') in TAKE else None)
        if not k and not it['part'] and it['g'].area < 70 and num(t.get('building:levels'), 0) >= 12: k = 'chimney'; t = {'height': str(round(num(t['building:levels'])*3.3))}      # nobody lives on so little ground
        if i in MASTS: k = k or 'tower'; t = {'tower:type': 'communication', **t}
        if (k in TAKE or i in MASTS) and i not in hand() and (num(t.get('building:levels'), 0) < 8) and not (k == 'gasometer' and it['g'].area > 1500): taken.append((i, dict(t, man_made=k), it['g']))
        else: out.append(it)
    if taken:
        T = STRtree([g for _, _, g in taken]); out = [it for it in out if not it['part'] or not len(T.query(it['g'].representative_point(), predicate='within'))]
    final[:] = out


def read(g):
    from smallways import ours, source
    P = lambda e: [g['proj'](a['lat'], a['lon']) for a in e.get('geometry') or [] if a]; W = ours(g, 30); shapely.prepare(W); E = json.loads((source(g)/'t.json').read_text())['elements']; have = {i for i, _, _ in taken}; hb = shapely.box(*SVAB); dots, ways = [], []
    for e in E:
        t, i = e['tags'], e['id']
        if i in have or i in hand(): continue
        if e['type'] == 'node':
            q = g['proj'](e['lat'], e['lon'])
            if (W.contains(Point(q)) or i == LAKI and g['CORE']) and not ('man_made' in t and t.get('man_made') != 'chimney' and hb.contains(Point(q))): dots.append((i, t, q))
        else:
            p = P(e)
            if len(p) > 1 and W.intersects(LineString(p)) and not ('power' not in t and hb.contains(Point(p[0]))): ways.append((i, t, p))
    return dots, ways


# ---------------------------------------------------------------- shapes
def tube(k, x, z, y, prof, col, n=16, lid=None):
    k.turned(x, z, y, prof, col, n)
    if lid: r, h = prof[-1]; c = [(x+r*math.cos(2*math.pi*i/n), y+h, z+r*math.sin(2*math.pi*i/n)) for i in range(n)]; [k.tri((x, y+h, z), c[i], c[(i+1) % n], lid) for i in range(n)]
def rail(k, x, z, y, r, n=16, h=1.1, col=IRON):
    for v in (h*.55, h): k.turned(x, z, y+v, [(r, 0), (r, .06)], col, n)
    for i in range(0, n, 2): a = 2*math.pi*i/n; p = (x+r*math.cos(a), z+r*math.sin(a)); k.beam((p[0], y, p[1]), (p[0], y+h, p[1]), .05, .05, col, (1, 0, 0))
def warn(k, x, z, y, h, r):
    """red lamps for aircraft at the top of what is higher than 45 m, from 100 m on also half way up"""
    if h >= 45: k.g['LIGHTS'] += [(x+s*(r+.4), y+v, z, .9, 2, .18) for v in ((h+.6, h*.5) if h > 100 else (h+.6,)) for s in (-1, 1)]
def chimney(k, x, z, y, h, r, stuff='', bare=0.):
    """bare: height hidden in a house"""
    warn(k, x, z, y, h, r*.7); brick = stuff in ('brick', 'masonry') or not stuff and h < 45 and r > .6; metal = stuff in ('metal', 'steel') or not stuff and r < .6; n = 20 if r > 2 else 12 if r > .6 else 8; top = r*(.62 if h > 50 else .72) if not metal else r; col = BRICK if brick else ZINC if metal else CONCRETE; R = lambda v: r+(top-r)*min(v/h, 1)**(.8 if h > 50 else 1.)
    if h > 60:      # warning bands for aircraft in the upper part
        m = h*.62; tube(k, x, z, y-.5, [(R(v), v+.5) for v in np.linspace(0, m, 6)], col, n); B = np.linspace(m, h, 8)
        for i, (a, b) in enumerate(zip(B, B[1:])): tube(k, x, z, y, [(R(a), a), (R(b), b)], WHITE if i % 2 else RED, n)
        for v in (h*.45, h*.72, h-2.5): tube(k, x, z, y+v, [(R(v), 0), (R(v)+1.1, 0), (R(v)+1.1, .15), (R(v), .15)], IRON, n); rail(k, x, z, y+v+.15, R(v)+1.05, n)
    else:
        tube(k, x, z, y-.5, [(R(v), v+.5) for v in np.linspace(0, h, 4)], col, n)
        if brick: tube(k, x, z, y+h-1.4, [(top*1.02, 0), (top*1.22, .5), (top*1.22, 1.2), (top*1.05, 1.5)], (.48, .29, .22), n); tube(k, x, z, y-.3, [(r*1.25, 0), (r*1.25, min(3., h*.12)), (r*1.02, min(3.6, h*.15))], col, 8 if r > 1 else 4)
        if metal: [tube(k, x, z, y+v, [(r, 0), (r*1.12, .05), (r*1.12, .2), (r, .25)], STEEL, n) for v in np.arange(max(bare, 0)+4, h, 6.)]
    q = 2*math.pi/n; c = [(x+top*.86*math.cos(q*i), y+h-.35, z+top*.86*math.sin(q*i)) for i in range(n)]; [k.tri((x, y+h-.35, z), c[i], c[(i+1) % n], (.06, .06, .06)) for i in range(n)]; tube(k, x, z, y+h-.4, [(top*.86, 0), (top*.86, .4), (top, .4)], (.25, .24, .23), n)
    if h > 18: a = dice(x, z).uniform(0, 6.28); [k.beam((x+math.cos(a+s)*(R(0)+.25), y+2.5+bare, z+math.sin(a+s)*(R(0)+.25)), (x+math.cos(a+s)*(top+.25), y+h, z+math.sin(a+s)*(top+.25)), .07, .07, IRON) for s in (-.25/r, .25/r)]


def water(k, x, z, y, h, R, i, t):
    old = i in OLD or t.get('material') == 'brick' or (num(t.get('start_date'), 9999) < 1935)
    if old:
        plaster = t.get('material') != 'brick' and i % 2 == 0; wall = (.74, .68, .56) if plaster else BRICK; n = 16; s = h*.66; r = R*.80
        tube(k, x, z, y-.5, [(r*1.08, 0), (r*1.08, 1.6), (r, 1.7), (r*.9, s+.5)], wall, n); tube(k, x, z, y+s, [(r*.9, 0), (R, h*.05), (R, h*.24), (R*1.08, h*.25)], (.80, .75, .65) if not plaster else (.62, .55, .44), n); tube(k, x, z, y+s+h*.25, [(R*1.12, 0), (R*.28, h*.075), (R*.24, h*.075), (R*.24, h*.095), (.05, h*.115)], (.36, .37, .37), n)
        for a in np.arange(8)*math.pi/4:
            d = (math.cos(a), math.sin(a)); f = lambda q, v: Front((x+d[0]*(q*math.cos(math.pi/n))-d[1]*0, z+d[1]*q*math.cos(math.pi/n)), (-d[1], d[0]), 1., y, d)
            for v in np.arange(3., s-3, 5.5): q = r*(1-.1*v/s); F = f(q, v); F.a = F.a-F.d*0; k.arch(F, 0, v, .9, 2., t=.18, e=.12, n=5, sill=False)
            F = f(R, 0); k.window(F, 0, s+h*.10, .9, h*.08, t=.1, e=.05)
    elif R > 5.5:      # a concrete cup on a shaft
        r = max(R*.27, 2.6); a, b, c = (h*.60, h*.80, h*.95) if R < 12 else (h*.56, h*.80, h*.95); n = 32
        tube(k, x, z, y-.5, [(r*1.25, 0), (r*1.02, h*.08), (r, a+.5)], CONCRETE, n); tube(k, x, z, y+a, [(r, 0), (r+(R-r)*.32, (b-a)*.45), (R, b-a)], LIGHT, n); tube(k, x, z, y+b, [(R, 0), (R*1.01, .3), (R*1.01, c-b), (R*.97, c-b+.5)], LIGHT, n); tube(k, x, z, y+c+.5, [(R*.97, 0), (r*1.1, h*.03), (r*1.1, h*.03+2.6)], (.52, .53, .53), n, (.45, .46, .46)); rail(k, x, z, y+c+.4, R*.95, 32)
        for v in range(24): q = 2*math.pi*v/24; k.beam((x+math.cos(q)*r, y+a, z+math.sin(q)*r), (x+math.cos(q)*R, y+b, z+math.sin(q)*R), .35, .5, CONCRETE)
        for v in np.arange(4, a-2, 7.): p = Front((x, z+r), (1, 0), 1, y, (0, 1)); k.panel(p, -.45, .45, v, v+1.6, .05, (.19, .24, .28))
    else:      # steel ball or drop on a tube, held by ropes
        r, b = .65, min(max(R*.9 if R > 1.5 else 3.4, 2.8), 4.2); c = h-b; tube(k, x, z, y-.4, [(1.5, 0), (1.5, 2.6), (r, 3.4), (r, c-b*.9)], TIN, 12); q = np.linspace(-1.2, 1.5708, 9); tube(k, x, z, y+c, [(r, -b*1.12)]+[(b*math.cos(a), b*math.sin(a)*(1.05 if a < 0 else .92)) for a in q], TIN, 18); rail(k, x, z, y+h-b*.12, .8, 8, .9)
        for a in (.4, 2.5, 4.6): k.beam((x+math.cos(a)*h*.36, k.ground(x+math.cos(a)*h*.36, z+math.sin(a)*h*.36), z+math.sin(a)*h*.36), (x+math.cos(a)*r, y+c-b*1.2, z+math.sin(a)*r), .05, .05, IRON)
def tank(k, x, z, y, h, r, kind, col):
    n = 36 if r > 8 else 24 if r > 3 else 14
    if kind == 'silo': tube(k, x, z, y-.4, [(r, 0), (r, h+.4), (r*.45, h+.4+r*.42), (0, h+.4+r*.45)], col, n); [tube(k, x, z, y+v, [(r, 0), (r+.07, .04), (r+.07, .16), (r, .2)], tuple(c*.9 for c in col), n) for v in np.arange(2.4, h, 2.4)]
    else:
        tube(k, x, z, y-.4, [(r, 0), (r, h+.4), (r*.55, h+.4+r*.10), (0, h+.4+r*.13)], col, n); [tube(k, x, z, y+v, [(r, 0), (r+.12, .02), (r+.12, .14), (r, .16)], tuple(c*.88 for c in col), n) for v in (h*.5, h-.25)]
    if r > 3 and h > 5:
        rail(k, x, z, y+h, r-.1, n); m = int(h/.5); a0 = dice(x, z).uniform(0, 6.28)      # stairs winding up the wall
        for i in range(m): a = a0+i*.75/(r+.4); p = (x+math.cos(a)*(r+.45), z+math.sin(a)*(r+.45)); k.beam((p[0]-math.sin(a)*-.4, y+i*.5, p[1]-math.cos(a)*.4), (p[0]+math.sin(a)*-.4, y+i*.5, p[1]+math.cos(a)*.4), .8, .06, STEEL)
        c = [(x+math.cos(a0+i*.75/(r+.4))*(r+.85), y+i*.5+1., z+math.sin(a0+i*.75/(r+.4))*(r+.85)) for i in range(0, m, 4)]; [k.beam(p, q, .05, .05, IRON) for p, q in zip(c, c[1:])]
def cooling(k, x, z, y, h, r): v = np.linspace(0, 1, 10); tube(k, x, z, y, [(r*(.62+.38*((.72-u)/.72)**2), u*h) for u in v], LIGHT, 32); tube(k, x, z, y+h, [(r*.68, 0), (r*.58, 0), (r*.55, -2.)], CONCRETE, 32)


def lattice(k, x, z, y, h, b, top, col=None, sides=4):
    """steel frame, b wide at its foot and top wide at its head; red and white if tall"""
    n = max(int(h/max((b+top)*.55, 1.3)), 3); n = min(n, 26); w = lambda f: (top+(b-top)*(1-f)**1.35)/2*1.414; P = lambda f: [(x+math.cos(a)*w(f), y+h*f, z+math.sin(a)*w(f)) for a in np.arange(sides)*2*math.pi/sides+.785]; th = .07+h*.0016
    for a in P(0): k.beam((a[0], y-.6, a[2]), (a[0], y+.35, a[2]), .5+h*.008, .5+h*.008, CONCRETE, (1, 0, 0))
    for j in range(n):
        A, B = P(j/n), P((j+1)/n); c = col or ((RED if (j*7//n) % 2 == 0 else WHITE) if h > 45 else STEEL)
        for i in range(sides): i2 = (i+1) % sides; k.beam(A[i], B[i], th, th, c, (1, 0, 0)); k.beam(*((A[i], B[i2]) if j % 2 else (A[i2], B[i])), th*.55, th*.55, c); k.beam(B[i], B[i2], th*.55, th*.55, c)
    return w(1)
def aerials(k, x, z, y, r, n=3, a0=0., h=1.9, col=WHITE):      # panels of a telephone mast
    for i in range(n): a = a0+2*math.pi*i/n; p = (x+math.cos(a)*(r+.35), z+math.sin(a)*(r+.35)); k.beam((p[0], y, p[1]), (p[0], y+h, p[1]), .28, .14, col, (math.cos(a), 0, math.sin(a))); k.beam((x+math.cos(a)*r*.6, y+h*.5, z+math.sin(a)*r*.6), (p[0], y+h*.5, p[1]), .06, .06, STEEL)
def dish(k, x, z, y, a, r=.6, off=.5): d = np.array([math.cos(a), math.sin(a)]); c = np.array([x, z])+d*off; s = np.array([-d[1], d[0]]); R = [(c[0]+s[0]*r*math.cos(q), y+r*math.sin(q), c[1]+s[1]*r*math.cos(q)) for q in np.arange(12)*math.pi/6]; m = (c[0]-d[0]*.25, y, c[1]-d[1]*.25); [k.tri(m, R[i], R[(i+1) % 12], WHITE) for i in range(12)]; [k.tri((c[0]+d[0]*.02, y, c[1]+d[1]*.02), R[i], R[(i+1) % 12], (.74, .74, .72)) for i in range(12)]
def radio(k, x, z, y, h, i, t, roof=False):
    q = dice(x, z); warn(k, x, z, y, h, .5)
    if i == LAKI:      # the cigar of 1933, narrow at both ends, 314 m, held by ropes at its waist
        m = h*.5; A = lambda v: 1.2+6.3*(1-abs(v/m-1)) if v < h-28 else .5; V = [*np.linspace(0, h-28, 31), h]; c = lambda v: [(x+math.cos(a)*A(v)*1.41, y+v, z+math.sin(a)*A(v)*1.41) for a in np.arange(4)*math.pi/2+.785]
        for j, (a, b) in enumerate(zip(V, V[1:])):
            for s in range(4): p, r = c(a), c(b); col = RED if j//3 % 2 == 0 else WHITE; k.beam(p[s], r[s], .5, .5, col, (1, 0, 0)); k.beam(p[s], r[(s+1) % 4], .28, .28, col); k.beam(r[s], r[(s+1) % 4], .28, .28, col)
        for a in np.arange(8)*math.pi/4: k.beam((x+math.cos(a)*150, y, z+math.sin(a)*150), (x+math.cos(a)*9, y+m, z+math.sin(a)*9), .16, .16, IRON)
        return 'aerial of Lakihegy'
    if roof: k.beam((x, y-.3, z), (x, y+h, z), .16, .16, ZINC, (1, 0, 0)); aerials(k, x, z, y+h-2.2, .15, 3, q.uniform(0, 2)); q.random() < .4 and dish(k, x, z, y+h*.45, q.uniform(0, 6.28), .35, .3); return 'roof masts'
    if i == SZAVA:      # a thin shaft, decks one above the other from 100 to 120 m as mapped
        tube(k, x, z, y-.5, [(4.6, 0), (3.8, 14), (3.4, 121)], LIGHT, 24, LIGHT); k.beam((x, y+120, z), (x, y+131, z), .5, .5, RED, (1, 0, 0))
        for v in np.arange(100, 121, 5.): tube(k, x, z, y+v-1.4, [(3.4, 0), (9.6, 1.2), (9.6, 1.7), (3.4, 1.7)], CONCRETE, 28); rail(k, x, z, y+v+.3, 9.5, 28); [dish(k, x, z, y+v+2., a, .8+.7*q.random(), 8.6) for a in q.uniform(0, 6.28, 7 if v < 119 else 3)]
        return 'radio towers'
    if i in MASTS and h > 60:      # concrete shaft with decks for dishes
        r = 3.4 if h < 100 else 4.2; s = h*.72; tube(k, x, z, y-.5, [(r*1.3, 0), (r, h*.12), (r*.85, s+.5)], LIGHT, 20)
        for j, v in enumerate(np.linspace(s*.62, s, 5 if h > 100 else 3)): R = r+3.4; tube(k, x, z, y+v-.5, [(r*.85, -.8), (R, 0), (R, .4), (r*.85, .4)], CONCRETE, 20); rail(k, x, z, y+v-.1, R-.1, 20); [dish(k, x, z, y+v+1.4, a, .9+.5*q.random(), R-.6) for a in q.uniform(0, 6.28, 6)]
        B = np.linspace(s, h, 8); [tube(k, x, z, y, [(1.5*(1-.09*j), a), (1.5*(1-.09*(j+1)), b)], RED if j % 2 == 0 else WHITE, 10) for j, (a, b) in enumerate(zip(B, B[1:]))]; return 'radio towers'
    lat = t.get('man_made') != 'mast' or h > 45 or t.get('tower:construction') == 'lattice'
    if t.get('tower:construction') in ('freestanding', 'monopole') and h < 45: lat = False
    if lat and h > 85:      # slim, held by ropes
        w = lattice(k, x, z, y, h, 1.3, 1.3)
        for a in np.arange(3)*2.0944+q.uniform(0, 2):
            for f in (.35, .65, .95): e = (x+math.cos(a)*h*.45, z+math.sin(a)*h*.45); k.beam((e[0], k.ground(*e), e[1]), (x, y+h*f, z), .06, .06, IRON)
    elif lat: w = lattice(k, x, z, y, h, max(h*.10, 1.6), .9)
    else: w = .3; tube(k, x, z, y-.3, [(.32+h*.012, 0), (.26, h+.3)], ZINC, 10); [tube(k, x, z, y+v, [(.3, 0), (1.3, 0), (1.3, .1), (.3, .1)], STEEL, 10) for v in (h-4.4, h-1.2)]; w = .9
    if t.get('tower:type') in ('communication', None):
        aerials(k, x, z, y+h-2.4, w, 3 if h < 60 else 4, q.uniform(0, 2)); aerials(k, x, z, y+h-5.6, w+.1, 3, q.uniform(0, 2)); [dish(k, x, z, y+h*v, q.uniform(0, 6.28), .5, w+.2) for v in q.uniform(.6, .82, 3)]; k.beam((x, y+h, z), (x, y+h+2.5, z), .06, .06, IRON, (1, 0, 0))
        k.box(Front((x+w+1.5, z), (1, 0), 1, y), 0, 2.6, -.2, 2.5, -1.1, 1.1, (.70, .71, .68), True)
    return 'radio masts'
def flood(k, x, z, y, h, aim):
    """a pole with floodlights: towards the pitch, or all round over a yard"""
    tube(k, x, z, y-.3, [(.14+h*.009, 0), (.10+h*.002, h+.3)], ZINC, 8)
    if aim is not None:
        d = np.array(aim)-(x, z); d = d/max(np.hypot(*d), .1); f = Front((x-d[1]*0, z), (-d[1], d[0]), 1, y, d); m = 3 if h > 20 else 2; w = 1.5 if h > 20 else 1.
        for j in range(m): v = h-.3-j*.75; k.box(f, -w, w, v-.05, v+.05, -.05, .05, STEEL, True); [k.box(f, u-.24, u+.24, v-.28, v+.24, .08, .30, (.30, .31, .32), True) or k.panel(f, u-.2, u+.2, v-.24, v+.2, .31, (.93, .92, .84)) for u in np.linspace(-w+.3, w-.3, 4 if h > 20 else 3)]
    else:
        r = .8+h*.02; tube(k, x, z, y+h-.2, [(r-.1, 0), (r, 0), (r, .12), (r-.1, .12), (r-.1, 0)], STEEL, 12); [k.beam((x-math.cos(a)*r, y+h-.14, z-math.sin(a)*r), (x+math.cos(a)*r, y+h-.14, z+math.sin(a)*r), .06, .06, STEEL) for a in (0, 1.57)]
        for a in np.arange(8)*math.pi/4: d = (math.cos(a), math.sin(a)); f = Front((x+d[0]*r, z+d[1]*r), (-d[1], d[0]), 1, y, d); k.box(f, -.24, .24, h-.55, h-.1, -.05, .18, (.30, .31, .32), True); k.panel(f, -.2, .2, h-.5, h-.14, .19, (.93, .92, .84))
def lookout(k, x, z, y, h, w, col, roof=True):
    """an open tower of posts with stairs between its floors"""
    n = max(round(h/3.2), 1); s = h/n; C = [(x+a*w/2, z+b*w/2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for p in C: k.beam((p[0], y-.4, p[1]), (p[0], y+h+(2.4 if roof else 1.1), p[1]), .22, .22, col, (1, 0, 0))
    for j in range(1, n+1):
        v = y+j*s; f = Front((x-w/2, z-w/2), (1, 0), w, v, (0, 1)); k.box(f, 0, w if j == n else w*.55, -.18, 0, 0, w, tuple(c*.92 for c in col), True)
        for i in range(4): a, b = C[i], C[(i+1) % 4]; [k.beam((a[0], v+q, a[1]), (b[0], v+q, b[1]), .06, .1, col) for q in (.5, 1.)]; k.beam((a[0], v-s, a[1]), (b[0], v-.2, b[1]), .10, .10, col)
        k.beam((x+w*.2, v-s, z-w*.4 if j % 2 else z+w*.4), (x+w*.2, v-.1, z+w*.4 if j % 2 else z-w*.4), .8, .14, col)
    if roof: k.turned(x, z, y+h+2.4, [(w*.82, 0), (.05, w*.45)], (.34, .27, .20), 4, .785)
def belfry(k, x, z, y, h, w):
    C = [(a, b) for a in (-1, 1) for b in (-1, 1)]; [k.beam((x+a*w*.5, y-.3, z+b*w*.5), (x+a*w*.32, y+h*.78, z+b*w*.32), .24, .24, WOOD, (1, 0, 0)) for a, b in C]
    for v, r in ((h*.35, .43), (h*.76, .33)): [k.beam((x+a*w*r, y+v, z+b*w*r), (x+c*w*r, y+v, z+d*w*r), .16, .2, WOOD) for (a, b), (c, d) in ((C[0], C[1]), (C[1], C[3]), (C[3], C[2]), (C[2], C[0]))]
    k.turned(x, z, y+h*.78, [(w*.62, 0), (w*.16, h*.17), (.04, h*.30)], (.32, .22, .15), 4, .785); k.turned(x, z, y+h*.55, [(.34, 0), (.24, .16), (.18, .42), (.05, .5)], (.36, .28, .14), 10)
def crane(k, P, h, t):
    """gantry crane over a yard: P the outline of its track, drawn at one place along it"""
    r = P.minimum_rotated_rectangle; c = np.array(r.exterior.coords)[:4]; a, b = c[1]-c[0], c[2]-c[1]; L, W = np.hypot(*a), np.hypot(*b)
    if L < W: a, b, L, W, c = b, a, W, L, c[1:]
    a, b = a/L, b/W; W = min(W, 60); s = L*(.3+.4*dice(*c[0]).random()); o = c[0]+a*s; y = k.ground(*(o+b*W/2)); col = (.80, .62, .14)
    for w in (0., W):
        for u in (-4., 4.): p, q = o+b*w+a*u, o+b*w+a*u*.35; k.beam((p[0], y, p[1]), (q[0], y+h, q[1]), .6, .6, col, (1, 0, 0))
        p, q = o+b*w-a*5, o+b*w+a*5; k.beam((p[0], y+.6, p[1]), (q[0], y+.6, q[1]), .6, .8, col)
    for u in (-1.6, 1.6): p, q = o+a*u-b*min(W*.2, 8), o+a*u+b*(W+min(W*.2, 8)); k.beam((p[0], y+h+.8, p[1]), (q[0], y+h+.8, q[1]), .7, 1.6, col)
    p = o+b*W*.4; k.beam((p[0]-a[0]*2.4, y+h+2.2, p[1]-a[1]*2.4), (p[0]+a[0]*2.4, y+h+2.2, p[1]+a[1]*2.4), 3.2, 1.6, (.60, .62, .62)); k.beam((p[0], y+h, p[1]), (p[0], y+h*.45, p[1]), .1, .1, IRON, (1, 0, 0)); k.beam((p[0]-1.4, y+h*.45, p[1]), (p[0]+1.4, y+h*.45, p[1]), .5, .5, RED)
def harbour(k, x, z, y, h):      # a slewing crane on a portal
    q = dice(x, z); a = q.uniform(0, 6.28); d = (math.cos(a), math.sin(a)); col = (.36, .47, .52); [k.beam((x+s*3.4, y, z+u*3.4), (x+s*1.6, y+8, z+u*1.6), .5, .5, col, (1, 0, 0)) for s in (-1, 1) for u in (-1, 1)]; k.turned(x, z, y+8, [(2.6, 0), (2.6, .6), (1.7, .7), (1.7, 5.5)], col, 12)
    f = Front((x, z), d, 1, y+9, (-d[1], d[0])); k.box(f, -4.6, 1.8, 0, 3.4, -1.5, 1.5, (.70, .72, .70), True); [k.beam(f(1.4, 1., s), f(h*.85, h*.75, s*.3), .3, .4, col) for s in (-1., 1.)]; k.beam(f(-1, 3.4, 0), f(-1, 9., 0), .4, .4, col, (1, 0, 0)); k.beam(f(-1, 9., 0), f(h*.85, h*.75, 0), .12, .12, IRON); k.beam(f(h*.85, h*.75, 0), f(h*.85, 2., 0), .08, .08, IRON, (1, 0, 0))


# ---------------------------------------------------------------- lines on the ground
def pipes(k, g, L, t, roads):
    """above ground: heating pipes in pairs; they climb over streets on frames"""
    r = min(max(num(t.get('diameter'), 500)/2000, .12), .6); two = t.get('substance') in ('hot_water', 'heat', 'steam', None); col = ALU if two else (.74, .62, .20) if t.get('substance') == 'gas' else (.55, .57, .56); base = 4.8 if t.get('location') == 'overhead' else .75; l = LineString(L)
    if l.length < 4: return 0
    s = np.unique(np.concatenate([np.arange(0, l.length, 6.), [l.length], [l.project(Point(p)) for p in L]])); s = s[np.concatenate([[True], np.diff(s) > .4])]; Q = [np.array(l.interpolate(v).coords[0]) for v in s]; over = [base < 4 and len(roads.query(Point(q), predicate='dwithin', distance=6.5)) > 0 for q in Q]; H = [k.ground(*q)+(5.2 if o else base) for q, o in zip(Q, over)]
    for i, (a, b) in enumerate(zip(Q, Q[1:])):
        d = b-a; m = max(np.hypot(*d), 1e-3); n = np.array([-d[1], d[0]])/m; ha, hb = H[i], H[i+1]
        for e in ((-r*1.35, r*1.35) if two else (0,)):
            p, q = a+n*e, b+n*e; seg = [((*p, ha), (*q, hb))] if over[i] == over[i+1] else [((*p, ha), (*p, max(ha, hb))), ((*p, max(ha, hb)), (*q, max(ha, hb))), ((*q, max(ha, hb)), (*q, hb))]
            for u, v in seg:
                if abs(u[2]-v[2])+math.hypot(u[0]-v[0], u[1]-v[1]) > .05: pipe(k, (u[0], u[2], u[1]), (v[0], v[2], v[1]), r, col)
        y = k.ground(*a); hh = ha-r-y
        if i % 2 == 0 and hh > .2 and not len(roads.query(Point(a), predicate='dwithin', distance=.6)): [k.beam((*((a+n*e)[:1]), y-.2, (a+n*e)[1]), ((a+n*e)[0], ha-r, (a+n*e)[1]), .16 if hh > 2 else .3, .16 if hh > 2 else .3, STEEL if hh > 2 else CONCRETE, (1, 0, 0)) for e in ((-r*2, r*2) if hh > 2 else (0,))]; k.beam((*(a-n*r*3)[:1], ha-r-.08, (a-n*r*3)[1]), ((a+n*r*3)[0], ha-r-.08, (a+n*r*3)[1]), .16, .16, STEEL)
    return 1
def pipe(k, p, q, r, col, n=8):
    p, q = np.array(p, float), np.array(q, float); f = (q-p)/max(np.linalg.norm(q-p), 1e-6); u = np.cross(f, (0, 1, 0) if abs(f[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(f, u); R = [(u*math.cos(a)+v*math.sin(a))*r for a in np.arange(n)*2*math.pi/n]
    for i in range(n): a, b = R[i], R[(i+1) % n]; k.quad(*(tuple(w) for w in (p+a, p+b, q+b, q+a)), col)
def gantry(k, g, L, roads, rtree):
    """over a road: two posts, a truss and a blank board above each side that has traffic"""
    a, b = np.array(L[0]), np.array(L[-1]); W = np.hypot(*(b-a))
    if not 5 < W < 70: return 0
    d = (b-a)/W; ya, yb = k.ground(*a), k.ground(*b); y = max(max(ya, yb), max(k.ground(*(a+d*W*f)) for f in (.25, .5, .75))); top = y+6.6; o = np.array([d[1], -d[0]]); f = Front(a, d, W, top, o)
    for p, v in ((a, ya), (b, yb)): k.beam((p[0], v-.3, p[1]), (p[0], top+1.1, p[1]), .36, .36, ZINC, (1, 0, 0))
    for v in (0., 1.05):
        for e in (-.4, .4): k.beam(f(0, v, e), f(W, v, e), .12, .12, ZINC)
    n = max(round(W/1.3), 3); U = np.linspace(0, W, n+1)
    for i in range(n): [k.beam(*((f(U[i], 0, e), f(U[i+1], 1.05, e)) if i % 2 else (f(U[i], 1.05, e), f(U[i+1], 0, e))), .06, .06, ZINC) for e in (-.4, .4)]; k.beam(f(U[i], 0, -.4), f(U[i], 0, .4), .06, .06, ZINC)
    l = LineString([a, b]); m = 0
    for j in rtree.query(l, predicate='intersects'):
        r = roads[j]; p = l.intersection(r['l'])
        if p.is_empty: continue
        p = np.array(p.centroid.coords[0]); u = float((p-a) @ d); s = r['l'].project(Point(p)); q = np.array(r['l'].interpolate(min(s+2, r['l'].length)).coords[0])-np.array(r['l'].interpolate(max(s-2, 0)).coords[0]); w = min(max(r['w']*.62, 2.6), 9., 1.8*min(u, W-u)); main = r['k'] == 'main' and r['one'] and not r['n']      # motorways and slip roads: blue, others green
        for way in ((1,) if r['one'] else (1, -1)):
            e = -np.sign(q @ o)*way; c = u if r['one'] else u+(way*np.sign(q @ np.array([-d[1], d[0]])) or 1)*w*.3; h = .5*(w if r['one'] else w*.55); m += 1      # its face looks at the drivers
            lo, hi = sorted((e*.46, e*.56)); k.box(f, c-h, c+h, -.55, 1.75, lo, hi, (.60, .62, .63), True); k.panel(f, c-h+.05, c+h-.05, -.5, 1.7, e*.57, WHITE); k.panel(f, c-h+.12, c+h-.12, -.43, 1.63, e*.58, BOARD if main else BOARD2)
    return 1


# ---------------------------------------------------------------- power
def power(k, g, dots, ways, roads, R, houses):
    key = lambda p: (round(p[0], 2), round(p[1], 2)); far = g.get('far_ground') or k.ground; N = {key(q): dict(p=np.array(q, float), t=t, n=0, volt=0, cables=0, sides=[], arm=None) for _, t, q in dots if t.get('power') in ('tower', 'pole', 'portal')}; L = []
    for i, t, p in ways:
        if t.get('power') not in ('line', 'minor_line') or t.get('location') == 'underground': continue
        v = max([num(q, 0) for q in str(t.get('voltage', '')).split(';')] or [0]) or (132000 if t['power'] == 'line' else 22000 if num(t.get('cables')) == 3 else 0); c = int(num(t.get('cables'), 3)); L.append((i, v, c, p, t))
        for j, q in enumerate(p):
            if key(q) in N: a = N[key(q)]; a['n'] += .5 if j in (0, len(p)-1) else 1; a['volt'] = max(a['volt'], v); a['cables'] = max(a['cables'], c if v > 50000 else 0)
    rows = []; B = []; clear = clearway.streets(g['roads'])
    for a in N.values():      # a pole that the map puts into our carriageway moves to its edge
        if a['t']['power'] != 'pole': continue
        q = clear.post(*a['p'], .55)
        if q is None: a['gone'] = True      # no kerb near: only the wires stay
        elif not len(houses.query(Point(q), predicate='within')): a['p'] = np.array(q, float)
        else: a['gone'] = clear.near(Point(a['p']), .05).area > 0
    for a in N.values():
        t, v = a['t'], a['volt']; a['k'] = 'portal' if t['power'] == 'portal' else ('pylon2' if v >= 200000 else 'pylon3' if a['cables'] >= 6 or a['n'] >= 1.8 else 'pylon1') if t['power'] == 'tower' else 'pole' if v >= 1001 else 'lvpole'
        if t['power'] == 'pole' and v > 50000: a['k'] = 'pole'; a['H'] = 17.
        a['H'] = num(t.get('height')) or a.get('H') or {'pylon1': 26., 'pylon3': 29., 'pylon2': 40. if v > 300000 else 33.}.get(a['k'], DIMS[a['k']][0]); a['H'] = min(max(a['H'], 6.), 75.); a['s'] = a['H']/DIMS[a['k']][0]; a['y'] = far(*a['p'])
    for i, v, c, p, t in L:
        p = [np.array(q, float) for q in p]; hv = v > 50000; A = [N.get(key(q)) for q in p]; n = len(p); out = []; D = [(q-r)/max(np.hypot(*(q-r)), 1e-3) for r, q in zip(p, p[1:])]
        S = []
        for j in range(n): d = D[max(j-1, 0)]+D[min(j, n-2)]; d = d/max(np.hypot(*d), 1e-3) if np.hypot(*d) > .2 else D[max(j-1, 0)]; S.append(np.array([-d[1], d[0]]))
        for q, s in zip(A, S):
            if q is not None and q['arm'] is None: q['arm'] = s
        side = 1; lead = next((j for j, q in enumerate(A) if q and q['k'] == 'pylon3' and q['sides']), None)      # a second line on the same pylons takes their other side
        if lead is not None: side = -A[lead]['sides'][0]*(1 if S[lead] @ A[lead]['arm'] > 0 else -1)
        def fix(j):      # where the wires hang at this point
            q, s = A[j], S[j]
            if q is None: y = far(*p[j]); return [(p[j]+s*o, y+(10.5 if hv else 6.5)) for o in ((-3., 0., 3.) if hv else (-.5, 0., .5) if v > 1000 else (0.,))]
            u, pts, double, earth = DIMS[q['k']]; e = 1 if s @ q['arm'] > 0 else -1; m = q['s']
            if double:
                if side*e not in q['sides']: q['sides'].append(side*e)
                R = [(q['p']+q['arm']*side*e*o*m, q['y']+h*m) for o, h in pts]
                if c >= 6: R += [(q['p']-q['arm']*side*e*o*m, q['y']+h*m) for o, h in pts]
            else: R = [(q['p']+q['arm']*e*o*m, q['y']+h*m) for o, h in pts]
            if hv and q['k'][:5] == 'pylon': R.append((q['p'], q['y']+earth*m))
            return R
        F = [fix(j) for j in range(n)]
        for j in range(n-1):
            a, b = F[j], F[j+1]; w = float(np.hypot(*(p[j+1]-p[j])))
            if w < 3 or w > 900: continue
            m = min(len(a), len(b)); sag = min(w*w*.00011, 14.) if hv else min(w*.018, 1.6); parts = max(min(int(w/38), 10), 4) if hv else 4 if w > 30 else 3
            for (pa, ya), (pb, yb) in zip([a[int(q*len(a)/m)] for q in range(m)], [b[int(q*len(b)/m)] for q in range(m)]):
                f = np.linspace(0, 1, parts+1); X = pa[0]+(pb[0]-pa[0])*f; Z = pa[1]+(pb[1]-pa[1])*f; Y = ya+(yb-ya)*f-4*sag*f*(1-f); r = .016 if hv else .010 if v > 1000 else .018; rows += zip(X, Y, Z, X[1:], Y[1:], Z[1:], [r]*parts, [1. if hv else 0.]*parts)
        if hv and n > 1: B.append(LineString([tuple(q) for q in p]).buffer(13, quad_segs=2))
        elif v > 1000 and n > 1: B.append(LineString([tuple(q) for q in p]).buffer(3, quad_segs=1))
    lines['masts'] = []; count = {}
    for a in N.values():
        if a['k'] == 'portal' and not a['n'] or a.get('gone'): continue
        s = a['arm']; yaw = math.atan2(-s[1], s[0]) if s is not None else dice(*a['p']).uniform(0, 6.28); kind = 'trpole' if a['k'] == 'pole' and a['t'].get('transformer') and a['H'] < 14 else a['k']; stuff = a['t'].get('material', ''); kind = {'wood': 'lvwood', 'steel': 'lvsteel', 'metal': 'lvsteel'}.get(stuff, kind) if kind == 'lvpole' else 'polelat' if kind == 'pole' and (a['t'].get('structure') == 'lattice' or stuff in ('steel', 'metal')) and a['H'] < 14 else kind; count[kind] = count.get(kind, 0)+1
        lines['masts'].append((kind, float(a['p'][0]), float(a['p'][1]), yaw, float(a['y']), float(a['s'])))
    np.asarray(rows, np.float32).reshape(-1, 8).tofile(g['OUT']/'wires.bin'); return B, count, len(rows)
def masts(put): [put(k, x, z, yaw, y, scale=s) for k, x, z, yaw, y, s in lines['masts']]


def build(g):
    k = Kit(g); dots, ways = read(g); made = {}; count = lambda n: made.__setitem__(n, made.get(n, 0)+1); H = [it['g'] for it in g['kept']]; T = STRtree(H); top = lambda p: max([g['rec'][j]['y']+g['rec'][j]['h']+.5*g['rec'][j]['rh'] for j in T.query(p, predicate='within')], default=None)
    roads = [dict(r, l=LineString(np.reshape(r['p'], (-1, 2)))) for r in g['roads'] if len(r['p']) >= 4]; R = STRtree([r['l'] for r in roads]); wide = STRtree([r['l'].buffer(r['w']/2, quad_segs=1) for r in roads])
    from smallways import source
    pitch = [g['proj'](np.mean([a['lat'] for a in e['geometry'] if a]), np.mean([a['lon'] for a in e['geometry'] if a])) for e in json.loads((source(g)/'u.json').read_text())['elements'] if e['tags'].get('leisure') in ('pitch', 'track') and e.get('geometry')]; PT = STRtree([Point(p) for p in pitch])
    things = [(i, t, P) for i, t, P in taken]+[(i, t, Polygon(p) if len(p) > 3 else Point(p[0])) for i, t, p in ways if 'man_made' in t and t['man_made'] not in ('gantry', 'pipeline', 'goods_conveyor')]+[(i, t, Point(q)) for i, t, q in dots if 'man_made' in t]; seen = []
    for i, t, P in things:
        m = t['man_made']; c = P.centroid; x, z = c.x, c.y; area = P.area; r = math.sqrt(area/math.pi) if area else 0; h = num(t.get('height')); y = k.ground(x, z); tt = t.get('tower:type'); roof = top(c) if i not in {q[0] for q in taken} else None; stuff = t.get('material', '')
        if t.get('location') == 'underground': continue
        if m == 'chimney':
            if any(math.hypot(x-a, z-b) < 1.2 for a, b in seen): continue
            seen.append((x, z)); r = r or (.35 if roof else .8)
            if roof: h = max(h or 0, roof-y+(6 if r < 1 else 12))
            chimney(k, x, z, y, h or min(max(r*30, 14), 120), r, stuff, (roof or y)-y); count('chimneys')
        elif m == 'water_tower':
            if num(t.get('building:levels'), 0) > 8 or roof and not area: continue
            water(k, x, z, y, h or (34 if area > 100 else 28), r, i, t); count('water towers')
        elif m in ('storage_tank', 'silo', 'gasometer') and (area or not roof):
            b = P.minimum_rotated_rectangle if area else None; q = np.array(b.exterior.coords) if area else None; long = area and max(np.hypot(*(q[1]-q[0])), np.hypot(*(q[2]-q[1]))) > 1.7*min(np.hypot(*(q[1]-q[0])), np.hypot(*(q[2]-q[1])))
            r = r or 2.; col = (CONCRETE if stuff == 'concrete' or r > 5 else ZINC) if m == 'silo' else TIN if i % 3 else (.72, .76, .74)
            if long:      # a lying tank
                e = [np.hypot(*(q[1]-q[0])), np.hypot(*(q[2]-q[1]))]; j = int(e[1] > e[0]); d = (q[j+1]-q[j])/e[j]; w = min(e)/2; l = max(e)/2-w*.3; a, b = np.array([x, z])-d*l, np.array([x, z])+d*l; pipe(k, (a[0], y+w+.5, a[1]), (b[0], y+w+.5, b[1]), w, col, 16); [pipe(k, (v[0], y+w+.5, v[1]), (v[0]+s*d[0]*w*.3, y+w+.5, v[1]+s*d[1]*w*.3), w*.8, col, 16) for v, s in ((a, -1), (b, 1))]; [k.beam((v[0]-d[1]*w*.8, y+.3, v[1]+d[0]*w*.8), (v[0]+d[1]*w*.8, y+.3, v[1]-d[0]*w*.8), .4, .9, CONCRETE) for v in (a*.75+b*.25, a*.25+b*.75)]
            else: tank(k, x, z, y, h or (min(max(r*4.2, 9), 34) if m == 'silo' else min(max(r*1.3, 4), 16)), r, m, col)
            count('tanks and silos')
        elif m == 'cooling_tower': cooling(k, x, z, y, h or r*3.4, r); count('cooling towers')
        elif m == 'flare': chimney(k, x, z, y, h or 10, .25, 'metal'); count('flares')
        elif m == 'crane':
            if area > 40: crane(k, P, h or 14, t)
            else: harbour(k, x, z, y, h or 24)
            count('cranes')
        elif m == 'antenna' or roof and m in ('mast', 'tower', 'communications_tower') and not area and tt in ('communication', None, 'siren') and i not in MASTS:
            if roof: radio(k, x, z, roof-.4, min(h or 6, 9), i, t, True); count('roof masts')
        elif roof: continue      # church towers and the like belong to their house
        elif tt in ('bell_tower',): belfry(k, x, z, y, min(h or 8.5, 24), min(max(2*r*.8, 2.2), 5.)); count('belfries')
        elif tt in ('observation', 'watchtower') and (area or not h or h < 60):
            H_ = h or (5.5 if tt == 'watchtower' or not area else 11); small = tt == 'watchtower' or H_ < 7
            lookout(k, x, z, y, H_-(2 if small else 3), 2.2 if small else min(max(math.sqrt(area)*.9, 3.), 6.5), (.84, .85, .84) if t.get('colour') == 'white' else ZINC if stuff in ('steel', 'metal') else WOOD); count('lookouts')
        elif tt == 'lighting' or m == 'mast' and tt is None and not h:
            j = PT.query_nearest(Point(x, z), max_distance=75, all_matches=False); aim = pitch[int(j[0])] if len(j) else None; flood(k, x, z, y, min(h or (16 if m == 'mast' else 25), 45), aim); count('floodlights')
        elif tt == 'siren': flood(k, x, z, y, h or 11, None); count('sirens')
        elif tt == 'advertising' or t.get('mast:type') == 'advertising':
            H_ = h or 18; tube(k, x, z, y-.4, [(.55, 0), (.45, H_-3)], WHITE, 12); f = Front((x, z), (1, 0), 1, y, (0, 1))
            for a in np.arange(3)*2.0944: d = (math.cos(a), math.sin(a)); f = Front((x+d[0]*1.1, z+d[1]*1.1), (-d[1], d[0]), 1, y, d); k.box(f, -1.9, 1.9, H_-4, H_, 0, .25, ((.80, .22, .16), (.16, .36, .60), (.86, .70, .20), (.20, .48, .32))[i % 4], True)
            count('advertising masts')
        elif m in ('mast', 'tower', 'communications_tower') and tt in ('communication', None, 'radar') and not (m == 'tower' and tt is None): count(radio(k, x, z, y, h or (40 if m != 'mast' else 32), i, t))
        elif m == 'obelisk': k.turned(x, z, y-.2, [(1.1, 0), (1.1, .9), (.7, .9), (.6, 1.), (.38, (h or 6)), (0, (h or 6)+.6)], (.70, .66, .58), 4, .785); count('obelisks')
    for i, t, p in ways:
        if t.get('man_made') == 'pipeline' or t.get('man_made') == 'goods_conveyor': pipes(k, g, p, t, wide) and count('pipes')
        elif t.get('man_made') == 'gantry' and 'railway' not in t: gantry(k, g, p, roads, R) and count('sign gantries')
    B, poles, n = power(k, g, dots, ways, roads, R, T); g['NOTREES'] = shapely.union_all([g.get('NOTREES') or Polygon(), *B]); print('tall things', made, 'poles', poles, 'wire pieces', n)

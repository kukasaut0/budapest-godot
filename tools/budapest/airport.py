"""Liszt Ferenc Airport: Terminals 2A and 2B, the hall between them, both piers, the control tower, Terminal 1 with its two stone towers, the hangar doors, parked aircraft, jet bridges, ground vehicles, painted lines, the aircraft museum. Blocks +11+5, +11+6, +12+5, +12+6, +13+6 and their neighbours.
Mapped: all outlines, heights of the terminals (18-20 m) and of the control tower (53 m), stands, jet bridges, runways, taxiways, the masts, the museum's fence.
From free photographs, only looked at: the leaning grey band and the roof lights of the terminals, the curved roof and glass walls of the hall, the control tower's block between two shafts with the white ball, Terminal 1's loggias and mushroom cabins, the museum's row of old airliners.
Guessed: storeys and backs, which stands are taken, all colours of the aircraft (no real airline's), the ground vehicles, hangar heights, the size of the painted signs (international rules), the order of the museum's aircraft."""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
import airplan
from kit import Front, Kit, DARK, STONE, WHITE
from outerpest import area, disc, frame
from obuda import prism
from rozsadomb import around, pieces
from southpest import open_side
T2A, T2B, SKY, PIER, PIERB, TOWER, T1 = 103133665, 103133681, 105583453, 218271823, 605546957, 105587196, 8557242
PLAIN = {T2A, T2B, SKY, PIER, PIERB, TOWER, T1}
FRONT = {T2A: ((15623.3, 7161.3), (15544.2, 7161.1)), T2B: ((15469.3, 7245.8), (15472.2, 7311.7)), SKY: ((15544.2, 7161.1), (15466.6, 7243.4)), PIER: ((15654.3, 6884.), (15899.4, 7110.)), PIERB: ((15367.6, 7278.4), (15186.9, 7112.)), TOWER: ((15213.4, 6536.), (15189.7, 6560.8)), T1: ((12651.9, 6492.9), (12654.1, 6352.))}
ROUND = ((12735.4, 6450.6), (12735.5, 6402.))
METAL, SEAM, PANEL, TEAL, PANE, CONC, TAN = (.52, .53, .54), (.40, .41, .42), (.66, .67, .68), (.13, .27, .30), (.12, .17, .20), (.58, .57, .54), (.50, .43, .29)
BEIGE, RUBBLE, YELLOW, PAINT, RED = (.60, .53, .45), (.46, .38, .29), (.56, .43, .10), (.70, .70, .67), (.32, .14, .11)
near = lambda g, m=0: airplan.FIELD.intersects(g['WORLD'].buffer(m))
HANGAR = {}; HANGARS = {105703731, 105587199}; OLD = {105703712, 105587210, 105703722, 605030856, 188521247, 105587191}      # OLD: offices beside Terminal 1


# ---------------------------------------------------------------- on the map
def prepare(final):
    out = []; HANGAR.clear(); M = airplan.read(); F = M['field']; shapely.prepare(F); aprons = shapely.union_all(M['apron']+[l.buffer(9) for a, t, l, _ in M['lane']]) if any(F.contains(it['g'].centroid) for it in final[::7]) or any(it['id'] in PLAIN for it in final) else None
    for it in final:
        i, t, P = it['id'], it['t'], it['g']; at = aprons is not None and not it['part'] and F.contains(P.centroid)
        if at and i not in FRONT and (t.get('building') == 'hangar' or t.get('aeroway') == 'hangar' or i in HANGARS) and P.area > 500:
            h = 19. if P.area > 8000 else 14.5 if P.area > 2500 else 10.5; HANGAR[i] = aprons; out.append({**it, 't': {**t, 'building': 'hangar', 'height': str(h), 'roof:shape': 'flat', 'building:colour': '#b4b8ba', 'roof:colour': '#97988f' if i % 2 else '#a3a4a2'}}); continue
        if at and i not in FRONT and t.get('building') in ('yes', 'transportation', 'service') and 'height' not in t and P.area > 45: old = i in OLD; out.append({**it, 't': {**t, 'building': 'office' if old else 'industrial', **({'building:levels': '3', 'roof:shape': 'flat', 'building:colour': '#c0b29c'} if old else {})}}); continue      # sheds, workshops and freight halls, no blocks of flats
        if i not in FRONT: out.append(it); continue
        f = frame(*FRONT[i]); bare = {k: v for k, v in t.items() if not k.startswith(('building:l', 'height', 'roof:', 'building:m', 'building:c', 'min_h'))}; left = P
        def put(a, wall, **q):
            nonlocal left
            g = left.intersection(a) if a is not None else left; left = left.difference(a.buffer(.03)) if a is not None else Polygon()
            for s in pieces(g): out.append({**it, 'g': s, 'part': False, 't': {**bare, 'building': 'terminal', 'height': str(wall), 'roof:shape': 'flat', 'roof:height': '0', **{k.replace('_', ':'): v for k, v in q.items()}}})
        W = dict(building_colour='#b9bbbd', roof_colour='#a5a49f')
        if i in (T2A, T2B, PIER, PIERB): left = P.buffer(-2.7, join_style='mitre').buffer(2.7, join_style='mitre').intersection(P)      # the narrow arms are bridges on the upper floor
        if i == T2A: put(area(f, -30, 79.5, -36, 1), 14.4, **W); put(area(f, 98, 170, -90, -30), 8.2, **W); put(None, 10.8, **W)
        elif i == T2B: put(area(f, -10, 79, -36, 1), 14.4, **W); put(None, 10.8, **W)
        elif i in (PIER, PIERB): put(None, 9.6 if i == PIER else 8.8, **W)
        elif i == SKY: [put(area(f, -3, 118, e0, e1), h, **W) for e0, e1, h in ((-4.5, 1, 9.), (-11, -4.5, 13.6), (-81, -11, 16.))]; put(None, 10.8, **W)
        elif i == TOWER: W = dict(building_colour='#a3936f', roof_colour='#8e8d88'); put(area(f, 30, 45, -20, 2), 37.6, **W); put(area(f, -1, 7.5, -20, 2), 15.4, **W); left = Polygon()
        elif i == T1:
            W = dict(building_colour='#c0ae98', roof_colour='#8b8178'); [put(Point(p).buffer(5.25), 16.4, **W) for p in ROUND]
            put(area(f, 54, 85.5, -57, 2), 14.6, **W); put(area(f, 10, 114.6, -56., 2), 8.6, **W); put(area(f, 36.4, 97.5, -90, -55), 15., **W); put(None, 11.2, **W)
    final[:] = out


def clear(g): return airplan.MUSEUM if near(g) else Polygon()
def build(g):
    if not near(g, 60): return
    k = Kit(g); k.here = g['WORLD'].buffer(75); n0 = len(k.sink.v)
    for part in (terminals, hall, piers, tower, terminal1, hangars, paint, stands, museum): part(k)
    if len(k.sink.v) > n0: print('airport: tris', (len(k.sink.v)-n0)//3)
def foot(k, i, u=None, e=3.): f = frame(*FRONT[i]); f.y = k.ground(*f(f.L/2 if u is None else u, 0, e)[::2])-.05; return f


# ---------------------------------------------------------------- walls
def ribbon(k, s, u0, u1, y0, y1, e=.1, step=3., glass=PANE, bar=PANEL, rows=1):      # a band of glass with bars
    if u1-u0 < .6: return
    k.panel(s, u0, u1, y0, y1, e, glass); n = max(int(round((u1-u0)/step)), 1)
    for j in range(n+1): u = u0+(u1-u0)*j/n; k.panel(s, max(u-.07, u0), min(u+.07, u1), y0, y1, e+.05, bar)
    for j in range(1, rows): y = y0+(y1-y0)*j/rows; k.panel(s, u0, u1, y-.05, y+.05, e+.05, bar)
def free(k, i, P, r, least=2.5):
    for s in k.sides(P, r['y'], least, .05): yield s, open_side(k, i, s, P)
def deck(k, i, W, floors, step=3., base=CONC, gates=True):
    """a wing of the terminals: base with gates, bands of glass, a parapet and plant on the roof"""
    for P, r in k.at[i]:
        k.blank(r); H = r['h']; y = r['y']
        for s, low in free(k, i, P, r):
            if low < 4: k.panel(s, 0, s.L, 0, 4.3, .06, base); [k.panel(s, u-1.3, u+1.3, 0, 3., .1, DARK if int(u) % 3 else PANEL) for u in np.arange(5, s.L-4, 9.) if gates]
            for a, b in floors:
                if low < b < H: ribbon(k, s, .4, s.L-.4, max(a, low+.2), b, .1, step)
        k.cornice(P, y+H-.45, .5, .18, W)
        if P.area > 900: roof(k, P, y+H, int(P.area))
def roof(k, P, y, seed, col=METAL):      # air handling units
    rng = np.random.default_rng(seed); a, b, c, d = P.bounds; m = P.buffer(-6); ax = max(k.sides(P), key=lambda s: s.L)
    for x, z in zip(rng.uniform(a, c, int(P.area/160)+4), rng.uniform(b, d, 9999)):
        q = Front((x, z), ax.d, 1, y); L, w, h = rng.uniform(2, 6), rng.uniform(1.6, 3), rng.uniform(.9, 2.1)
        if m.contains(area(q, 0, L, 0, w)): k.box(q, 0, L, 0, h, 0, w, col if h < 1.6 else PANEL, True)


def terminals(k):
    for i in (T2A, T2B):
        if i not in k.at: continue
        f = foot(k, i); deck(k, i, PANEL, ((4.9, 7.5), (8.3, 10.1))); big = max(k.at[i], key=lambda q: (q[1]['h'] > 13, q[0].area)); P, r = big; y, H = r['y'], r['h']
        for s, low in free(k, i, P, r):
            if s.o @ f.o < .25: continue      # the side of the forecourt: glass, piers and the grey band that leans out
            k.panel(s, 0, s.L, 4.4, 9.5, .16, METAL); ribbon(k, s, .3, s.L-.3, 5.2, 9.2, .2, 2.4, TEAL, PANEL, 2); n = max(int(s.L/9.6), 1); [k.box(s, u-.6, u+.6, 0, 9.6, 0, .7, PANEL) for u in np.linspace(.6, s.L-.6, n+1)]
            m = 2*max(int(s.L/2.4), 1); q = lambda u, v, h: s(u, h, v)
            for j in range(m): a, b = s.L*j/m, s.L*(j+1)/m; k.quad(q(a, .8, 9.5), q(b, .8, 9.5), q(b, 2.4, 15.2), q(a, 2.4, 15.2), METAL if j % 2 else (.49, .50, .51))
            k.quad(q(0, 0, 9.5), q(s.L, 0, 9.5), q(s.L, .8, 9.5), q(0, .8, 9.5), SEAM); k.quad(q(0, 0, 15.2), q(s.L, 0, 15.2), q(s.L, 2.4, 15.2), q(0, 2.4, 15.2), PANEL)
            [k.quad(q(u, 0, 9.5), q(u, .8, 9.5), q(u, 2.4, 15.2), q(u, 0, 15.2), METAL) for u in (0, s.L)]
        # roof lights like gills: a sloping sheet with glass towards the forecourt
        m = P.buffer(-3.5)
        for u in np.arange(-24, 80, 11.5):
            for e in (-29, -19, -9):
                if m.contains(area(f, u, u+7.5, e, e+5.5)): t = y-f.y+H; prism(k, f.turned(u, 0, -1), [(e+5.5, t), (e+5.0, t+2.7), (e, t)], 0, -7.5, PANEL, METAL); k.quad(f(u+.4, t+.3, e+5.55), f(u+7.1, t+.3, e+5.55), f(u+7.1, t+2.4, e+5.15), f(u+.4, t+2.4, e+5.15), PANE)


def hall(k):
    if SKY not in k.at: return
    f = foot(k, SKY); y = f.y
    for P, r in k.at[SKY]: k.blank(r)
    for P, r in k.at[SKY]:
        if r['h'] < 13 and P.area > 1500: [ribbon(k, s, .4, s.L-.4, v, w, .1, 3.) for s, low in free(k, SKY, P, r) for v, w in ((4.9, 7.5), (8.3, 10.1)) if low < v]; k.cornice(P, r['y']+r['h']-.45, .5, .18, PANEL); roof(k, P, r['y']+r['h'], 51)
    top = [(2.6, 4.6), (3.7, 7.), (3.6, 9.6), (2.2, 12.4), (-.8, 15.2), (-5.5, 17.5), (-12, 19.), (-20, 19.7), (-32, 19.9), (-48, 19.5), (-64, 18.6), (-80, 17.4), (-91, 16.3)]
    wide = lambda e: (-1.6, 116.5) if e > -58 else (-1.6, 105.6)
    # white slatted shells and clear strips in turn on the curved side, a metal roof behind
    n = 11; U = []
    for j in range(n): a = 114.9*j/n; U += [(a, a+7.6, True), (a+7.6, 114.9*(j+1)/n, False)]
    for (e0, h0), (e1, h1) in zip(top, top[1:]):
        lo, hi = wide((e0+e1)/2)
        if e1 < -14: k.quad(f(lo, h0, e0), f(hi, h0, e0), f(hi, h1, e1), f(lo, h1, e1), (.50, .51, .53)); [k.quad(f(u, h0+.1, e0), f(u+.14, h0+.1, e0), f(u+.14, h1+.1, e1), f(u, h1+.1, e1), METAL) for u in np.arange(lo+3, hi, 5.8)]; continue
        for a, b, w in U:
            if not w: k.quad(f(a-.9, h0-.12, e0-.3), f(b-.9, h0-.12, e0-.3), f(b-.9, h1-.12, e1-.3), f(a-.9, h1-.12, e1-.3), TEAL); continue
            m = max(int(math.hypot(h1-h0, e1-e0)/.75), 1)
            for q in range(m): g = lambda v: (h0+(h1-h0)*v, e0+(e1-e0)*v); p, r_ = g(q/m), g((q+.72)/m); s_ = g((q+1)/m); k.quad(f(a-.9, *p), f(b-.9, *p), f(b-.9, *r_), f(a-.9, *r_), PANEL); k.quad(f(a-.9, *r_), f(b-.9, *r_), f(b-.9, *s_), f(a-.9, *s_), (.42, .45, .48))
    for u, w in ((-1.6, -1), (116.5, 1)):      # the edge of the roof, one metre thick
        for (e0, h0), (e1, h1) in zip(top, top[1:]):
            v = u if w < 0 or e1 > -58 else 105.6; k.quad(f(v, h0, e0), f(v, h1, e1), f(v, h1-1.1, e1), f(v, h0-1.1, e0), PANEL); k.quad(f(v, h0-1.1, e0), f(v, h1-1.1, e1), f(v-w*4, h1-1.1, e1), f(v-w*4, h0-1.1, e0), METAL)
    k.quad(f(-1.6, 16.3, -91), f(105.6, 16.3, -91), f(105.6, 15.8, -91), f(-1.6, 15.8, -91), PANEL); k.quad(f(-1.6, 15.8, -91), f(105.6, 15.8, -91), f(105.6, 16.2, -80), f(-1.6, 16.2, -80), METAL)
    # glass walls under it
    for s, e0, e1, cap in ((f.turned(-.1, 0, -1), 5, 81, True), (f.turned(115.3, 0, 1), 5, 57.5, False)):      # u of these runs from the forecourt inwards, or outwards
        hi = lambda v: np.interp(v, [-q[0] for q in top], [q[1] for q in top])-1.1; way = 1 if (np.array(s(1, 0, 0))-np.array(s(0, 0, 0)))[[0, 2]] @ -f.o > 0 else -1
        for v in np.arange(e0, e1, 3.): w = min(v+3., e1); k.quad(s(way*v, 5.2, .15), s(way*w, 5.2, .15), s(way*w, float(hi(w)), .15), s(way*v, float(hi(v)), .15), TEAL); b = sorted((way*v-.07, way*v+.07)); k.panel(s, *b, 5.2, float(hi(v)), .22, METAL)
        for h in (8.2, 11.2, 14.2): b = sorted((way*(e0+6), way*e1)); k.panel(s, *b, h-.05, h+.05, .22, METAL)
    back = Front(f(0, 0, -81.2)[::2], f.d, 104, y, -f.o); ribbon(k, back, .5, 103.5, 10.9, 16.2, .1, 3., TEAL, METAL, 2)
    back = Front(f(103.8, 0, -57.6)[::2], f.d, 11, y, -f.o); ribbon(k, back, .3, 11, 5.2, 16.6, .1, 3., TEAL, METAL, 4)
    ribbon(k, f, 0, 113, .3, 4.4, .25, 4., TEAL, PANEL); [k.pillar(f, u, 0, 4.7, .35, 2.9, PANEL, 8) for u in np.arange(3, 113, 10.45)]


def piers(k):
    for i in (PIER, PIERB):
        if i in k.at: deck(k, i, PANEL, ((4.9, 8.6 if i == PIER else 7.9),), 2.4)
    # the narrow arms of the mapped outlines: bridges on the upper floor
    for i in (T2A, T2B, PIER, PIERB):
        W = arms(i)
        for g in W:
            if not k.here.intersects(g): continue
            q = np.array(g.minimum_rotated_rectangle.exterior.coords); a, b = sorted((0, 1), key=lambda j: np.hypot(*(q[j+1]-q[j]))); w, L = (np.hypot(*(q[j+1]-q[j])) for j in (a, b)); p0, p1 = (q[a]+q[a+1])/2, (q[a+2]+q[(a+3) % 4])/2
            if L > 5: tube(k, [p0, p1], 5.1, 5.1, min(w, 4.2)); d = (p1-p0)/L; [k.box(Front(p0+d*v, d, 1, k.ground(*(p0+d*v))), -.35, .35, -.3, 4.9, -.8, .8, CONC, True) for v in np.arange(5, L-1, 12.)]
_ARMS = {}
def arms(i):
    if not _ARMS:
        import json, blocks
        for e in json.loads((blocks.MAP/'b.json').read_text())['elements']:
            if e['id'] in (T2A, T2B, PIER, PIERB): P = Polygon([blocks.proj(p['lat'], p['lon']) for p in e['geometry']]).buffer(0); _ARMS[e['id']] = [q for q in shapely.get_parts(P.difference(P.buffer(-2.7, join_style='mitre').buffer(2.75, join_style='mitre'))) if q.area > 14]
    return _ARMS[i]
def tube(k, pts, h0, h1, w=3.1, col=PANEL):      # a passenger bridge: box with a band of windows, floor at h0..h1 above the ground
    P = [np.array(p, float) for p in pts]; D = [0.]+list(np.cumsum([np.hypot(*(b-a)) for a, b in zip(P, P[1:])])); lev = lambda n: k.ground(*P[n])+h0+(h1-h0)*D[n]/max(D[-1], 1)
    for n, (a, b) in enumerate(zip(P, P[1:])):
        A, B = (a[0], lev(n)+1.35, a[1]), (b[0], lev(n+1)+1.35, b[1]); k.beam(A, B, w, 2.7, col); up = lambda q, v: (q[0], q[1]+v, q[2]); k.beam(up(A, .35), up(B, .35), w+.08, .8, PANE); k.beam(up(A, 1.38), up(B, 1.38), w+.2, .12, METAL)


def tower(k):
    if TOWER not in k.at: return
    f = foot(k, TOWER, 17, 8); T, H = 15.4, 37.6
    for P, r in k.at[TOWER]: k.blank(r); k.walls(P, r['y'], r['y']+r['h'], TAN, .05); [k.box(s, s.L/2-.5, s.L/2+.5, y, y+1.6, 0, .12, DARK) for s in k.sides(P, r['y'], 8.) for y in np.arange(6, r['h']-3, 7.4) if abs(s.o @ f.o) > .8]
    k.box(f, 0, 30.2, T, H, -17.4, -.2, (.60, .62, .64), True); q = area(f, 0, 30.2, -17.4, -.2); k.flat(q, f.y+T, SEAM); k.flat(q, f.y+H, CONC)
    for s in k.sides(q, f.y):      # nine storeys: dark glass between folded white panels
        for j in range(9):
            y = T+.5+j*2.42; ribbon(k, s, .2, s.L-.2, y+1.2, y+2.35, .06, 1.25, PANE if j % 3 else TEAL, PANEL); n = max(int(s.L/1.25), 1)
            for m in range(n): u = s.L*m/n; v = s.L/n; k.quad(s(u+.06, y, .1), s(u+v-.06, y, .1), s(u+v-.06, y+1.15, .34), s(u+.06, y+1.15, .34), (.70, .71, .72) if (m+j) % 4 else PANEL)
    k.balustrade(f, .3, 30, H, -.5, 1., SEAM, 1.5); c = f(16, 0, -8.8); x, z = c[0], c[2]; G = (.20, .33, .30); y = f.y+H
    k.turned(x, z, y, [(5.0, 0), (5.0, 1.9)], PANEL, 8, .39); k.turned(x, z, y, [(5.15, 1.9), (6.6, 5.1)], (.08, .13, .13), 8, .39); k.turned(x, z, y, [(6.6, 5.1), (7.2, 5.3), (7.1, 6.2), (3.2, 6.7), (3.2, 7.4)], G, 8, .39)
    for a in np.arange(8)*math.pi/4+.39: k.beam((x+5.2*math.cos(a), y+1.9, z+5.2*math.sin(a)), (x+6.65*math.cos(a), y+5.2, z+6.65*math.sin(a)), .22, .22, G)
    [k.turned(x, z, y, [(5.12+j*.0, .3+j*.38), (5.12, .5+j*.38)], SEAM, 8, .39) for j in range(4)]
    R = 3.85; b = y+7.0+R; k.turned(x, z, b, [(R*math.sin(a), -R*math.cos(a)) for a in np.linspace(.3, math.pi-.02, 7)], WHITE, 10)
    for u, e in ((2, -2), (28, -2), (3, -15)): p = f(u, H, e); k.beam(p, (p[0], p[1]+5, p[2]), .12, .12, SEAM)


def terminal1(k):
    if T1 not in k.at: return
    f = foot(k, T1); inside = Polygon([(12640, 6300), (12760, 6300), (12760, 6530), (12640, 6530)])
    for P, r in k.at[T1]:
        k.blank(r); y, H = r['y'], r['h']; c = P.centroid; stone = r['h'] > 15.5
        if stone: continue
        for s, low in free(k, T1, P, r, 1.6):
            if H > 14.8 and s.o @ f.o < -.8 and s.L > 8: loggias(k, s, H, low); continue
            if H > 14 and s.o @ f.o > .8 and s.L > 15: continue
            rows = (1.3, 5.2, 8.4) if H > 9 else (1.3, 5.2); n = max(int(s.L/2.7), 1); w = s.L/n
            if s.L > 3: [k.window(s, w*(j+.5), v, 1.5, 1.75, PANE, STONE, .14, .05) for j in range(n) for v in rows if v > low+.2]
        k.cornice(P, y+H-.3, .32, .3, STONE); k.walls(P, y, y+.7, RUBBLE, .06)
    # the hall towards the town: seven tall windows
    g = frame((12659.8, 6435.7), (12660.3, 6410.6), f.y)
    for u in range(7): v = (u+.5)*25.1/7; k.box(g, v-1.35, v+1.35, 5.2, 11.6, 0, .08, PANE); [k.panel(g, v+a-.05, v+a+.05, 5.2, 11.6, .14, BEIGE) for a in (-.45, .45)]; [k.panel(g, v-1.35, v+1.35, h-.05, h+.05, .14, BEIGE) for h in (7.3, 9.4)]; k.panel(g, v-1.4, v+1.4, .1, 3.2, .1, DARK)
    [k.box(g, u*25.1/7-.42, u*25.1/7+.42, 4.9, 12., 0, .5, STONE) for u in range(8)]; k.box(g, -.4, 25.5, 12., 12.6, 0, .6, STONE)
    # stone towers with a round cabin and a red and white mast
    for (x, z) in ROUND:
        y = k.ground(x, z)-.3; k.turned(x, z, y, [(3.5, 0), (3.35, 15.6)], RUBBLE, 18)
        for j in range(26): h = .3+j*.6; k.turned(x, z, y, [(3.56-.006*j, h), (3.55-.006*j, h+.07)], (.36, .30, .23), 18)
        k.turned(x, z, y, [(3.35, 15.), (4.4, 15.9), (6.3, 17.2), (6.5, 17.9), (6.5, 18.3), (5., 18.3)], STONE, 24); k.turned(x, z, y, [(4.8, 18.3), (4.8, 19.2)], BEIGE, 24); k.turned(x, z, y, [(4.75, 19.2), (4.75, 20.8)], (.10, .15, .17), 24); k.turned(x, z, y, [(5.6, 20.8), (5.7, 21.2), (5.2, 21.5), (.5, 21.9)], STONE, 24)
        [k.beam((x+4.8*math.cos(a), y+19.2, z+4.8*math.sin(a)), (x+4.8*math.cos(a), y+20.8, z+4.8*math.sin(a)), .16, .16, BEIGE) for a in np.arange(12)*math.pi/6]; [k.turned(x, z, y, [(6.35, 18.3+v), (6.35, 18.36+v)], SEAM, 24) for v in (.4, .8, 1.1)]
        for j in range(7): k.turned(x, z, y, [(.42-.03*j, 21.8+j*1.7), (.40-.03*j, 23.5+j*1.7)], RED if j % 2 == 0 else WHITE, 6)
def loggias(k, s, H, low):      # the side of the airfield: a concrete frame with balconies
    a, b = (max(s.L/2-24.4, .3), min(s.L/2+24.4, s.L-.3)) if s.L > 40 else (.3, s.L-.3); n = max(int(round((b-a)/4.4)), 1); w = (b-a)/n; Y = (4.3, 7.75, 11.2, 14.4)
    k.panel(s, a, b, 4.2, 14.4, .05, PANE); k.panel(s, a, b, .2, 3.8, .05, (.16, .15, .12)); [k.box(s, a+w*j-.2, a+w*j+.2, 4.2, H-.1, 0, 1.5, STONE) for j in range(n+1)]
    for y in Y: k.box(s, a-.2, b+.2, y-.22, y+.22, 0, 1.6, STONE)
    for y in Y[:-1]:
        for j in range(n): [k.panel(s, a+w*j+.2, a+w*(j+1)-.2, y+v, y+v+.06, 1.35, SEAM) for v in (.55, .8, 1.05)]; k.box(s, a+w*(j+.5)-.08, a+w*(j+.5)+.08, y, y+3.2, 0, .3, STONE)
    k.box(s, a-1, b+1, 3.75, 4.05, 0, 8.5, CONC, True); [k.box(s, u-.15, u+.15, 0, 3.8, 7.6, 7.9, CONC, True) for u in np.linspace(a, b, n+1)]; [k.panel(s, a+w*j-.1, a+w*j+.1, .2, 3.8, .12, STONE) for j in range(n+1)]


def hangars(k):
    for i, A in HANGAR.items():
        for P, r in k.at.get(i, []):
            H, y = r['h'], r['y']; k.blank(r); near_ = lambda s: A.distance(Point(s(s.L/2, 0, 0)[::2])); S = [s for s in k.sides(P, y, 14.) if near_(s) < 45 and not open_side(k, i, s, P)]
            k.walls(P, y, y+1.2, CONC, .05); k.cornice(P, y+H-.5, .5, .15, METAL)
            for s in k.sides(P, y, 3.): [k.panel(s, u, u+.1, 1.2, H-.5, .07, (.56, .58, .60)) for u in np.arange(2, s.L-1, 4.)]; s.L > 12 and H > 12 and not any(q.L == s.L for q in S) and ribbon(k, s, 2, s.L-2, H*.62, H*.62+1.1, .1, 3.)
            if not S: continue
            for s in sorted(S, key=lambda q: near_(q)-q.L*.3)[:1]:
                a, b = s.L*.05, s.L*.95; n = max(int(round((b-a)/8.5)), 2); w = (b-a)/n; T = H*.76
                for j in range(n): u = a+w*j; e = .25 if j % 2 else .45; k.box(s, u+.05, u+w-.05, 0, T, 0, e, (.60, .63, .66) if j % 2 else (.52, .56, .60)); k.panel(s, u+.6, u+w-.6, T*.60, T*.60+1.3, e+.03, PANE); [k.panel(s, u+.05, u+w-.05, v, v+.09, e+.03, SEAM) for v in np.arange(2.2, T-.5, 2.2)]
                k.box(s, a-.4, b+.4, T, T+.7, 0, .7, (.20, .27, .38))


# ---------------------------------------------------------------- lines on the concrete
def strip(k, l, w, col, lift=.11, side=0.):
    if side: l = l.parallel_offset(abs(side), 'left' if side < 0 else 'right')
    if l.is_empty or l.geom_type != 'LineString' or not k.here.intersects(l): return
    l = l.simplify(.04); cut = set(np.arange(0, l.length, 9.)) | {l.project(Point(c)) for c in l.coords} | {l.length}; D = sorted(cut); D = [a for a, b in zip(D, D[1:]) if b-a > .05]+[l.length]; Q = np.array([l.interpolate(v).coords[0] for v in D]); T = np.gradient(Q, axis=0) if len(Q) > 1 else None
    if T is None: return
    T /= np.maximum(np.hypot(*T.T), 1e-6)[:, None]; N = np.column_stack([-T[:, 1], T[:, 0]])*w/2; g = lambda p: (float(p[0]), k.ground(float(p[0]), float(p[1]))+lift, float(p[1]))
    for a, b, m, n in zip(Q, Q[1:], N, N[1:]):
        if k.here.contains(Point(a)): k.quad(g(a-m), g(b-n), g(b+n), g(a+m), col)
def bar(k, o, d, a0, a1, b0, b1, col=PAINT):      # a rectangle on the runway: a to the right, b along d
    r = np.array([-d[1], d[0]]); m = o+r*(a0+a1)/2
    if k.here.contains(Point(m+d*b0)): strip(k, LineString([m+d*b0, m+d*b1]), a1-a0, col)
SIGN = {'1': [(1.1, 1.9, 0, 9), (.5, 1.1, 7.2, 8.1)], '3': [(0, 3, 0, .9), (0, 3, 4.05, 4.95), (0, 3, 8.1, 9), (2.2, 3, .9, 8.1)], 'L': [(0, .8, 0, 9), (.8, 3, 0, .9)], 'R': [(0, .8, 0, 9), (.8, 2.2, 8.1, 9), (.8, 2.2, 4.05, 4.95), (2.2, 3, 0, 9)]}
def paint(k):
    R = airplan.read(); run = {}
    for a, t, l, i in R['lane']:
        if a == 'runway': run.setdefault(t.get('ref', ''), []).append(l)
        elif a == 'taxiway' and k.here.intersects(l): strip(k, l, .4, YELLOW)
    for ref, L in run.items():
        m = shapely.line_merge(shapely.union_all(L)); m = max(shapely.get_parts(m), key=lambda q: q.length)
        if '/' not in ref or m.length < 2000: continue
        A, B = np.array(m.coords[0]), np.array(m.coords[-1]); n = np.hypot(*(B-A)); c = LineString([A, B])
        for s in (-21.6, 21.6): strip(k, c, .9, PAINT, side=s)
        for v in np.arange(120, n-120, 50.): d = (B-A)/n; k.here.contains(Point(A+d*v)) and strip(k, LineString([A+d*v, A+d*(v+30)]), .9, PAINT)
        for name in ref.split('/'):
            h = math.radians(int(name[:2])*10); d = np.array([math.sin(h), -math.cos(h)]); o = A if (B-A) @ d > 0 else B; d = (B-A)/n if o is A else (A-B)/n
            for j in range(6): [bar(k, o, d, s*(1.8+j*3.4)-.9, s*(1.8+j*3.4)+.9, 6, 36) for s in (-1, 1)]
            [bar(k, o, d, a-1.5, b-1.5, 48+p, 48+q) for a, b, p, q in SIGN.get(name[2:], [])]; [bar(k, o, d, a+s, b+s, 63+p, 63+q) for ch, s in zip(name[:2], (-3.8, .8)) for a, b, p, q in SIGN.get(ch, [])]
            for at, c_, L_, w in ((150, 3, 22, 1.8), (300, 3, 22, 1.8), (400, 1, 55, 8), (600, 2, 22, 1.8), (750, 1, 22, 1.8), (900, 1, 22, 1.8)): [bar(k, o, d, *sorted((s*(9+j*3.3), s*(9+j*3.3+w))), at, at+L_) for j in range(c_) for s in (-1, 1)]
    for ref, l, i in R['stand']: strip(k, l, .25, YELLOW)
    for ref, a, i in R['area']: k.here.intersects(a) and strip(k, LineString(a.exterior.coords), .16, RED if ref[:1] == 'R' or ref[:1].isdigit() else PAINT)


# ---------------------------------------------------------------- aircraft
#        height of the body, foot of the wing (share of the length), its chord, sweep, tip chord, rise, high wing, T-tail, top of the fin, engines (across, along, length, radius, height)
CRAFT = dict(narrow=(3.75, .29, 6.6, .50, 1.6, 1.5, 0, 0, 11.8, ((5.8, .245, 4.4, 1.12, 1.6),)), long=(3.75, .31, 6.6, .50, 1.6, 1.5, 0, 0, 11.8, ((5.8, .27, 4.4, 1.12, 1.6),)), small=(3.3, .33, 5., .46, 1.4, 1.2, 0, 0, 9.7, ((4.7, .27, 3.3, .85, 1.55),)),
             wide=(5.5, .30, 11., .60, 2.4, 2.6, 0, 0, 17., ((9.4, .275, 6.6, 1.65, 2.6),)), jet=(2.0, .42, 3.2, .42, 1.1, .8, 0, 1, 6.4, ((1.75, .66, 2.6, .5, 2.6),)), prop=(2.75, .40, 2.6, .03, 1.5, .1, 1, 1, 7.6, ((4.05, .335, 3.6, .5, 4.25),)),
             il62=(4.2, .40, 9.5, .62, 2.4, 1.2, 0, 1, 12.3, ((2.75, .76, 6., .8, 4.6), (4.3, .76, 6., .8, 4.6))), tu154=(4., .40, 8.5, .62, 2.2, -.3, 0, 1, 11.4, ((2.85, .72, 5.5, .85, 4.7),)), tu134=(3., .42, 6.5, .62, 1.9, -.3, 0, 1, 9., ((2.35, .69, 4.5, .7, 3.5),)), yak40=(2.2, .40, 3.8, .05, 1.8, .9, 0, 1, 6.5, ((1.9, .62, 2.6, .55, 2.9),)),
             il18=(3.7, .33, 5.2, .06, 1.9, .9, 0, 0, 10.2, ((5.6, .26, 4.5, .65, 3.4), (10.8, .28, 4.5, .65, 3.7))), an24=(2.7, .40, 3.3, .08, 1.5, 0, 1, 0, 8.3, ((4., .33, 4.5, .6, 4.1),)), li2=(2.9, .24, 4.4, .16, 1.4, 1.1, 0, 0, 5.2, ((2.9, .14, 3.2, .7, 2.5),)), il14=(2.9, .28, 4.4, .10, 1.5, 1.2, 0, 0, 7.8, ((3.6, .17, 3.6, .7, 2.6),)), small2=(1.9, .30, 2.4, .02, 1.6, .1, 1, 0, 4.2, ()))
airplan.SIZE.update(il62=(53.1, 43.2, 1.95, 5.5), tu154=(47.9, 37.5, 1.9, 5.), tu134=(37., 29., 1.45, 4.5), yak40=(20.4, 25., 1.2, 4.), il18=(35.9, 37.4, 1.75, 5.), an24=(23.5, 29.2, 1.4, 4.), li2=(19.6, 28.9, 1.15, 4.), il14=(22.3, 31.7, 1.3, 4.), small2=(12.7, 18.2, .85, 4.))
LIVERY = [((.11, .15, .25), None), ((.34, .13, .24), (.34, .13, .24)), ((.14, .23, .32), (.14, .23, .32)), ((.40, .14, .12), None), ((.08, .30, .24), None), ((.46, .37, .14), (.12, .16, .26)), ((.36, .38, .42), None), ((.17, .32, .37), (.17, .32, .37)), ((.33, .12, .13), (.33, .12, .13))]
BODY, WING, TYRE = (.80, .81, .82), (.56, .57, .59), (.05, .05, .055)


def craft(k, kind, nose, d, look, y=None, wheels=True):
    L, span, R, door = airplan.SIZE[kind]; hc, root, chord, sweep, tip, rise, high, tee, top, engines = CRAFT[kind]; d = np.array(d, float); n = np.array(nose, float); r = np.array([-d[1], d[0]]); c = n-d*L*.45
    if not k.here.contains(Point(c)): return
    y = k.ground(*c) if y is None else y; tail, belly = look; P = lambda s, a, h: (float(n[0]-d[0]*s+r[0]*a), float(y+h), float(n[1]-d[1]*s+r[1]*a)); N = 14; old = kind in ('li2', 'il14', 'small2')
    ring = [(0, .06, -.34), (.006, .30, -.29), (.02, .55, -.20), (.045, .79, -.08), (.08, .94, -.02), (.125, 1., 0), (.66, 1., 0), (.78, .80, .16), (.90, .42, .44), (1., .10, .66)]; ang = [2*math.pi*j/N for j in range(N+1)]
    at = lambda q, a, m=1.: P(q[0]*L, R*q[1]*m*math.sin(a), hc+R*(q[2]+q[1]*m*math.cos(a)))
    for q, p in zip(ring, ring[1:]):
        for a, b in zip(ang, ang[1:]):
            m = (a+b)/2; glass = q[0] == .02 and (.25 < m < 1.45 or .25 < 2*math.pi-m < 1.45); low = math.cos(m) < -.55; k.quad(at(q, a), at(q, b), at(p, b), at(p, a), DARK if glass else tail if belly and p[0] > .78 else (belly or (.62, .63, .65)) if low else BODY)
    rad_ = lambda v: (float(np.interp(v/L, [q[0] for q in ring], [q[1] for q in ring])), float(np.interp(v/L, [q[0] for q in ring], [q[2] for q in ring])))
    for s in (-1, 1):      # windows, doors
        for v in np.arange(.14*L, .80*L, .82 if L > 25 else 1.3): f, up = rad_(v); k.quad(*[P(v+a, s*(R*f*.985+.03), hc+R*up+R*f*.12+b) for a, b in ((0, 0), (.3, 0), (.3, .42), (0, .42))], (.10, .12, .15))
        for v in (door, .80*L) if L > 25 else (door,): k.quad(*[P(v+a, s*(R*rad_(v+.4)[0]+.03), hc+R*rad_(v)[1]-R*.42+b) for a, b in ((-.45, 0), (.45, 0), (.45, 1.95*R/2), (-.45, 1.95*R/2))], (.62, .64, .67))
    def plate(A, B, th0, th1, col):      # a tapering wing: A, B = front and back edge points (root, tip) as (s, a, h)
        up = lambda q, t: P(q[0], q[1], q[2]+t); a0, a1 = A; b0, b1 = B
        k.quad(up(a0, th0*.4), up(a1, th1*.4), up(b1, 0), up(b0, 0), col); k.quad(up(a0, -th0*.4), up(a1, -th1*.4), up(b1, 0), up(b0, 0), col); k.quad(up(a0, th0*.4), up(a1, th1*.4), up(a1, -th1*.4), up(a0, -th0*.4), col)
    w = span/2; h0 = hc+R*.86 if high else hc-R*.55
    for s in (-1, 1):
        s0 = root*L; s1 = s0+w*sweep; plate(((s0, s*R*.3, h0), (s1, s*w, h0+rise)), ((s0+chord, s*R*.3, h0), (s1+tip, s*w, h0+rise)), chord*.12, .16, WING)
        if kind in ('narrow', 'long', 'wide', 'small', 'jet'): z = span*.062; k.quad(P(s1+.3, s*w, h0+rise), P(s1+tip, s*w, h0+rise), P(s1+tip+z*.55, s*(w+z*.22), h0+rise+z), P(s1+tip*.72+z*.35, s*(w+z*.22), h0+rise+z), tail)
        t0 = L*(.90 if not tee else .945); th = top-.35 if tee else hc+R*(.5 if high or old else .62); tw = span*(.17 if not tee else .13) if L > 25 else span*.16; tc = chord*(.52 if L > 25 else .6); sw = max(sweep, .12)
        plate(((t0-tc*.4, s*.1, th), (t0+tw*sw, s*tw, th+(0 if tee else .5))), ((t0+tc*.7, s*.1, th), (t0+tw*sw+tc*.45, s*tw, th+(0 if tee else .5))), .3, .1, WING if not belly or tee else tail)
        for a, along, ln, rad, h in engines:      # engines
            s0_ = along*L; Q = [(0, .84), (.1, 1.), (.62, .98), (1., .56)]; piston = kind in ('prop', 'il18', 'an24', 'li2', 'il14')
            for (v0, q0), (v1, q1) in zip(Q, Q[1:]):
                for j in range(10): A, B = 2*math.pi*j/10, 2*math.pi*(j+1)/10; k.quad(*[P(s0_+ln*v, s*a+rad*q*math.sin(t), h+rad*q*math.cos(t)) for v, q, t in ((v0, q0, A), (v0, q0, B), (v1, q1, B), (v1, q1, A))], belly or BODY if not piston else (.66, .67, .68))
            for v, q, col in ((.03, .82, DARK), (.97, .5, (.2, .2, .21))): cc = P(s0_+ln*v, s*a, h); [k.tri(cc, *[P(s0_+ln*v, s*a+rad*q*math.sin(t), h+rad*q*math.cos(t)) for t in (2*math.pi*j/10, 2*math.pi*(j+1)/10)], col) for j in range(10)]
            if piston:
                for j in range(4): t = j*math.pi/2+.5; b = rad*3. if L > 21 else rad*2.6; k.beam(P(s0_-.15, s*a, h), P(s0_-.15, s*a+b*math.sin(t), h+b*math.cos(t)), .3, .07, (.16, .16, .17))
            elif along < .5: k.beam(P(s0_+ln*.75, s*a, h+rad*.9), P(s0_+ln*1.15, s*a, h0+.1), .25, .5, WING)
            else: k.beam(P(s0_+ln*.5, s*R*.5, h-.1), P(s0_+ln*.5, s*a, h), 1.8, .3, BODY)
        gear = (root+(.16 if not high else .06))*L; ga = R*1.6 if L > 25 and not high else R*1.1; k.beam(P(gear, s*ga, .4), P(gear, s*ga*.85, hc-R*.6), .22, .22, WING); k.beam(P(gear-.55, s*ga, .5), P(gear+.55, s*ga, .5), .7, .95, TYRE)
    fh = hc+R*.62; f0, f1, g0, g1 = L*.80, L*.945, L*(.925 if not old else .90), L*(.995 if not old else .97); th = .3
    for s in (-1, 1): k.quad(P(f0, s*.05, fh), P(f1, s*th*.6, fh), P(g1, s*.1, top), P(g0, s*.05, top), tail)
    k.quad(P(f1, -th*.6, fh), P(f1, th*.6, fh), P(g1, .1, top), P(g1, -.1, top), tail); k.beam(P(L*.13, 0, .35), P(L*.13, 0, hc-R*.8), .18, .18, WING); k.beam(P(L*.13-.35, 0, .38), P(L*.13+.35, 0, .38), .45, .7, TYRE)


def stands(k):
    O, H = airplan.parked(); by = {b: o for o in O if (b := o[4])}
    for kind, n, d, i, b in O: craft(k, kind, n, d, LIVERY[(i*7 >> 2) % len(LIVERY)] if kind != 'jet' else ((.20, .24, .32) if i % 2 else (.40, .34, .24), None)); serve(k, kind, np.array(n), np.array(d), i, b)
    for p, i, _ in H:      # bridges: from the terminal to the door, or folded beside the stand
        if not k.here.contains(Point(p[0])): continue
        p = [np.array(q, float) for q in p]; h1 = 3.3
        if i in by:
            kind, n, d = by[i][:3]; L, _, R, door = airplan.SIZE[kind]; n, d = np.array(n), np.array(d); left = np.array([d[1], -d[0]]); goal = n-d*door+left*(R+1.7); p = p+[goal] if np.hypot(*(goal-p[-1])) > 1.5 else p[:-1]+[goal]; k.beam(*[(float(q[0]), k.ground(*goal)+h1+1.4, float(q[1])) for q in (goal+left*.6, goal-left*1.8)], 3.5, 2.9, (.30, .32, .34))
        tube(k, p, 5.0, h1); e = p[-1]+(p[-2]-p[-1])/max(np.hypot(*(p[-2]-p[-1])), .1)*min(5, np.hypot(*(p[-2]-p[-1]))*.4); y = k.ground(*e); v = (p[-2]-p[-1])/max(np.hypot(*(p[-2]-p[-1])), .1); s = np.array([-v[1], v[0]])
        for a in (-1, 1): q = e+s*a*1.7; k.beam((q[0], y+.5, q[1]), (q[0], y+3.6, q[1]), .4, .4, YELLOW); k.beam((q[0]-v[0]*.6, y+.5, q[1]-v[1]*.6), (q[0]+v[0]*.6, y+.5, q[1]+v[1]*.6), .5, 1., TYRE)
        q = p[0]; k.drum(q[0], q[1], k.ground(*q), .55, .55, 5.2, PANEL, 10); k.drum(q[0], q[1], k.ground(*q)+4.9, 2.1, 2.1, 3., PANEL, 14)
def cart(k, x, d, L, w, h, col, glass=None, y0=.35):      # a vehicle: body, windows, wheels
    if not k.here.contains(Point(x)): return
    f = Front(x-d*L/2, d, L, k.ground(*x)); k.box(f, 0, L, y0, h, -w/2, w/2, col, True)
    if glass: k.box(f, -.02, L+.02, glass, min(glass+1.1, h-.25), -w/2-.02, w/2+.02, PANE, True)
    [k.box(f, u-.4, u+.4, 0, .8, -w/2-.03, w/2+.03, TYRE, True) for u in (L*.18, L*.82)]
def serve(k, kind, n, d, i, b):
    L, span, R, door = airplan.SIZE[kind]; left = np.array([d[1], -d[0]]); c = n-d*L*.45
    if not k.here.contains(Point(c)) or kind in ('jet',): return
    y = k.ground(*c); hc = CRAFT[kind][0]
    if not b and i % 3 and kind != 'wide':      # stairs at the front door
        a = n-d*door+left*(R+.2); f = a+left*6.4; k.beam((f[0], y+.6, f[1]), (a[0]+left[0]*.9, y+hc-R*.42-.1, a[1]+left[1]*.9), 1.5, .3, PANEL); k.beam((a[0]+left[0]*1.1, y+hc-R*.42-.12, a[1]+left[1]*1.1), (a[0], y+hc-R*.42-.12, a[1]), 1.7, .2, METAL); cart(k, a+left*3.6, left, 5.6, 2., 1.1, PANEL)
        for s in (-.72, .72): k.beam((f[0]+d[0]*s, y+1.6, f[1]+d[1]*s), (a[0]+left[0]*.9+d[0]*s, y+hc-R*.42+.95, a[1]+left[1]*.9+d[1]*s), .06, .06, METAL)
    if i % 4 < 3: t = n-d*(L*.70)-left*(R+5.5); u = (d*.94+left*.34); [cart(k, t-u*3.6*j, u, 3. if j else 2.6, 1.5, 1.5 if j else 1.3, ((.18, .25, .38), (.44, .42, .38), (.36, .33, .30), (.24, .30, .26))[j]) for j in range(4)]
    if i % 5 < 2: cart(k, n-d*(L*.22)-left*(span*.30), d, 8.5, 2.5, 3., (.70, .71, .70), 1.6)
    if i % 5 == 3 and not b: cart(k, n-d*4+left*17, d, 13.8, 3., 3.1, (.74, .75, .76), 1.3)


def museum(k):
    if not k.here.intersects(airplan.MUSEUM): return
    e = np.array([-99., 187])/211.6; inw = np.array([-e[1], e[0]]); A = np.array([15707., 8116]); old = [((.10, .18, .36), None), ((.10, .22, .42), None), ((.44, .10, .12), None), ((.30, .32, .34), None), ((.16, .28, .22), None)]
    done = []
    def place(kind, tailpos, d, look):
        d = np.array(d)/np.hypot(*d); n = np.array(tailpos)+d*(airplan.SIZE[kind][0]+4); g = airplan.shape(kind, n, d, .4)
        if any(g.intersects(q) for q in done) or not airplan.MUSEUM.buffer(3).contains(g): print('museum: no room for', kind); return
        done.append(g); craft(k, kind, n, d, look)
    for v, kind, j in ((26, 'il62', 0), (69, 'tu154', 0), (110, 'il18', 1), (148, 'tu134', 2)): place(kind, A+e*v+inw*3, inw+e*.12, old[j])
    a, b = np.array([15592., 8049]), np.array([15538., 8210]); t = (b-a)/np.hypot(*(b-a)); s = np.array([t[1], -t[0]])
    for v, kind, j in ((14, 'small2', 4), (45, 'an24', 1), (78, 'il14', 3), (110, 'li2', 2), (140, 'yak40', 0), (165, 'small2', 3)): place(kind, a+t*v+s*3, s+t*.15, old[j])

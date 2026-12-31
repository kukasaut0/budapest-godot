"""Modern landmarks and every stadium: Puskás Aréna, Papp László and Groupama arenas, athletics stadium, Duna Aréna, Tüskecsarnok, MOL Campus, National Theatre with its ziggurat, Müpa, Bálna; other stadiums and grandstands by one general rule.
Called by build_data.py for the inner city and for every block: prepare() takes these houses out of the ordinary ones, build() draws them whole; the drawing is kept in the scene that is always loaded, so they are seen from afar.
Mapped: all outlines and openings; heights of Puskás (51 m), Groupama (22.6 m), the MOL podium (18 m) and the ziggurat (11.6 m). Published (hu.wikipedia.org): Puskás 38 pylons, the MOL tower 143 m in all with the highest used floor at 120 m, 28 storeys (the map says 105 m), Tüskecsarnok's 84 glass spikes on 42 x 18 m.
From free photographs (looked at only): the shape and colours of all of them. Guessed: all other heights; Duna Aréna is drawn 30 m high, because the 44 m in the map do not fit any photograph; tiers, seats and roofs of the other stadiums (height from the depth of the stands); the National Theatre's heights, windows, roof arches, ship terrace deck and sunken old front (statues are plain shapes)."""
import json, math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from kit import Front, Kit, GLASS, DARK, PALE, STONE, WHITE, COPPER, GOLD, IRON
PUSKAS, PITCH, PAPP, GROUPAMA, ATHLETICS, DUNA, SPIKES, TOWER, PODIUM, THEATRE, ZIGGURAT, MUPA, GLASSHOUSE, WAREHOUSES, SPARTACUS = 8766354, 10981440, 25266203, 3346783, 17534030, 503447204, 42816882, 858059511, 858496628, 127065014, 543285043, 35779030, 236483267, (236483269, 236483270), 1013593495
WHOLE = {PUSKAS, PITCH, PAPP, GROUPAMA, ATHLETICS, DUNA, SPIKES, TOWER, PODIUM, THEATRE, ZIGGURAT, GLASSHOUSE, *WAREHOUSES, SPARTACUS}; MUPAS = {MUPA, *range(1381325372, 1381325381)}
SILVER, CONCRETE, MESH, BLUE = (.70, .72, .73), (.66, .64, .60), (.47, .46, .44), (.24, .34, .42)
taken = globals().get('taken', {})      # id -> outline; 'stadium' and 'stand' -> lists of (outline, tags)


def prepare(final):
    taken.clear(); taken['stadium'], taken['stand'], out = [], [], []
    for it in final:
        t, g, i = it['t'], it['g'], it['id']; kind = t.get('building')
        if i in WHOLE: taken[i] = g if i not in taken or g.area > taken[i].area else taken[i]; continue
        if kind == 'stadium' and g.interiors and g.area > 5000: taken['stadium'].append((g, t)); continue
        if kind == 'grandstand' and g.area > 150 and g.area < 12000: taken['stand'].append((g, t)); continue
        if i in MUPAS: it = {**it, 't': {**t, 'building': 'theatre', 'building:colour': '#c8b9a0', 'roof:colour': '#6d6f70', 'start_date': '2005', 'roof:shape': 'flat'}}
        out.append(it)
    final[:] = out


def clear(g):      # no trees and no shrubs inside
    L = [Polygon(q.exterior) for i, q in taken.items() if i not in ('stadium', 'stand')]+([Polygon([nt(*p) for p in SHIP])] if THEATRE in taken else [])+[Polygon(q.exterior) for q, _ in taken.get('stadium', [])]+[q for q, _ in taken.get('stand', [])]; return shapely.union_all(L).buffer(1.5) if L else Polygon()


def build(g):
    k = Kit(g); n0 = len(k.sink.v); has = taken.get
    for i, f in ((PAPP, papp), (DUNA, duna), (SPIKES, spikes), (TOWER, tower), (PODIUM, podium), (THEATRE, theatre), (ZIGGURAT, ziggurat), (GLASSHOUSE, whale), (SPARTACUS, dome)):
        if has(i) is not None: f(k, taken[i])
    if has(PUSKAS): puskas(k, taken[PUSKAS], taken.get(PITCH))
    if has(GROUPAMA): groupama(k, taken[GROUPAMA])
    if has(ATHLETICS): athletics(k, taken[ATHLETICS])
    for q, t in taken.get('stadium', []): stadium(k, q, t)
    for q, t in taken.get('stand', []): stand(k, q, t)
    if any(i in k.at for i in MUPAS): mupa(k)
    for i in WAREHOUSES:
        if has(i) is not None: warehouse(k, taken[i])
    if len(k.sink.v) > n0: print('modern landmarks and stadiums: tris', (len(k.sink.v)-n0)//3)


# ---------------------------------------------------------------- bodies of revolution over any outline
def rim(P, n, c=None):
    """n points where rays from the middle meet the outline, and the middle"""
    c = np.array(c if c is not None else P.centroid.coords[0]); E = P.exterior if hasattr(P, 'exterior') else P; out = []
    for a in np.arange(n)*2*math.pi/n:
        h = E.intersection(LineString([c, c+np.array((math.cos(a), math.sin(a)))*900])); q = [p for p in (h.geoms if hasattr(h, 'geoms') else [h]) if not p.is_empty]; out.append(max((np.array(p.coords[0]) for p in q), key=lambda p: np.hypot(*(p-c)), default=c))
    return np.array(out), c
def smooth(L, c, w=8):      # without the notches of gates and stairs
    r = np.hypot(*(L-c).T); m = np.median([np.roll(r, j) for j in range(-w, w+1)], 0); m = np.mean([np.roll(m, j) for j in range(-3, 4)], 0); return c+(L-c)*(m/r)[:, None]
def ring(O, I, s, y):      # points between the inner line I (s = 0) and the outer line O (s = 1), at height y
    q = I+(O-I)*s; return [(float(a), float(b), float(c)) for a, b, c in zip(q[:, 0], np.broadcast_to(y, len(q)), q[:, 1])]
def loft(k, A, B, col, pick=None):
    n = len(A)
    for i in range(n):
        if pick is None or pick(i): k.quad(A[i], A[(i+1) % n], B[(i+1) % n], B[i], col(i) if callable(col) else col)
def tier(k, O, I, y, s0, s1, h0, h1, rows, col, aisle=9):      # rows of seats rising from the pitch
    for j in range(rows):
        a, b = (s0+(s1-s0)*q/rows for q in (j, j+1)); u, v = (h0+(h1-h0)*q/rows for q in (j, j+1)); c = lambda i: CONCRETE if i % aisle == 0 else tuple(np.clip(np.array(col)*(.92+.16*((i//aisle*7+j*3) % 5)/4), 0, 1))
        loft(k, ring(O, I, a, y+u), ring(O, I, a, y+v), CONCRETE); loft(k, ring(O, I, a, y+v), ring(O, I, b, y+v), c)
def hole(P): return max((Polygon(q) for q in P.interiors), key=lambda q: q.area, default=None)
_near = []
def fields(k):      # mapped pitches, tracks and pools: outlines' middles
    if not _near:
        g = k.g; p = next((q for q in (g['SRC']/'u.json', g['SRC'].parent/'city'/'osm'/'u.json') if q.exists()), None); _near.append(None)
        for e in json.loads(p.read_text())['elements'] if p else []:
            if (e.get('tags') or {}).get('leisure') in ('pitch', 'track', 'swimming_pool') and e['type'] == 'way' and len(e.get('geometry') or []) > 3: _near.append(np.mean([g['proj'](a['lat'], a['lon']) for a in e['geometry'] if a], 0))
    return _near[1:]
def level(k, P): return float(np.median([k.ground(*p[:2]) for p in P.exterior.coords]))
def sides(k, P, y, least=1.5): return k.sides(P, y, least)


def stadium(k, P, t):
    """any stadium with a mapped opening: stands from the inner line outwards, a roof over their upper part, an outer wall"""
    H0 = hole(P); y = level(k, P); O, c = rim(P, 120, H0.centroid.coords[0]); I, _ = rim(H0, 120, c); w = float(np.median(np.hypot(*(O-I).T)))
    try: H = float(str(t.get('height', '')).split()[0])
    except (ValueError, IndexError): H = min(max(w*.42+3, 7), 24)
    low = [i for i in range(120) if np.hypot(*(O[i]-I[i])) < 3.]; ok = lambda i: i not in low; seat = [(.20, .36, .58), (.52, .20, .20), (.24, .44, .30), (.44, .30, .48)][int(P.area) % 4]
    tier(k, O, I, y, .02, .84, 1., H*.72, max(int(w/1.6), 5), seat); loft(k, ring(O, I, 1, y-2), ring(O, I, 1, y+4), DARK); loft(k, ring(O, I, 1, y+4), ring(O, I, 1, y+H*.93), lambda i: SILVER if i % 3 else CONCRETE); loft(k, ring(O, I, .84, y+H*.72), ring(O, I, 1, y+H*.72), CONCRETE)
    A, B, C, D = ring(O, I, .30, y+H*.99), ring(O, I, 1.02, y+H*.95), ring(O, I, .30, y+H*.93), ring(O, I, 1.02, y+H*.88); loft(k, A, B, (.74, .75, .75)); loft(k, C, D, (.52, .53, .54)); loft(k, A, C, WHITE); loft(k, B, D, WHITE)
    for i in range(0, 120, 6):
        if ok(i): k.beam(ring(O, I, .88, y)[i], ring(O, I, .88, y+H*.9)[i], .5, .5, SILVER); k.beam(C[i], D[i], .3, .5, WHITE)


def stand(k, P, t):
    """a single stand: rows that rise away from the nearest pitch, track or pool; a deep one has a roof"""
    y = min(k.ground(*p[:2]) for p in P.exterior.coords); c = np.array(P.centroid.coords[0]); best = None
    for q in fields(k):
        d = float(np.hypot(*(q-c)))
        if d < 160 and (best is None or d < best[0]): best = d, q
    R = np.array(P.minimum_rotated_rectangle.exterior.coords); e = [(R[i+1]-R[i]) for i in range(2)]; e.sort(key=lambda v: np.hypot(*v)); o = e[0]/np.hypot(*e[0]); D = float(np.hypot(*e[0]))
    if best is not None and (best[1]-c) @ o > 0: o = -o      # o points up the stand
    s = np.array([(np.array(p[:2])-c) @ o for p in P.exterior.coords]); s0, s1 = s.min(), s.max(); n = max(int((s1-s0)/.95), 3); H = min((s1-s0)*.5+.6, 14); d = np.array((-o[1], o[0])); col = [(.22, .38, .60), (.60, .24, .20), (.30, .46, .34)][int(P.area) % 3]
    for j in range(n):
        a, b = s0+(s1-s0)*j/n, s0+(s1-s0)*(j+1)/n; strip = lambda u, v: Polygon([c+o*u-d*200, c+o*u+d*200, c+o*v+d*200, c+o*v-d*200]); h = .5+(H-.5)*(j+1)/n
        for q in k.polys(P.intersection(strip(a, b))):
            if q.area > .3: k.slab(q, y-1, y+h, CONCRETE)
        for q in k.polys(P.buffer(-.4).intersection(strip(a+.3, b-.1))):
            if q.area > .3: k.slab(q, y+h, y+h+.38, col)
    if D > 11 and P.area > 600:
        top = Front(c+o*s1, d, 0, y, o); us = [(np.array(p[:2])-c) @ d for p in P.exterior.coords]; u0, u1 = min(us), max(us); k.quad(top(u0, H+3.2, .3), top(u1, H+3.2, .3), top(u1, H+4.6, -(s1-s0)*.75), top(u0, H+4.6, -(s1-s0)*.75), (.74, .75, .76)); k.box(top, u0, u1, H+2.9, H+3.2, -.3, .3, SILVER, True)
        for u in np.linspace(u0+.5, u1-.5, max(int((u1-u0)/8), 2)): k.beam(top(u, -.5, 0), top(u, H+3.2, 0), .35, .35, SILVER); k.beam(top(u, H+2.9, 0), top(u, H+4.3, -(s1-s0)*.75), .2, .4, WHITE)


# ---------------------------------------------------------------- arenas
def puskas(k, P, Q):
    N = 152; H0 = hole(Q) if Q is not None and hole(Q) is not None else hole(P); y = level(k, P); O, c = rim(P, N, H0.centroid.coords[0]); I, _ = rim(H0, N, c); O, I = smooth(O, c), smooth(I, c); R = lambda s, h: ring(O, I, s, y+h)
    tier(k, O, I, y, .02, .30, 1., 9.5, 15, (.44, .46, .48)); loft(k, R(.30, 9.5), R(.30, 13), GLASS); tier(k, O, I, y, .30, .50, 13, 21, 9, (.62, .20, .20)); loft(k, R(.50, 21), R(.50, 25), GLASS); tier(k, O, I, y, .50, .84, 25, 42, 16, (.40, .44, .42)); loft(k, R(.84, 42), R(.94, 42), CONCRETE)
    loft(k, R(.92, -2), R(.92, 6), GLASS); loft(k, R(.92, 6), R(.965, 6), CONCRETE); prof = [(.965, 6), (.975, 14), (.985, 22), (.995, 30), (1., 38), (1.005, 42.5)]
    for j, ((a, u), (b, v)) in enumerate(zip(prof, prof[1:])): loft(k, R(a, u), R(b, v), lambda i: tuple(np.array(MESH)*(1.06 if (i+j) % 2 else .97))); loft(k, R(b+.002, v-.25), R(b+.002, v+.1), PALE)
    loft(k, R(1.0, 42.5), R(.95, 42.5), CONCRETE); loft(k, R(.95, 42.5), R(.95, 47.5), DARK); A, B, C, D = R(.36, 47.5), R(1.03, 49), R(.36, 46), R(1.03, 47.4); loft(k, A, R(.8, 51), (.70, .70, .69)); loft(k, R(.8, 51), B, (.70, .70, .69)); loft(k, B, D, PALE); loft(k, C, D, (.58, .58, .57)); loft(k, A, C, WHITE)
    for i in range(0, N, 2): k.beam(R(1.0, 42.4)[i], R(1.02, 47.6)[i], .35, 1.4, PALE)
    for i in range(0, N, 4): k.beam(C[i], R(.95, 45)[i], .4, 1.1, WHITE)
    for i in range(38):      # leaning pylons with a pierced front
        a, b = O[i*4], O[(i*4+1) % N]; u = (b-a)/np.hypot(*(b-a)); o = np.array((u[1], -u[0])); o = o if o @ (a-c) > 0 else -o; f = Front(a, u, 0, y, o); L = lambda x, h: f(x, h, 5.2-5.*h/34)
        for s in (-1, 1): k.quad(L(s*3.9, -2), L(s*3.9, 34), f(s*3.9, 34, -5), f(s*3.9, -2, -5), CONCRETE); k.quad(L(s*3.9, -2), L(s*3.9, 34), L(s*3.1, 34), L(s*3.1, -2), PALE)
        k.quad(L(-3.9, 34), L(3.9, 34), f(3.9, 34, -5), f(-3.9, 34, -5), PALE); k.quad(L(-3.1, -2), L(3.1, -2), L(3.1, 34), L(-3.1, 34), (.30, .29, .27)); G = lambda x, h: f(x, h, 5.32-5.*h/34)
        for h in np.arange(1., 34, 1.35): k.quad(G(-3.1, h), G(3.1, h), G(3.1, h+.55), G(-3.1, h+.55), CONCRETE)
        for x in np.arange(-2.6, 2.7, 1.3): k.quad(G(x-.28, 0), G(x+.28, 0), G(x+.28, 34), G(x-.28, 34), CONCRETE)


def papp(k, P):
    N = 120; y = level(k, P); O, c = rim(P, N); I = np.repeat(c[None], N, 0); R = lambda s, h: ring(O, I, s, y+h); D = (.35, .32, .32); a = np.arange(N)*2*math.pi/N; lift = 3.2*np.clip(np.sin(a), 0, 1)**2      # the skin lifts over the entrances in the south
    prof = [(.955, 2.2+lift), (.985, 5+lift*.6), (1., 9), (.995, 13), (.965, 17), (.90, 20.5), (.78, 23.4), (.6, 25.4), (.38, 26.6), (.18, 27.1), (.0, 27.2)]
    loft(k, R(.95, -2), R(.95, 6), GLASS); loft(k, R(.965, -2), R(.965, .9), CONCRETE)
    for j, ((s, h), (t, v)) in enumerate(zip(prof, prof[1:])): loft(k, R(s, h), R(t, v), lambda i: tuple(np.array(D)*(1.12 if (i//2) % 2 else .96)*(1.1 if j % 2 else 1)))
    for i in range(0, N, 3): [k.beam(R(s+.002, h+.1)[i], R(t+.002, v+.1)[i], .22, .18, (.26, .24, .24)) for (s, h), (t, v) in zip(prof[2:9], prof[3:9])]


def groupama(k, P):
    N = 144; H0 = hole(P); y = level(k, P); O, c = rim(P, N, H0.centroid.coords[0]); I, _ = rim(H0, N, c); R = lambda s, h: ring(O, I, s, y+h); S = (.74, .76, .77)
    tier(k, O, I, y, .03, .36, 1., 7.5, 11, (.18, .42, .28)); loft(k, R(.36, 7.5), R(.36, 10), GLASS); tier(k, O, I, y, .36, .76, 10, 18, 13, (.18, .42, .28)); loft(k, R(.95, -2), R(.95, 5), GLASS); loft(k, R(.95, 4.6), R(.985, 4.6), CONCRETE)
    prof = [(.985, 4.6), (1., 8), (1., 12.5), (.985, 16.5), (.95, 19.5), (.89, 21.4), (.80, 22.4), (.66, 22.56), (.40, 21.6), (.22, 20.8)]
    for j, ((s, h), (t, v)) in enumerate(zip(prof, prof[1:])): loft(k, R(s, h), R(t, v), lambda i: tuple(np.array(S)*(1. if (i//2+j) % 2 else .94)))
    loft(k, R(.22, 20.8), R(.22, 19.4), WHITE); loft(k, R(.22, 19.4), R(.9, 19.6), (.55, .56, .57))


def athletics(k, P):
    N = 120; H0 = hole(P); y = level(k, P); O, c = rim(P, N, H0.centroid.coords[0]); I, _ = rim(H0, N, c); R = lambda s, h: ring(O, I, s, y+h); W = (.86, .86, .84)
    tier(k, O, I, y, .03, .55, 1., 12, 18, (.52, .54, .56)); loft(k, R(.55, 12), R(.84, 12), CONCRETE); loft(k, R(.84, -2), R(.84, 14.5), (.25, .27, .29)); loft(k, R(.84, 14.5), R(.80, 14.5), W); m = np.where(np.arange(N) % 4 == 0, 1.6, 0.)
    loft(k, R(.26, 20), R(.55, 21+m), W); loft(k, R(.55, 21+m), R(.90, 22+m*.7), W); T, B = R(1.03, 26), R(.94, 21.5)
    for i in range(0, N, 4):
        j = (i+2) % N; [k.beam(R(.93, -1)[p], T[q], .7, .7, W) for p, q in ((i, j), (i, (i-2) % N))]; k.beam(B[i], T[j], .4, .4, W); k.beam(B[i], T[(i-2) % N], .4, .4, W); k.beam(R(.26, 20)[i], B[i], .35, .5, W); k.beam(T[j], R(.62, 22)[j], .22, .22, W)
    for i in range(0, N, 2): k.beam(T[i], T[(i+2) % N], .8, .8, W); k.beam(B[i], B[(i+2) % N], .5, .5, W); k.beam(R(.26, 20)[i], R(.26, 20)[(i+2) % N], .7, .7, W)


def dome(k, P):      # MVM Dome: a low round hall with leaning ribs
    N = 96; y = level(k, P); O, c = rim(P, N); I = np.repeat(c[None], N, 0); R = lambda s, h: ring(O, I, s, y+h); W = (.80, .80, .79); loft(k, R(.95, -2), R(.95, 27), (.22, .24, .27)); loft(k, R(.95, 27), R(.6, 30), (.55, .56, .57)); loft(k, R(.6, 30), R(0, 31.5), (.55, .56, .57)); loft(k, R(1., 24.5), R(1., 28), W); loft(k, R(1., 28), R(.93, 28.4), W)
    for i in range(N): k.beam(R(.985, -1)[i], R(1., 25)[(i+2) % N], .35, .9, W)


def duna(k, P):
    y = level(k, P); H = 30.; k.slab(P.buffer(-3.5), y-2, y+5.2, GLASS); k.slab(P.buffer(-1.6), y+4.6, y+H-1.2, (.13, .14, .15)); n = 7; st = (H-5.)/n; k.slab(P.buffer(1.5, join_style='mitre'), y-1, y+.5, CONCRETE)
    for j in range(n):      # broad metal bands, each leaning over the one below
        a, b = P.buffer(-.6+.5*(j % 2), join_style='mitre'), P.buffer(.7+.35*(j % 3), join_style='mitre'); A, c = rim(a, 96); B, _ = rim(b, 96, c); O = np.repeat(c[None], 96, 0); h = 5+st*j; col = [(.72, .68, .60), (.64, .62, .57), (.77, .74, .67)][j % 3]; loft(k, ring(A, O, 1, y+h+.35), ring(B, O, 1, y+h+st-.1), col); loft(k, ring(B, O, 1, y+h+st-.1), ring(B, O, .96, y+h+st-.1), col)
    k.flat(P, y+H-.6, (.70, .69, .66))


def spikes(k, P):
    N = 96; y = level(k, P); O, c = rim(P, N); I = np.repeat(c[None], N, 0); R = lambda s, h: ring(O, I, s, y+h); G, ROOF = (.36, .46, .22), (.42, .54, .49); loft(k, R(1.03, -.6), R(.94, 4.6), G); loft(k, R(.94, 4.6), R(.94, 5.3), PALE); prof = [(.955, 5.3), (.8, 8.2), (.62, 10.6), (.45, 12.2), (.0, 13.6)]
    for (s, h), (t, v) in zip(prof, prof[1:]): loft(k, R(s, h), R(t, v), lambda i: tuple(np.array(ROOF)*(1. if i % 2 else .93)))
    r = np.array(P.minimum_rotated_rectangle.exterior.coords); e = max((r[i+1]-r[i] for i in range(2)), key=lambda v: np.hypot(*v)); d = e/np.hypot(*e); o = np.array((d[1], -d[0])); f = Front(c, d, 0, y+12.4, o); k.box(f, -22, 22, -1.5, 1.2, -10, 10, ROOF, True)
    for i in range(14):
        for j in range(6): k.squared(f, -19.5+3*i, 1.2+.8*math.cos((i-6.5)/7.5), -7.5+3*j, [(1.35, 0), (.02, 4.6)], (.74, .82, .84))
    for u, s in ((0, 1), (0, -1)):      # doors cut into the grass slope
        q = [p for p in k.sides(P, y, 3) if p.o @ (o*s) > .95]
        if q: w = max(q, key=lambda p: p.L); m = w.L/2; k.box(w, m-5, m+5, -1, 4.6, -4, .8, PALE, True); k.panel(w, m-4, m+4, .2, 3.8, .85, (.70, .62, .16)); [k.box(w, m+v-.08, m+v+.08, .2, 3.8, .85, .95, DARK) for v in (-2.4, -.8, .8, 2.4)]


# ---------------------------------------------------------------- MOL Campus
def tower(k, P):
    y, n, st = level(k, P), 28, 4.25; ax = np.array((-1., 0.)); core = shapely.union_all([Polygon([(300, 3290), (326.5, 3290), (326.5, 3313.2), (300, 3313.2)]), Polygon([(300, 3317.2), (326.5, 3317.2), (326.5, 3340), (300, 3340)])]).intersection(P.buffer(.5, join_style='mitre')); G = P.buffer(-.7)
    k.slab(G, y-1, y+n*st, BLUE)
    for j in range(n+1): k.slab(P.buffer(.35, join_style='mitre'), y+st*j-.55, y+st*j+.1, (.72, .74, .75))
    for h in range(4, n, 8): k.slab(P.buffer(.5, join_style='mitre'), y+st*h-1.3, y+st*h+.5, SILVER)
    top = y+n*st
    for q, H in zip(sorted(k.polys(core), key=lambda q: q.centroid.y), (143., 134.)):
        k.slab(q.buffer(.4, join_style='mitre'), y-1, y+H, (.67, .67, .64)); x0, z0, x1, z1 = q.bounds
        for h in np.arange(8.5, H-2, 8.5): k.slab(q.buffer(.5, join_style='mitre'), y+h, y+h+.22, (.56, .56, .54))
        f = Front((x0, (z0+z1)/2), (0, 1.), 0, y, (-1., 0)); [k.panel(f, u-1.6, u+1.6, 6, H-5, .62, GLASS) for u in (-3.5,)]
    C = [p for p in k.sides(P.difference(core.buffer(1)), top, 3)]      # a glass crown that rises towards the cores
    hi = lambda p: 9+10*max(0., min(1., (353-p[0])/28))
    for f in C:
        a, b = f(0, 0), f(f.L, 0); k.quad(a, b, (b[0], top+hi(b), b[2]), (a[0], top+hi(a), a[2]), (.40, .52, .60)); m = max(int(f.L/2.6), 1)
        for j in range(m+1): p = f(f.L*j/m, 0, .1); k.beam(p, (p[0], top+hi(p), p[2]), .16, .16, WHITE)
        for h in (3, 6, 9): k.beam(f(0, h, .1), f(f.L, h, .1), .12, .12, WHITE)


def podium(k, P):
    """six storeys that sweep up towards the tower"""
    y = level(k, P); x0, _, x1, _ = P.bounds; rise = lambda x: 18+9*max(0., 1-(x-x0)/42)**2; Q = P.segmentize(3.); E = list(shapely.geometry.polygon.orient(Q, 1).exterior.coords); C = list(shapely.geometry.polygon.orient(Q.buffer(.7), 1).exterior.coords)
    for a, b in zip(E, E[1:]): k.quad((a[0], y-1, a[1]), (b[0], y-1, b[1]), (b[0], y+rise(b[0]), b[1]), (a[0], y+rise(a[0]), a[1]), BLUE)
    for j in range(1, 6):
        for a, b in zip(C, C[1:]): k.quad(*[(p[0], y+rise(p[0])*j/5+h, p[1]) for p, h in ((a, -.45), (b, -.45), (b, .2), (a, .2))], (.74, .76, .77))
    for t in k.cdt(Q): k.tri(*[(p[0], y+rise(p[0])-.05, p[1]) for p in t], (.42, .48, .34))
    for j in range(5):
        for a, b in zip(C[::2], C[2::2]): k.quad(*[(p[0], y+rise(p[0])*j/5+h, p[1]) for p, h in ((a, .15), (a, .3), (b, .3), (b, .15))], WHITE)


# ---------------------------------------------------------------- National Theatre, ziggurat, Müpa
# the theatre's own measure: t metres along its axis from the round front towards the back, s across (+ towards the Danube), h above the ground
AXIS, ACROSS, NT0 = np.array((.5, .866)), np.array((-.866, .5)), np.array((1175.7, 2940.2))
SHIP = [(-70.6, 2.2), (-62.7, 4.7), (-60.4, 6.1), (-48.4, 15.), (-44., 18.), (-38.7, 18.9), (-32.3, 14.9), (-27.7, 9.1), (-25.9, 4.6), (-25.3, .3), (-26.2, -4.4), (-28.9, -8.3), (-36.4, -14.1), (-40.3, -14.5), (-46.2, -11.2), (-62.9, -.4)]      # mapped paved outline of the ship
def nt(t, s): q = NT0+AXIS*t+ACROSS*s; return (float(q[0]), float(q[1]))
def nt3(t, s, h, y): x, z = nt(t, s); return (x, float(y+h), z)


def theatre(k, P):
    y = level(k, P); W, S, ROOF, BRONZE, METAL = (.87, .84, .76), (.80, .77, .68), (.27, .29, .29), (.24, .21, .17), (.55, .57, .56); c = 1.5      # c: s of the middle of the front
    at = lambda t, s, h: nt3(t, s, h, y); box = lambda t0, t1, s0, s1: Polygon([nt(t0, s0), nt(t0, s1), nt(t1, s1), nt(t1, s0)])
    block = lambda t0, t1, s0, s1, h0, h1, col, lid=None: k.slab(box(t0, t1, s0, s1), y+h0, y+h1, col, lid or col)
    round_ = lambda r, a: (3-r*math.cos(a), c+r*math.sin(a))      # a: angle from the front
    def face(p, q, h=0.):      # a wall from plan point p to q, seen from outside the house (away from the point (10, c))
        a, b = np.array(nt(*p)), np.array(nt(*q)); d = b-a; L = float(np.linalg.norm(d)); d /= L; o = np.array((d[1], -d[0])); m = (a+b)/2-np.array(nt(10, c))
        return Front(a, d, L, y+h, o if o @ m > 0 else -o)
    # the back house: hotel-like wings round the stage
    R = P.intersection(box(21, 90, -40, 40)); R = max(k.polys(R), key=lambda q: q.area); k.slab(R, y-1.5, y+19.5, W, ROOF); k.cornice(R, y+19.5, .6, .9, W)
    for f in k.sides(R, y, 8):
        side = float(f.o @ ACROSS); n = max(int(f.L/3.6), 1); us = [f.L*(j+.5)/n for j in range(n)]
        if f.o @ AXIS < -.8: continue
        for j, u in enumerate(us):
            if side < -.8:      # towards the east: closed stone with small square holes
                for h in (10.2, 12.4, 14.6): k.panel(f, u-.55, u+.05, h, h+.6, .1, GLASS)
                k.window(f, u, 17., 1.4, 1.5, GLASS, W, .15); k.window(f, u, 1., 1.5, 2.8, GLASS, W, .15)
            else:
                for h, hh in ((1., 2.8), (5.2, 2.6), (8.6, 2.6), (12., 2.4), (16.2, 1.9)): k.window(f, u, h, 1.25, hh, GLASS, W, .14)
        if side > .8 or f.o @ AXIS > .8:      # the big arches with their figures, balconies under them
            m = max(int(f.L/8), 1)
            for j in range(m):
                u = f.L*(j+.5)/m
                for e in (-1.75, 1.75): k.arch(f, u+e, 8.4, 3.2, 7.4, BLUE, W, .5, .2, 12, sill=False)
                p = f(u, 12.4, .9); k.figure(p[0], p[2], p[1], 2.8, f.o, S)
            k.box(f, 1, f.L-1, 8., 8.3, 0, 1.2, W, True); k.balustrade(f, 1, f.L-1, 8.3, 1.1, 1., METAL, .9)
        for h in (4.4, 15.4): k.box(f, 0, f.L, h, h+.3, 0, .35, W, True)
    a = face((34, -24.8), (48, -24.8)); k.box(a, 1, a.L-1, 0, 5., 0, .4, (.40, .38, .34)); k.box(a, 0, a.L, 8.4, 8.8, 0, 1.6, W, True); k.balustrade(a, 0, a.L, 8.8, 1.5, 1., METAL, .9)      # loading door and loggia
    block(24, 66, -21, 21, 19.5, 23., W, ROOF); block(26, 64, -21.1, 21.1, 20.4, 22., GLASS, ROOF)      # attic with its band of glass
    block(29, 55, -14, 14, 23., 29.5, W, ROOF)      # stage tower, its ends rounded on top
    for t in (29, 55):
        q = [(float(s), 29.5+2.6*math.cos(s/14*math.pi/2)) for s in np.linspace(-14, 14, 13)]
        for (s0, h0), (s1, h1) in zip(q, q[1:]): k.quad(at(t, s0, 29.5), at(t, s1, 29.5), at(t, s1, h1), at(t, s0, h0), W); t == 29 and k.quad(at(29, s0, h0), at(29, s1, h1), at(55, s1, h1), at(55, s0, h0), ROOF)
    block(60, 70, 13, 24.6, 19.5, 24.5, W); block(58.5, 71, 11.5, 26, 24.5, 25.1, ROOF)      # the corner tower at the back
    arc = [(float(t), float(h)) for t, h in zip(np.linspace(1, 58, 17), 20.5+15.5*np.sin(np.linspace(0, 1, 17)*math.pi*.62))]      # the great steel bow over the house
    for e in (-15.5, 15.5):
        for (t0, h0), (t1, h1) in zip(arc, arc[1:]): k.beam(at(t0, e, h0), at(t1, e, h1), .9, 1.0, (.78, .75, .64))
    for (t0, h0), (t1, h1) in zip(arc[::2], arc[2::2]):
        k.beam(at(t0, -15.5, h0), at(t0, 15.5, h0), .25, .25, METAL); k.beam(at(t0, -15.5, h0), at(t1, 15.5, h1), .18, .18, METAL); k.beam(at(t0, 15.5, h0), at(t1, -15.5, h1), .18, .18, METAL)
    for t, h in (arc[9], arc[13]):
        for e in (-15.5, 15.5): k.beam(at(t, e*.85, 29.), at(t, e, h), .4, .4, METAL)
    # the round auditorium: stone with two tiers of arched windows, glass and tall columns towards the front
    A = np.linspace(-math.radians(112), math.radians(112), 29); ring = [round_(19., a) for a in A]
    body = Polygon([nt(*p) for p in ring]+[nt(22, c+17.6), nt(22, c-17.6)]); k.slab(body, y-1.5, y+16.5, W, ROOF); k.cornice(body, y+16.5, .6, .7, W)
    for i, (p, q) in enumerate(zip(ring, ring[1:])):
        f = face(p, q); a = (A[i]+A[i+1])/2
        if abs(a) < math.radians(58): k.panel(f, 0, f.L, .2, 16.4, .12, BLUE); [k.box(f, 0, f.L, h, h+.22, .1, .3, W) for h in (5., 8.8, 12.6)]; k.box(f, -.06, .06, 0, 16.4, .1, .28, W)
        else:
            k.arch(f, f.L/2, 5.4, f.L*.62, 4.2, GLASS, W, .3, .1); k.arch(f, f.L/2, 11.2, f.L*.62, 3.9, GLASS, W, .3, .1); k.box(f, 0, f.L, 10.4, 10.7, 0, .4, W, True); k.window(f, f.L/2, 1., f.L*.55, 2.8, GLASS, W, .2)
    for a in np.radians(np.linspace(-52, 52, 8)):
        t, s = round_(21.6, a); p = at(t, s, 0); k.drum(p[0], p[2], y, .5, .38, 16.6, W, 10); d = (np.array(nt(*round_(30, a)))-np.array(nt(3, c))); d /= np.linalg.norm(d)
        k.drum(p[0], p[2], y+15.6, .4, .95, 1.2, W, 10); q = at(*round_(22.2, a), 7.6); k.figure(q[0], q[2], q[1], 2.7, d, BRONZE)
    B = np.linspace(-math.radians(60), math.radians(60), 17)      # the flat curved roof over the columns
    for a, b in zip(B, B[1:]):
        for h in (16.8, 17.4): k.quad(at(*round_(18.6, a), h), at(*round_(23.4, a), h), at(*round_(23.4, b), h), at(*round_(18.6, b), h), W if h < 17 else ROOF)
        k.quad(at(*round_(23.4, a), 16.8), at(*round_(23.4, b), 16.8), at(*round_(23.4, b), 17.4), at(*round_(23.4, a), 17.4), ROOF)
    C = np.linspace(-math.radians(36), math.radians(36), 11)      # the curved porch roof over the doors
    for a, b in zip(C, C[1:]):
        for h in (4.3, 5.7): k.quad(at(*round_(19., a), h), at(*round_(24.6, a), h), at(*round_(24.6, b), h), at(*round_(19., b), h), W)
        k.quad(at(*round_(24.6, a), 4.3), at(*round_(24.6, b), 4.3), at(*round_(24.6, b), 5.7), at(*round_(24.6, a), 5.7), W)
        f = face(round_(19.1, a), round_(19.1, b)); k.box(f, .25, f.L-.25, 0, 3.4, 0, .15, DARK)
    for j, h in enumerate((.45, .3, .15)):
        q = [at(*round_(25+j*.9, a), h) for a in C]
        for a, b in zip(q, q[1:]): k.quad(a, b, (b[0], y-.5, b[2]), (a[0], y-.5, a[2]), S)
        for i in range(len(C)-1): k.quad(q[i], q[i+1], at(*round_(19, C[i+1]), h), at(*round_(19, C[i]), h), S)
    # the drum with the round-headed windows and its dark crown
    n = 32; D = [round_(13.6, j*2*math.pi/n) for j in range(n)]; drum_ = Polygon([nt(*p) for p in D]); k.slab(drum_, y+16.5, y+23.8, W, ROOF); k.cornice(drum_, y+21., .4, .5, W); k.cornice(drum_, y+23.8, .5, .8, W)
    for p, q in zip(D, D[1:]+D[:1]): f = face(p, q, 17.4); k.arch(f, f.L/2, .2, 1.35, 3.0, GLASS, W, .22, .12, 8)
    m = at(3, c, 0); k.turned(m[0], m[2], y+24.3, [(13.3, 0), (12.6, .5), (11.6, 2.4), (10.8, 2.8), (0, 3.6)], (.36, .35, .30), 16); k.turned(m[0], m[2], y+27.1, [(11.0, 0), (11.0, .35), (10.5, .35)], W, 16)
    # the two stone wings beside the front, their dark roofs sweeping up and out, and the tall columns with figures
    for e in (-1, 1):
        s0, s1 = c+e*16.5, c+e*23.; block(-4, 22, min(s0, s1), max(s0, s1), -1.5, 18.6, W, ROOF)
        f = face((-4, min(s0, s1)), (-4, max(s0, s1))); [k.box(f, 0, f.L, h, h+.12, 0, .1, S) for h in np.arange(3., 18, 3.)]
        q = [(c+e*(13.5+17*u), 19.3+3.2*u**2.2) for u in np.linspace(0, 1, 9)]
        for (s2, h2), (s3, h3) in zip(q, q[1:]):
            for d in (0, .45): k.quad(at(-8, s2, h2+d), at(-8, s3, h3+d), at(14, s3, h3+d), at(14, s2, h2+d), ROOF)
            for t in (-8, 14): k.quad(at(t, s2, h2), at(t, s3, h3), at(t, s3, h3+.45), at(t, s2, h2+.45), METAL)
        for t in (-2, 9): k.beam(at(t, c+e*21, 18.5), at(t, c+e*25, 20.4), .3, .3, METAL)
        p = at(-10, c+e*29, 0); k.drum(p[0], p[2], y-1, 1.1, 1.0, 2.0, S, 10); k.drum(p[0], p[2], y+1, .62, .46, 19., W, 12); k.drum(p[0], p[2], y+20, .46, .9, .9, W, 12); k.figure(p[0], p[2], y+20.9, 3.2, -AXIS, S)
    # the porch on round columns, hung with ivy, on the east side
    Q = [(float(t), float(c-19.5-5.5*math.sin((t+3)/23*math.pi))) for t in np.linspace(-3, 20, 11)]
    for (t0, s0), (t1, s1) in zip(Q, Q[1:]):
        for h in (4.6, 5.5): k.quad(at(t0, c-17, h), at(t0, s0, h), at(t1, s1, h), at(t1, c-17, h), W)
        f = face((t0, s0), (t1, s1)); k.panel(f, 0, f.L, 4.6, 5.5, 0, W)
        for j in range(4): u = f.L*(j+.5)/4; k.panel(f, u-.22, u+.22, 5.5-(.9+((j*7+int(t0*3)) % 5)*.45), 5.7, .08, (.22, .32, .16))
    for t, s in Q[1::2]: p = at(t, s+.5, 0); k.drum(p[0], p[2], y, .36, .32, 4.6, W, 10)
    ship(k, y); oldfront(k, y)


def ship(k, y):      # the terrace in the shape of a ship's bow, in the pond before the theatre
    HULL, DECK = (.30, .31, .32), (.62, .58, .50); q = np.array(SHIP); m = q.mean(0)
    top = np.clip(1.3+5.2*((-38-q[:, 0])/32.6).clip(0, 1)**1.7, 1.3, 6.5); low = m+(q-m)*np.array((.82, .7))
    T = [nt3(t, s, h, y) for (t, s), h in zip(q, top)]; L = [nt3(t, s, -1., y) for t, s in low]; n = len(q)
    for i in range(n):
        j = (i+1) % n; k.quad(L[i], L[j], T[j], T[i], HULL)
        for d in (.33, .66): k.beam(*(tuple(np.array(a)+(np.array(b)-a)*d) for a, b in ((L[i], T[i]), (L[j], T[j]))), .1, .1, (.22, .23, .24))
        k.beam(T[i], T[j], .3, .35, (.42, .27, .16)); k.beam((T[i][0], T[i][1]+1, T[i][2]), (T[j][0], T[j][1]+1, T[j][2]), .08, .08, IRON); k.beam(T[i], (T[i][0], T[i][1]+1, T[i][2]), .08, .08, IRON)
    mid = nt3(-42., .5, 1.3, y)
    for i in range(n): k.tri(T[i], T[(i+1) % n], mid, DECK)
    k.beam(nt3(-50, 1.5, 2.6, y), nt3(-84, 2.4, 11.5, y), .32, .32, (.34, .27, .20)); k.beam(nt3(-58, 1.7, 1., y), nt3(-58, 1.7, 4.7, y), .3, .3, IRON)


def oldfront(k, y):      # the gable and arches of the lost old theatre, lying half under water in the pond beside the ship
    W = (.86, .84, .78); o = np.array((-48., -20.5)); a = np.array((-.93, .36)); a /= np.linalg.norm(a); b = np.array((-a[1], a[0])); b = b if b[1] < 0 else -b      # a: along the front, b: up its leaning face, away from the ship
    f = lambda u, v, e=0.: nt3(*(o+a*u+b*v*.94), -.55+v*.34+e, y)
    face = lambda Q, col, e: [k.quad(f(*Q[0], e), f(*Q[1], e), f(*Q[2], e), f(*Q[3], e), col)]
    face([(-8, 0), (8, 0), (8, 3.4), (-8, 3.4)], W, 0)
    k.tri(f(-7, 3.4), f(7, 3.4), f(0, 6.), W)
    for p, q in (((-7, 3.4), (0, 6.)), ((0, 6.), (7, 3.4)), ((-8, 3.4), (8, 3.4)), ((-8, 2.9), (8, 2.9))): k.beam(f(*p, .25), f(*q, .25), .35, .3, W)
    for j in range(5):
        u = -6+j*3.; H = [(u+1.05*math.cos(t), 1.6+1.05*math.sin(t)) for t in np.linspace(0, math.pi, 7)]
        face([(u-1.05, .2), (u+1.05, .2), (u+1.05, 1.6), (u-1.05, 1.6)], DARK, .06)
        for p, q in zip(H, H[1:]): k.tri(f(u, 1.6, .06), f(*p, .06), f(*q, .06), DARK)
    for j in range(6): u = -7.5+j*3.; k.beam(f(u, 0, .35), f(u, 2.9, .35), .4, .4, W)


def ziggurat(k, P):
    c = P.centroid; y = level(k, P); R = math.sqrt(P.area/math.pi); S, FLOOR = (.78, .66, .45), (.66, .59, .46); per, turns, H = 56, 4.5, 11.6; n = int(per*turns); rise = H/(turns+.5)
    q = lambda a, r, h: (c.x+math.cos(a+.25)*r, y+h, c.y+math.sin(a+.25)*r)      # it starts just past the doorway
    rad = lambda u: R-.55-(R*.68)*u/turns      # u: turns gone; the terrace climbs and draws in
    for j in range(n):
        u0, u1 = j/per, (j+1)/per; a0, a1 = 2*math.pi*u0, 2*math.pi*u1; r0, r1 = rad(u0), rad(u1); h0, h1 = rise*(u0+.5), rise*(u1+.5); b0, b1 = (max(h-rise, -1.) for h in (h0, h1))
        k.quad(q(a0, r0+.55, b0), q(a1, r1+.55, b1), q(a1, r1, h1+.55), q(a0, r0, h0+.55), S)      # leaning brick wall with its parapet
        k.beam(q(a0, r0-.1, h0+.6), q(a1, r1-.1, h1+.6), .42, .18, STONE)
        i0, i1 = max(rad(u0+1)+.4, 0), max(rad(u1+1)+.4, 0)
        k.quad(q(a0, r0-.3, h0-.4), q(a1, r1-.3, h1-.4), q(a1, i1, h1-.4), q(a0, i0, h0-.4), FLOOR); k.quad(q(a0, r0-.3, h0-.4), q(a1, r1-.3, h1-.4), q(a1, r1-.3, h1+.55), q(a0, r0-.3, h0+.55), S)
    u = turns; k.quad(q(2*math.pi*u, rad(u)+.55, H-1.6), q(2*math.pi*u, rad(u+1), H-1.6), q(2*math.pi*u, rad(u+1), H), q(2*math.pi*u, rad(u)+.55, H), S)
    k.turned(c.x, c.y, y, [(rad(turns)-.2, 0), (rad(turns)-.7, H), (0, H+.05)], S, 24)
    # the straight white stair up its north side, between two stone walls
    d = np.array((-.25, -.97)); d /= np.linalg.norm(d); o = np.array((-d[1], d[0])); m = np.array((c.x, c.y)); at = lambda r, s, h: (float(m[0]+d[0]*r+o[0]*s), float(y+h), float(m[1]+d[1]*r+o[1]*s)); r0, r1 = R+2.6, R*.2; steps = 24
    for j in range(steps):
        a, b = r0+(r1-r0)*j/steps, r0+(r1-r0)*(j+1)/steps; h = H*(j+1)/steps; k.quad(at(a, -1.25, h-H/steps), at(a, 1.25, h-H/steps), at(a, 1.25, h), at(a, -1.25, h), PALE); k.quad(at(a, -1.25, h), at(a, 1.25, h), at(b, 1.25, h), at(b, -1.25, h), WHITE)
    for e in (-1, 1):
        for s in (e*1.25, e*2.0): k.quad(at(r0+.6, s, -1), at(r1, s, -1), at(r1, s, H+.9), at(r0+.6, s, 1.), WHITE)
        k.quad(at(r0+.6, e*1.25, 1.), at(r0+.6, e*2., 1.), at(r1, e*2., H+.9), at(r1, e*1.25, H+.9), WHITE); k.quad(at(r0+.6, e*1.25, -1), at(r0+.6, e*2., -1), at(r0+.6, e*2., 1.), at(r0+.6, e*1.25, 1.), WHITE)
    # the doorway towards the east, a little temple front
    f = Front((c.x+rad(1.)+.9, c.y-2.), (0, 1), 4., y, (1, 0)); k.box(f, .2, 3.8, -.5, 4.3, -2.6, 0, W_DOOR, True); k.box(f, 1.3, 2.7, 0, 3., 0, .06, DARK)
    for u in (.65, 3.35): k.pillar(f, u, 0, 3.6, .24, .35, WHITE, 8)
    k.box(f, .1, 3.9, 3.6, 4.1, 0, .65, WHITE, True); k.gable(f, 2., 4.1, 3.9, 1.1, WHITE, -.2, .65)


W_DOOR = (.87, .84, .76)

def mupa(k):
    """travertine blocks with narrow upright slits; to the Danube a stone portico with thin columns and stairs, towards the theatre a glass front in a stone frame; a low vault over the great hall"""
    P = [q for i in MUPAS for q in k.at.get(i, ())]; U = shapely.union_all([p.buffer(.05) for p, _ in P]); y = min(b['y'] for _, b in P); S, T, DK = (.80, .73, .62), (.74, .66, .55), (.27, .26, .25)
    for p, b in P: k.blank(b)
    U = max(k.polys(U), key=lambda q: q.area)
    def top(f):      # the lowest roof along a wall of the whole outline
        h = []
        for t in (.1, .3, .5, .7, .9):
            x, _, z = f(f.L*t, 0, -1.5); h += [b['y']+b['h']-y for p, b in P if p.contains(Point(x, z))]
        return min(h) if h else 17.
    for f in k.sides(U, y, 4, .6):
        H = top(f); L = f.L
        if f.o @ (-.99, .1) > .93 and L > 28:      # the river front
            k.panel(f, 2, L-2, .2, H-2.4, .15, BLUE); n = int(L/2.4); [k.box(f, L*j/n-.05, L*j/n+.05, .2, H-2.4, .15, .3, SILVER) for j in range(1, n)]; [k.box(f, 2, L-2, h, h+.16, .15, .3, SILVER) for h in np.arange(4.2, H-3, 4.2)]
            for u in (0, L-2.6): k.box(f, u, u+2.6, -1, H+.4, 0, 5.4, S)
            k.box(f, 2.6, L-2.6, H-2.4, H+.4, 0, 5.4, S)
            for j in range(1, 6): k.pillar(f, 2.6+(L-5.2)*j/6, 0, H-2.4, .42, 4.4, T)
            for j in range(6): k.box(f, 2.6, L-2.6, -1, 1.5-.25*j, 0 if j == 0 else 5.4+.55*(j-1), 5.4+.55*j, (.55, .54, .51))
        elif f.o @ (-.48, -.877) > .9 and L > 30:      # the glass front towards the theatre
            k.panel(f, 1.5, L-1.5, .2, H-1.6, .15, (.33, .40, .42)); n = int(L/2.2); [k.box(f, L*j/n-.05, L*j/n+.05, .2, H-1.6, .15, .32, SILVER) for j in range(1, n)]; [k.box(f, 1.5, L-1.5, h, h+.16, .15, .3, SILVER) for h in np.arange(4.0, H-2.5, 4.0)]
            for u in (0, L-1.8): k.box(f, u, u+1.8, -1, H+.3, 0, 2.6, S)
            k.box(f, 1.8, L-1.8, H-1.6, H+.3, 0, 2.6, S); m = max(int(L/8), 2); [k.box(f, L*j/m-.22, L*j/m+.22, -1, H-1.6, 1.9, 2.3, T) for j in range(1, m)]
        else:
            k.box(f, 0, L, -1, 1.4, 0, .25, T); rnd = np.random.default_rng(int(L*10)); n = max(int(L/2.4), 1)
            for h in np.arange(3.0, H-3, 3.6):
                for j in range(n):
                    if rnd.random() < .45: u = L*(j+.3+.4*rnd.random())/n; w = .22+.22*rnd.random(); k.panel(f, u-w, u+w, h, h+1.5+1.3*rnd.random(), .12, (.17, .22, .24))
    for p, b in (q for i in (1381325377,) for q in k.at.get(i, ())):      # the vault of the great hall
        x0, z0, x1, z1 = p.bounds; top_ = b['y']+b['h']+.1; rows = []
        for t in np.linspace(.03, .97, 13):
            x = x0+(x1-x0)*t; w = p.intersection(LineString([(x, z0-5), (x, z1+5)]))
            if not w.is_empty: rows.append((float(x), w.bounds[1]+1, w.bounds[3]-1, float(top_+4.2*math.sin(math.pi*t)**.7)))
        for i, (a, c) in enumerate(zip(rows, rows[1:])): k.quad((a[0], a[3], a[1]), (c[0], c[3], c[1]), (c[0], c[3], c[2]), (a[0], a[3], a[2]), DK if i % 2 else (.32, .31, .29))
        for r in (rows[0], rows[-1]): k.quad((r[0], top_, r[1]), (r[0], top_, r[2]), (r[0], r[3], r[2]), (r[0], r[3], r[1]), DK)
        for j in (1, 2):
            m = (rows[0][0], top_, rows[0][j])
            for a, c in zip(rows, rows[1:]): k.quad((a[0], top_, a[j]), (c[0], top_, c[j]), (c[0], c[3], c[j]), (a[0], a[3], a[j]), DK)


# ---------------------------------------------------------------- Bálna
def warehouse(k, P):
    """one of the two brick warehouses, as a whole rectangle (the glass roof hides the mapped slant of its inner side)"""
    c = np.array(shapely.geometry.polygon.orient(P.simplify(.5), 1).exterior.coords)[:-1]; far = np.array((448., 1555.))
    a, b = max(((c[i], c[(i+1) % len(c)]) for i in range(len(c)) if np.hypot(*(c[(i+1) % len(c)]-c[i])) > 50), key=lambda e: np.hypot(*((e[0]+e[1])/2-far)))
    L = float(np.hypot(*(b-a))); d = (b-a)/L; o = np.array((d[1], -d[0])); W = float(max(abs((q-a) @ o) for q in c)); y = level(k, P)
    BRICK, CREAM, SLATE, H, R = (.64, .34, .25), (.83, .76, .61), (.30, .32, .34), 9.6, 4.4
    f = Front(a, d, L, y, o); walls = [f, Front(a-o*W+d*L, -d, L, y, -o), Front(a-o*W, o, W, y, -d), Front(a+d*L, -o, W, y, d)]
    for n, w in enumerate(walls):
        k.panel(w, 0, w.L, -1, H, 0, BRICK); k.box(w, 0, w.L, -1, 1.0, 0, .18, (.62, .58, .50)); k.box(w, 0, w.L, 4.7, 5.05, 0, .2, CREAM); k.box(w, 0, w.L, H-.5, H, 0, .35, CREAM)
        for h in (2.0, 3.0, 6.6, 7.6): k.panel(w, 0, w.L, h, h+.22, .03, CREAM)
        for u in (0, w.L-.7): k.box(w, u, u+.7, -1, H, 0, .22, CREAM)
        m = max(int(round(w.L/(4.0 if n < 2 else 4.6))), 1)
        for j in range(m):
            u = w.L*(j+.5)/m; k.arch(w, u, 1.1, 2.0, 3.2, GLASS, CREAM, .32, .08, 6, sill=False); k.arch(w, u, 5.7, 1.5, 2.7, GLASS, CREAM, .28, .08, 6)
        if n >= 2:      # gable ends
            k.tri(w(0, H, 0), w(w.L, H, 0), w(w.L/2, H+R, 0), BRICK)
            for h in (.9, 2.0): k.panel(w, w.L/2*h/R+.3, w.L-w.L/2*h/R-.3, H+h, H+h+.25, .04, CREAM)
            k.arch(w, w.L/2, H+2.4, .8, 1.1, GLASS, CREAM, .2, .06, 6)
    for e, q in ((.7, 1), (-W-.7, -1)): k.quad(f(-.7, H-.1, e), f(L+.7, H-.1, e), f(L+.7, H+R+.15, -W/2), f(-.7, H+R+.15, -W/2), SLATE)


def whale(k, P):
    y = level(k, P); a, b = np.array((379.9, 1482.6)), np.array((484., 1590.)); L = float(np.hypot(*(b-a))); d = (b-a)/L; o = np.array((d[1], -d[0])); n = 44; rows = []
    PANE, SKIN, GREEN, FR = [(.45, .57, .66), (.52, .63, .70)], [(.85, .87, .88), (.79, .82, .84)], [(.20, .33, .31), (.25, .39, .36)], (.88, .89, .88); hs = lambda t: float(np.interp(t, [0, .05, .3, .48, .66, .8, .9, .965], [14., 13.6, 13.2, 15.5, 20.5, 21.5, 20, 17.]))
    for i in range(n+1):
        t = .002+.963*i/n; m = a+d*L*t; w = P.intersection(LineString([m-o*60, m+o*60]))
        if w.is_empty: continue
        q = np.array([p for g in (w.geoms if hasattr(w, 'geoms') else [w]) for p in g.coords]); s = (q-m) @ o; e0, e1 = s.min(), s.max(); H = hs(t); mid, r = (e0+e1)/2, (e1-e0)/2; base = 8. if t < .52 else max(0., 8*(1-(t-.52)/.14)); p = []
        for v in np.linspace(0, math.pi, 13): c, z = math.cos(v), math.sin(v); x = m+o*(mid+r*np.sign(c)*abs(c)**.75); p.append((float(x[0]), y+base+(H-base)*z**.8, float(x[1])))
        rows.append([(p[0][0], y-1, p[0][2]), *p, (p[-1][0], y-1, p[-1][2])])
    for i, (A, B) in enumerate(zip(rows, rows[1:])):
        for j in range(len(A)-1):
            if j in (0, len(A)-2): k.quad(A[j], A[j+1], B[j+1], B[j], GREEN[i % 2]); k.beam(A[j], B[j+1] if i % 2 else B[j], .1, .1, FR); continue
            side = j in (1, 2, 3, len(A)-5, len(A)-4, len(A)-3); k.tri(A[j], A[j+1], B[j+1], SKIN[(i+j) % 2]); k.tri(A[j], B[j+1], B[j], PANE[(i+j) % 2] if side or (i*3+j) % 3 == 0 else SKIN[(i+j+1) % 2])
            for q in (B[j+1], B[j], A[j+1]): k.beam(A[j], q, .1, .1, FR)
    E = rows[-1]; c = np.mean(E, 0); front = lambda p, e: (float(p[0]+d[0]*e), float(p[1]), float(p[2]+d[1]*e))
    for p, q in zip(E[1:-1], E[2:-1]):      # the south front: a wall of dark green glass under the white hood that leans out over it
        k.quad(p, q, front(q, 2.2*max(0, (q[1]-y-6)/11)), front(p, 2.2*max(0, (p[1]-y-6)/11)), SKIN[0]); k.beam(front(p, 2.2*max(0, (p[1]-y-6)/11)), front(q, 2.2*max(0, (q[1]-y-6)/11)), .3, .3, FR)
    for j, (p, q) in enumerate(zip(E, E[1:]+E[:1])):
        p, q = np.array(p), np.array(q)
        for s in range(3):
            u0, u1 = s/3, (s+1)/3; A, B, C, D = c+(p-c)*u0, c+(q-c)*u0, c+(q-c)*u1, c+(p-c)*u1; k.tri(tuple(A), tuple(B), tuple(C), GREEN[(j+s) % 2]); k.tri(tuple(A), tuple(C), tuple(D), GREEN[(j+s+1) % 2])
            for u, v in ((A, C), (D, C), (A, D)): k.beam(front(u, .08), front(v, .08), .09, .09, (.62, .68, .66))
    f = Front(a, (-o[0], -o[1]), 0, y, -d); w = 7.; q = [(-w, 0, 0), (w, 0, 0), (w, 10, 1.5), (-3., 17., 5), (-w, 11, 2.)]; m = f(0, 6, 4.5)      # the broken crystal of its front
    for (u0, h0, e0), (u1, h1, e1) in zip(q, q[1:]+q[:1]): k.tri(f(u0, h0, e0), f(u1, h1, e1), m, GREEN[0]); k.beam(f(u0, h0, e0), f(u1, h1, e1), .22, .22, FR); k.beam(f(u0, h0, e0), m, .16, .16, FR); [k.beam(f(u0+(u1-u0)*t, h0+(h1-h0)*t, e0+(e1-e0)*t), m, .1, .1, FR) for t in (.33, .66)]

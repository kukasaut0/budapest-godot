"""City Park (Városliget): Vajdahunyad Castle, the House of Music, the Museum of Ethnography and two sights of the zoo. Called by build_data.py, in the
inner city only: prepare() completes the map's tags before the buildings are made, build() adds what outlines cannot give.
Mapped: all outlines, also of each tower of the castle.
Published (hu.wikipedia.org): the gate's left tower 37 m, the German tower 50 m with an onion dome, the gate 10.5 m wide, what each part copies (Apostles' tower:
clock tower of Segesvár; Katalin tower: Katalin gate of Brassó; domed main entrance: Károly gate of Gyulafehérvár), the chapel's single tower and portal of Ják.
House of Music (Architectural Record, zenehaza.hu): 145 openings in the roof, 94 glass panels up to almost 12 m high, a roof thin at the rim and up to 7.3 m deep,
gold leaves underneath. Museum: both wings lie on a circle 1 km across, so their ends rise 20 m over the mapped 280 m; grid of light metal on glass.
Elephant House: minaret 31 m, its balcony at 17.86 m.
Guessed: every other height, all colours, windows and ornament, size and place of the roof openings, the shape of the great rock."""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
STONE, PALE, DARK, GLASS, TILE, SLATE, COPPER = (.74, .69, .59), (.84, .80, .71), (.05, .055, .06), (.25, .31, .33), (.52, .25, .18), (.30, .31, .33), (.33, .50, .43)
GATE, BLUNT, NEBOJSZA, APOSTLES, GOTHIC, FRENCH, RENAISSANCE, BAROQUE, GERMAN, KATALIN, KNIGHTS, CLOISTER, CHAPEL = 1070741274, 1344462346, 1070741271, 1070741272, 1344462345, 1344462344, 131749460, 18446911, 1344462348, 1344462350, 496365726, 19016, 25221552
MUSIC, MUSEUM, ELEPHANTS, ROCK, BATHS = 759007872, 13957874, 25225154, 419586780, 19023
_t = lambda h, shape='flat', rh=0, wall='#cbbfa6', roof='#8f4632', levels=None: {'height': str(h), 'roof:shape': shape, 'roof:height': str(rh), 'building:colour': wall, 'roof:colour': roof, **({'building:levels': str(levels)} if levels else {})}
TAGS = {GATE: _t(37, 'pyramidal', 13), BLUNT: _t(13.5), NEBOJSZA: _t(31, 'pyramidal', 11), APOSTLES: _t(36, 'pyramidal', 15), GOTHIC: _t(18, 'hipped', 6.5, levels=3), FRENCH: _t(17, 'hipped', 6, '#d3c5a6', levels=3),
        RENAISSANCE: _t(20, 'hipped', 6, '#d8cbb0', levels=3), BAROQUE: _t(18.5, 'hipped', 5, '#e2d3a8', levels=3), GERMAN: _t(16, wall='#d3c5a6'), KATALIN: _t(33, 'pyramidal', 11), KNIGHTS: _t(16.5, 'hipped', 6, levels=2),
        CLOISTER: _t(6.5, 'hipped', 1.8, '#d5cab2'), CHAPEL: _t(14.5, 'gabled', 6, '#d9ceb6'), ELEPHANTS: _t(8.5, wall='#d9c9a3', roof='#6f8f8c')}
PLAIN = {*TAGS, MUSIC, MUSEUM, ROCK} - {BAROQUE}      # monuments.py leaves the fronts of these alone


def prepare(final):
    for it in final:
        if it['id'] in TAGS: it['t'] = {**TAGS[it['id']], **it['t']}      # what the map knows wins
        elif it['id'] == BATHS: it['t'] = {'building:colour': '#dfb863', **it['t']}
        elif it['id'] == MUSIC: it['outline'] = it['g']; q = it['g'].buffer(-9).buffer(5); it['g'] = shapely.geometry.polygon.orient(Polygon(max(shapely.get_parts(q), key=lambda p: p.area).exterior).simplify(.1), 1); it['t'] = {**it['t'], **_t(6.8, wall='#3a4044', roof='#4a4d50')}
        elif it['id'] == ROCK: it['outline'] = it['g']; it['g'] = shapely.geometry.polygon.orient(max(shapely.get_parts(it['g'].buffer(-5)), key=lambda p: p.area), 1); it['t'] = {**it['t'], **_t(2.5, wall='#8d8a82', roof='#8d8a82')}
        elif it['id'] == MUSEUM: it['outline'] = Polygon(it['g'].exterior).buffer(3, join_style='mitre').buffer(-3, join_style='mitre'); it['g'] = shapely.geometry.polygon.orient(max(shapely.get_parts(it['g'].buffer(-.6)), key=lambda p: p.area), 1); it['t'] = {**it['t'], **_t(1.2, wall='#8f9490', roof='#5d7a3c')}


def yard(final):      # the baths' yards are paved, not lawn
    return shapely.union_all([Polygon(r) for it in final if it['id'] == BATHS for r in it['g'].interiors])


def build(g):
    beam, drum, dome, ground, sink = (g[k] for k in ('beam', 'drum', 'dome', 'ground', 'props')); n0 = len(sink.v); at = {}
    for k, r in zip(g['kept'], g['rec']): at.setdefault(k['id'], []).append((k, r))
    A = lambda p: np.array(p, float); up = lambda o: (float(o[0]), 0., float(o[1]))
    def sides(P, least=1.5, tol=.25):      # corner, direction, way out, length
        c = A(shapely.geometry.polygon.orient(P.simplify(tol), 1).exterior.coords)
        for a, b in zip(c, c[1:]):
            L = float(np.hypot(*(b-a)))
            if L >= least: d = (b-a)/L; yield a, d, A((d[1], -d[0])), L
    def frame(a, d, o): return lambda u, y, e: (float(a[0]+d[0]*u+o[0]*e), float(y), float(a[1]+d[1]*u+o[1]*e))
    def free(P, a, d, o, L, h):      # does this side look into the open?
        p = Point(*(a+d*L/2+o*1.2)); return not any(k['g'].contains(p) and r['y']+r['h'] > h for v in at.values() for k, r in v if k['g'] is not P)
    def blank(r): r['e'] = [[2]*len(e) for e in r['e']]
    def cone(x, z, y, r, h, col=TILE, n=8): drum(x, z, y, r, .04, h, col, n); drum(x, z, y+h-.1, .07, .05, 1.1, DARK, 4)
    def turret(x, z, y, r, h, tip, wall=STONE, roof=TILE, n=8): drum(x, z, y, r, r, h, wall, n); drum(x, z, y+h, r*1.2, r*1.2, .3, wall, n); cone(x, z, y+h+.3, r*1.2, tip, roof, n)
    def pointed(f, o, u, y, w, h, trim=PALE, e=.08):      # window with a pointed head
        R = w/2; sink.quad(f(u-R, y, e), f(u+R, y, e), f(u+R, y+h-w*.9, e), f(u-R, y+h-w*.9, e), DARK); sink.tri(f(u-R, y+h-w*.9, e), f(u+R, y+h-w*.9, e), f(u, y+h, e), DARK)
        for s in (-1, 1): beam(f(u+s*R, y, e), f(u+s*R, y+h-w*.9, e), .22, .24, trim, up(o)); beam(f(u+s*R, y+h-w*.9, e), f(u, y+h+.1, e), .22, .24, trim, up(o))
        beam(f(u-R-.2, y-.1, e), f(u+R+.2, y-.1, e), .4, .2, trim); beam(f(u, y, e+.02), f(u, y+h-w*.8, e+.02), .1, .1, trim, up(o))
    def rounded(f, o, u, y, w, h, col=DARK, trim=PALE, e=.08, n=8):
        R = w/2; s = h-R; P = [(u+R*math.cos(t), y+s+R*math.sin(t)) for t in np.linspace(0, math.pi, n+1)]; sink.quad(f(u-R, y, e), f(u+R, y, e), f(u+R, y+s, e), f(u-R, y+s, e), col)
        for (a0, b0), (a1, b1) in zip(P, P[1:]): sink.tri(f(u, y+s, e), f(a0, b0, e), f(a1, b1, e), col); beam(f(a0, b0, e), f(a1, b1, e), .3, .3, trim, up(o))
        for q in (u-R, u+R): beam(f(q, y, e), f(q, y+s, e), .3, .3, trim, up(o))
    def merlons(P, y, col=STONE, step=1.7, h=1.1, e=.1):
        for a, d, o, L in sides(P, .9):
            f = frame(a, d, o); beam(f(0, y+.2, e), f(L, y+.2, e), .5, .5, col); n = max(int(L/step), 1)
            for k in range(n): u = L*(k+.5)/n; beam(f(u, y+.4, e), f(u, y+.4+h, e), step*.55, .45, col, up(o))
    def gallery(P, y, h=2.6, col=STONE, e=.7):      # a storey that stands out on brackets, as over a defended tower
        for a, d, o, L in sides(P, 2.):
            f = frame(a, d, o); n = max(int(round(L/1.5)), 2); q = [f(-e, y, e), f(L+e, y, e), f(L+e, y+h, e), f(-e, y+h, e)]; sink.quad(*q, col); sink.quad(f(0, y, 0), f(L, y, 0), f(L+e, y, e), f(-e, y, e), col); sink.quad(f(0, y+h, 0), f(L, y+h, 0), f(L+e, y+h, e), f(-e, y+h, e), col)
            for k in range(n+1): u = L*k/n; beam(f(u, y-1.1, .1), f(u, y, e*.8), .4, .4, PALE)
            for k in range(n): u = L*(k+.5)/n; sink.quad(f(u-.28, y+1., e+.03), f(u+.28, y+1., e+.03), f(u+.28, y+1.9, e+.03), f(u-.28, y+1.9, e+.03), DARK)
            beam(f(-e, y+h, e), f(L+e, y+h, e), .3, .3, PALE)
    def tower(i, levels, corner=None):      # pointed windows on the free sides of a tower, small turrets on its corners
        for k, r in at.get(i, []):
            P = k['g']; y = r['y']; top = y+r['h']; blank(r)
            for a, d, o, L in sides(P, 4.):
                f = frame(a, d, o)
                for h in levels:
                    if free(P, a, d, o, L, y+h+2.5): pointed(f, o, L/2, y+h, 1.1, 2.6)
            if corner:
                rad, h, tip = corner
                for x, z in list(P.minimum_rotated_rectangle.exterior.coords)[:4]: turret(x, z, top-1.4, rad, h, tip)
            return P, y, top

    # the castle is modelled in tools/blender/vajdahunyad.py and put in by landmarks.py

    # ---------------- House of Music
    for k, r in at.get(MUSIC, []):
        P = shapely.geometry.polygon.orient(k['outline'].simplify(.15), 1); Q = k['g']; blank(r); y = ground(*P.centroid.coords[0]); rng = np.random.default_rng(759); x0, z0, x1, z1 = P.bounds; shapely.prepare(P)
        inner = P.buffer(-1.4); shapely.prepare(inner); H = []
        for rad in sorted(rng.uniform(.75, 2.6, 145), reverse=True):      # as many openings as the real roof has; where and how large is guessed
            for _ in range(900):
                q = Point(rng.uniform(x0, x1), rng.uniform(z0, z1))
                if inner.contains(q) and inner.exterior.distance(q) > rad and all(q.distance(c) > rad+s+.55 for c, s in H): H.append((q, rad)); break
        holes = [Polygon([(c.x+s*math.cos(t), c.y+s*math.sin(t)) for t in np.arange(12)*math.pi/6]) for c, s in H]; R = P.difference(shapely.union_all(holes)); rim = P.exterior; shapely.prepare(rim)
        def deep(x, z): return min(rim.distance(Point(x, z))/13, 1)
        def low(x, z): t = deep(x, z); return y+9.0+(1.5*math.sin(x*.16+.6)*math.cos(z*.14)-1.1)*min(t*2, 1)
        def high(x, z): t = deep(x, z); return y+9.4+3.6*t*(2-t)+.7*t*math.sin(x*.12)*math.sin(z*.15+1)
        for i in np.arange(x0, x1, 5.):
            for j in np.arange(z0, z1, 5.):
                for t in g['cdt'](shapely.box(i, j, i+5, j+5).intersection(R)): t = [c[:2] for c in t]; sink.tri(*[(a, high(a, b), b) for a, b in t], (.80, .79, .74)); sink.tri(*[(a, low(a, b), b) for a, b in t], (.60, .45, .20))
        for ring in [shapely.segmentize(P, 3).exterior, *(h.exterior for h in holes)]:
            c = list(ring.coords)
            for a, b in zip(c, c[1:]): sink.quad((a[0], low(*a), a[1]), (b[0], low(*b), b[1]), (b[0], high(*b), b[1]), (a[0], high(*a), a[1]), (.84, .82, .76))
        E = Q.buffer(.25).exterior; n = 94; C = [E.interpolate(t*E.length/n).coords[0] for t in range(n+1)]
        for a, b in zip(C, C[1:]): sink.quad((a[0], y-1, a[1]), (b[0], y-1, b[1]), (b[0], low(*b)+.4, b[1]), (a[0], low(*a)+.4, a[1]), GLASS); beam((a[0], y-1, a[1]), (a[0], low(*a)+.3, a[1]), .1, .1, (.55, .55, .53))
        eave = P.difference(Q.buffer(.5)); shapely.prepare(eave)      # gold leaves where one can stand below them
        for _ in range(2600):
            a, b = rng.uniform(x0, x1), rng.uniform(z0, z1)
            if not eave.contains(Point(a, b)) or any(c.distance(Point(a, b)) < s+.3 for c, s in H): continue
            t = rng.uniform(0, 6.28); u, v = A((math.cos(t), math.sin(t)))*.42, A((-math.sin(t), math.cos(t)))*.26; h = low(a, b)-rng.uniform(.12, .5); s = rng.uniform(.8, 1.15)
            sink.quad((a-u[0], h, b-u[1]), (a-v[0], h+.05, b-v[1]), (a+u[0], h+.1, b+u[1]), (a+v[0], h+.05, b+v[1]), (.72*s, .55*s, .25*s))
        print('House of Music: openings', len(H))

    # ---------------- zoo: the great artificial rock, as a field of heights with ledges; 34 m is from memory, the shape guessed
    for k, r in at.get(ROCK, []):
        P = k['outline']; blank(r); rim = P.exterior; shapely.prepare(P); shapely.prepare(rim); x0, z0, x1, z1 = P.bounds; big = shapely.maximum_inscribed_circle(P, 1.).length; rng = np.random.default_rng(419); peaks = [(P.centroid.x, P.centroid.y, 1.)]
        while len(peaks) < 9:
            q = Point(rng.uniform(x0, x1), rng.uniform(z0, z1))
            if P.contains(q) and rim.distance(q) > 6: peaks.append((q.x, q.y, rng.uniform(.35, .8)))
        def rock(x, z):
            t = min(rim.distance(Point(x, z))/big, 1); h = max(p*max(1-math.hypot(x-a, z-b)/(30*p+8), 0)**.75 for a, b, p in peaks); h = 34*min(h, 1)*min(t*2.6, 1)**.6
            return ground(x, z)-.3+(round(h/3.2)*3.2*.6+h*.4 if h > 2 else h)+(1.2*math.sin(x*.9+z*.4)*math.sin(z*.8-x*.3) if h > 3 else 0)
        for i in np.arange(x0, x1, 2.6):
            for j in np.arange(z0, z1, 2.6):
                for t in g['cdt'](shapely.box(i, j, i+2.6, j+2.6).intersection(P)):
                    v = [A((c[0], rock(*c[:2]), c[1])) for c in t]; n = np.cross(v[1]-v[0], v[2]-v[0]); flat = abs(n[1])/(np.linalg.norm(n)+1e-9); s = .9+.2*math.sin(i*2.1+j*1.3); sink.tri(*[tuple(p) for p in v], (.30*s, .37*s, .20*s) if flat > .85 and i % 3 < 1.6 else (.50*s, .47*s, .41*s))

    # ---------------- zoo: the Elephant House
    for k, r in at.get(ELEPHANTS, []):
        P = k['g']; y = r['y']; top = y+r['h']; c = P.representative_point() if not P.contains(P.centroid) else P.centroid; TQ, IVORY = (.17, .46, .47), (.85, .79, .64); blank(r)
        for a, d, o, L in sides(P, 3.):
            f = frame(a, d, o); n = max(int(round(L/3.6)), 1); beam(f(0, top, .1), f(L, top, .1), .6, .5, TQ)
            for j in range(n): rounded(f, o, L*(j+.5)/n, y+.6, 1.9, 5., DARK, TQ)
        drum(c.x, c.y, top-.2, 6.4, 6.4, 2.6, IVORY, 20); drum(c.x, c.y, top+2.4, 6.9, 6.9, .5, TQ, 20); dome(c.x, c.y, top+2.9, 6.5, 6.8, TQ); drum(c.x, c.y, top+9.6, .3, .04, 2.4, (.75, .60, .25), 6)
        V = [Point(p) for p in P.minimum_rotated_rectangle.exterior.coords[:4]]; V.sort(key=lambda p: P.exterior.distance(p)); p = V[0]; q = A((p.x, p.y)); w = A((c.x, c.y))-q; q = q+w/np.hypot(*w)*2.6; x, z = q      # where the minaret stands is guessed
        drum(x, z, y, 2.1, 1.9, 9.5, IVORY, 12); drum(x, z, y+9.5, 1.5, 1.25, 8.36, IVORY, 12); [drum(x, z, y+h, 1.62, 1.62, .4, TQ, 12) for h in (9.4, 13.)]; drum(x, z, y+16.9, 1.3, 2.3, .96, TQ, 12); drum(x, z, y+17.86, 2.3, 2.3, .12, IVORY, 12)
        for t in np.arange(12)*math.pi/6: beam((x+2.2*math.cos(t), y+17.9, z+2.2*math.sin(t)), (x+2.2*math.cos(t), y+18.9, z+2.2*math.sin(t)), .1, .1, IVORY)
        drum(x, z, y+18.85, 2.25, 2.25, .1, IVORY, 12); drum(x, z, y+17.9, 1.05, 1.0, 5.2, IVORY, 12); drum(x, z, y+23.1, 1.4, 1.4, .3, TQ, 12); dome(x, z, y+23.4, 1.25, 3.2, TQ); drum(x, z, y+26.4, .28, .03, 4.6, (.75, .60, .25), 6)      # 31 m
    print('City Park: triangles', (len(sink.v)-n0)//3)

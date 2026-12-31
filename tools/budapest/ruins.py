"""Roman and medieval ruins in the whole city: foundation walls, broken houses, the aqueduct along Szentendrei út, the two amphitheatres of Aquincum; and the women with umbrellas in Óbuda.
Called by build_data.py for the inner city and every block: prepare() takes the civil amphitheatre out of the houses, level() sinks the arena of the military one, build() draws walls (loaded near by, from grounds.py), whole() the amphitheatres, the aqueduct and the statues (always loaded). streets.py leaves the walls listed by mine() alone.
Mapped: every wall, pier and outline. From free photographs (looked at only): the military amphitheatre is a grass bowl below the street out of whose slope the ribs of stone stand; the civil one has an outer wall with buttresses, earth between its ribs and a low wall round the arena; two stretches of the aqueduct are rebuilt with arches.
Guessed: heights without a height tag (0.7 m on digs, 1.2 m elsewhere), 2.4 m for the depth of the military arena; the map's 6 m for both amphitheatres is not what stands today."""
import json, math
from pathlib import Path
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from kit import Front, Kit, IRON
CIVIL, WOMEN, MUSEUM = 4212716, 3474989005, 40664594
OLD_MUSEUM, AT = 253046063, (-368., -7457.)      # its old house and the middle of it
RIM = Polygon([(-1195, -4004), (-1211, -4001), (-1223, -3996), (-1236, -3987), (-1245, -3978), (-1252, -3965), (-1259, -3946), (-1259, -3925), (-1257, -3910), (-1246, -3888), (-1236, -3878), (-1228, -3874), (-1208, -3871), (-1193, -3875), (-1175, -3885), (-1168, -3892), (-1156, -3908), (-1147, -3929), (-1147, -3952), (-1153, -3971), (-1158, -3979), (-1167, -3992), (-1179, -4001)])
ARENA = Polygon([(-1236, -3944), (-1230, -3958), (-1220, -3969), (-1210, -3977), (-1200, -3981), (-1192, -3982), (-1188, -3981), (-1184, -3976), (-1176, -3966), (-1171, -3954), (-1170, -3934), (-1175, -3921), (-1187, -3906), (-1198, -3899), (-1210, -3895), (-1216, -3895), (-1223, -3899), (-1230, -3906), (-1235, -3918), (-1237, -3930)])
RUBBLE, PALE_, TOP, GRASS, BRONZE, METAL = (.56, .53, .47), (.74, .70, .60), (.63, .60, .53), (.34, .43, .20), (.23, .21, .18), (.70, .72, .74)
ring, found = globals().get('ring', []), {}


def prepare(final):
    ring[:] = [it['g'] for it in final if it['id'] == CIVIL]; final[:] = [it for it in final if it['id'] not in (CIVIL, OLD_MUSEUM)]


def slope(x, z):
    """0 in the military arena, 1 at its rim"""
    p = shapely.points(x, z); a, b = shapely.distance(ARENA, p), np.where(shapely.contains(RIM, p), shapely.distance(RIM.exterior, p), 0.); return a/np.maximum(a+b, 1e-6)
def level(g):
    x, z = shapely.get_x(g['P2']), shapely.get_y(g['P2']); g['hgt'][:] = g['hgt']-2.4*(1-slope(x, z))*shapely.contains_xy(RIM, x, z)


def load(g):
    """walls and ruined houses here, once"""
    if found: return found
    import island; from smallways import ours, source
    P = lambda e: [g['proj'](a['lat'], a['lon']) for a in e.get('geometry') or [] if a]; W = ours(g, 25); shapely.prepare(W); num = lambda t: float(str(t['height']).split()[0].replace(',', '.')) if str(t.get('height', '')).replace(' m', '').replace(',', '.').replace('.', '', 1).isdigit() else None
    read = lambda n: json.loads((source(g)/f'{n}.json').read_text())['elements']; here = lambda q: W.contains(Point(q[0])) and not (g['CORE'] and island.mine(*q[0])); digs = []
    for e in read('u'):
        t = e.get('tags') or {}
        if (t.get('historic') == 'archaeological_site' or e['id'] == MUSEUM) and len(q := P(e)) > 3: digs.append(Polygon(q).buffer(1.))
    if ring: digs.append(Polygon(ring[0].exterior).buffer(2.))
    digs = shapely.union_all(digs+[RIM]); shapely.prepare(digs); found.update(ids=set(), walls=[], houses=[], women=[])
    for e in read('f'):
        t = e.get('tags') or {}
        if e['id'] == WOMEN and 'lat' in e and here([g['proj'](e['lat'], e['lon'])]): found['women'].append(g['proj'](e['lat'], e['lon'])); found['ids'].add(e['id'])
        if t.get('barrier') not in ('wall', 'retaining_wall') or len(q := P(e)) < 2 or not here(q): continue
        old = 'ruins' in t or t.get('historic') in ('ruins', 'citywalls', 'archaeological_site') or t.get('historic:civilization') == 'ancient_roman'
        if old or digs.contains(LineString(q)): found['ids'].add(e['id']); found['walls'].append((LineString(q), min(num(t) or .7, 6.), t))
    for e in read('b'):
        t = e.get('tags') or {}
        if t.get('building') == 'ruins' and len(q := P(e)) > 3 and here(q) and t.get('location') != 'underground': found['houses'].append((Polygon(q).buffer(0), num(t), t, e['id']))
    return found
def mine(g, e): return e['id'] in load(g)['ids']
def clear(g):
    f = load(g); return shapely.union_all([RIM.buffer(1.5), *(Polygon(p.exterior).buffer(1.) for p in ring), *(l.buffer(1.1) for l, _, _ in f['walls']), *(p.buffer(1.) for p, _, _, _ in f['houses'])])


# ---------------------------------------------------------------- broken stone
def wave(x, z): return .5+.5*math.sin(x*.83+1.7*math.sin(z*.31))*math.cos(z*.77+x*.21)
def shade(c, x, z): return tuple(np.clip(np.array(c)*(.88+.24*((x*12.9898+z*78.233) % 1.)), 0, 1))
def face(k, p, out, col):      # seen from the side that out points to
    n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0])); p = p if np.dot(n, out) < 0 else p[::-1]
    k.tri(*p, col) if len(p) == 3 else k.quad(*p, col)
def stone(k, P, top, col=RUBBLE, cap=TOP, step=2.2, foot=.5, course=.75):
    """anything of stone whose upper edge follows top(x, z); high faces are laid in courses"""
    for q in k.polys(P):
        if q.area < .05: continue
        q = shapely.geometry.polygon.orient(q.segmentize(step), 1); T = {}
        def y(p):
            if p not in T: T[p] = top(*p)
            return T[p]
        for t in k.cdt(q): face(k, [(a, y((a, b)), b) for a, b in (c[:2] for c in t)], (0, 1, 0), cap if cap == GRASS else shade(cap, *t[0][:2]))
        for r in (q.exterior, *q.interiors):
            for a, b in zip(r.coords, r.coords[1:]):
                L = math.dist(a, b)
                if L < .02: continue
                out = ((b[1]-a[1])/L, 0, -(b[0]-a[0])/L); ga, gb, ya, yb = k.ground(*a[:2])-foot, k.ground(*b[:2])-foot, y(a[:2]), y(b[:2]); n = max(int((max(ya-ga, yb-gb)-foot)/course+.3), 1)
                for j in range(n): u, v = j/n, (j+1)/n; face(k, [(a[0], ga+(ya-ga)*u, a[1]), (b[0], gb+(yb-gb)*u, b[1]), (b[0], gb+(yb-gb)*v, b[1]), (a[0], ga+(ya-ga)*v, a[1])], out, shade(col, a[0]+j*3.1, b[1]))


def build(g):
    """low walls and ruined houses: into the layer that is loaded near by"""
    k = Kit(g); f = load(g); n0 = len(k.sink.v); by = {}
    import clearway; road = clearway.streets(g['roads'])
    for l, h, t in [(p, h, t) for l, h, t in f['walls'] for p in road.aside(l)]:      # not on the street
        if RIM.contains(l) or ring and Polygon(ring[0].exterior).buffer(2.).contains(l): continue
        by.setdefault(h, []).append(l.buffer(.3 if h < 1.6 else .42, cap_style='square', join_style='mitre', mitre_limit=2.))
    for h, L in by.items(): stone(k, shapely.union_all(L).simplify(.04), lambda x, z: k.ground(x, z)+h*(.72+.34*wave(x, z)), PALE_ if h < 1.2 else RUBBLE, course=.36)
    for p, h, t, i in f['houses']:
        if t.get('description') == 'amfiteátrum' or t.get('historic') == 'aqueduct': continue
        big = p.area > 30; q = p.difference(p.buffer(-.5, join_style='mitre')) if big else p; H = h or (2.4 if big else 1.2)
        stone(k, q, lambda x, z: k.ground(x, z)+max(H*(.35+.75*wave(x*.6+i % 7, z*.6)), .25), RUBBLE)
    if len(k.sink.v) > n0: print('ruins: walls', len(f['walls']), 'houses', len(f['houses']), 'tris', (len(k.sink.v)-n0)//3)


def whole(g):
    k = Kit(g); f = load(g)
    for p, h, t, i in f['houses']:
        if t.get('description') == 'amfiteátrum': stone(k, p, lambda x, z: k.ground(x, z)+.5+.75*float(slope(x, z))**2+.25*wave(x, z))
        elif t.get('historic') == 'aqueduct': arches(k, p) if p.area > 14 else stone(k, p, lambda x, z: k.ground(x, z)+.9+1.5*wave(p.centroid.x*.4, p.centroid.y*.4)+.5*wave(x*2, z*2), PALE_, step=.8)
    L = [l.buffer(.35, cap_style='square', join_style='mitre') for l, _, _ in f['walls'] if RIM.contains(l)]
    if L: stone(k, shapely.union_all(L), lambda x, z: k.ground(x, z)+.75+.2*wave(x, z))
    if ring: civil(k, ring[0], [l for l, _, _ in f['walls']])
    for q in f['women']: women(k, *q)
    from smallways import ours
    if ours(g).contains(Point(AT)):      # the museum's old house: made by tools/blender/aquincum.py
        m = np.load(Path(__file__).with_name('models')/'aquincum.npz'); v = m['v'].astype(float)+(AT[0], float(k.ground(*AT)), AT[1])
        for (a, b, c), col in zip(m['f'], m['c']/255.): k.sink.tri(v[a], v[b], v[c], tuple(col))


def civil(k, P, lines):
    c = np.array(P.centroid.coords[0]); L = [l for l in lines if Polygon(P.exterior).buffer(2.).contains(l)]; U = shapely.union_all(L); N = 180; A = np.arange(N)*2*math.pi/N; inner = max(P.interiors, key=lambda r: r.length); rin, rout = [], []
    for a in A:
        ray = LineString([c, c+np.array((math.cos(a), math.sin(a)))*70]); far = lambda s: [math.dist(c, p) for q in getattr(s, 'geoms', [s]) for p in q.coords if not q.is_empty]; hit, i, o = far(U.intersection(ray)), max(far(inner.intersection(ray))), max(far(P.exterior.intersection(ray)))
        rin.append(min(hit) if hit and abs(min(hit)-i-.9) < 2.5 else i+.9); rout.append(max(hit) if hit and abs(max(hit)-o+3) < 3.5 else o-3.)
    even = lambda r: np.median([np.roll(r, j) for j in range(-3, 4)], 0); rin, rout = even(rin), even(rout); at = lambda r, x, z: float(np.interp(math.atan2(z-c[1], x-c[0]) % (2*math.pi), np.append(A, 2*math.pi), np.append(r, r[0]))); ringof = lambda r: [tuple(c+r[i]*np.array((math.cos(a), math.sin(a)))) for i, a in enumerate(A)]
    def fill(x, z): i, o = at(rin, x, z), at(rout, x, z); return 1.05+1.45*min(max((math.hypot(x-c[0], z-c[1])-i)/(o-i), 0.), 1.)
    gate = LineString([(-590, -7777.8), (-470, -7815.3)]).buffer(2., cap_style='flat'); earth = Polygon(ringof(rout), [ringof(rin)]).difference(gate); earth = earth.difference(shapely.union_all([q for q in shapely.ops.polygonize(shapely.union_all([U, inner])) if 4 < q.area < 30 and q.centroid.distance(Point(c)) < 34]))
    stone(k, earth, lambda x, z: k.ground(x, z)+fill(x, z), RUBBLE, GRASS, 2.6)
    far = lambda x, z: math.hypot(x-c[0], z-c[1])-at(rout, x, z)
    stone(k, U.buffer(.36, cap_style='square', join_style='mitre').difference(gate.buffer(-.4)), lambda x, z: k.ground(x, z)+fill(x, z)+(.2+.35*wave(x, z) if far(x, z) < -1.2 else .55+.12*wave(x, z)))


def arches(k, P):
    """a rebuilt stretch of the aqueduct, open below"""
    R = np.array(P.minimum_rotated_rectangle.exterior.coords); e = sorted((R[i+1]-R[i] for i in range(2)), key=lambda v: np.hypot(*v)); L, w = float(np.hypot(*e[1])), float(np.hypot(*e[0])); d = e[1]/L; o = np.array((d[1], -d[0])); c = np.array(P.centroid.coords[0]); y = min(k.ground(*(c+d*s*L/2)) for s in (-1, 0, 1)); f = Front(c-d*L/2, d, L, y, o)
    n = max(round(L/4.3), 1); b = L/n; r = min(b/2-.75, 1.45); H, sp = 3.4, .9; S = box(0, -.8, L, H); arc = [(math.cos(v)*r, sp+math.sin(v)*r) for v in np.linspace(0, math.pi, 11)]
    for i in range(n): S = S.difference(Polygon([(b*(i+.5)+u, h) for u, h in [(r, -.9), *arc, (-r, -.9)]]))
    for s in (-1, 1):
        for q in range(9):      # courses of cut stone
            for t in k.cdt(S.intersection(box(0, -.8+q*.48, L, -.8+(q+1)*.48))): face(k, [f(u, h, s*w/2) for u, h in (p[:2] for p in t)], (o[0]*s, 0, o[1]*s), tuple(np.array(PALE_)*(1.05 if q % 2 else .93)))
        for i in range(n):
            for (u0, h0), (u1, h1) in zip(arc, arc[1:]): m = b*(i+.5); g = 1+.32/r; face(k, [f(m+u0, h0, s*(w/2+.05)), f(m+u1, h1, s*(w/2+.05)), f(m+u1*g, sp+(h1-sp)*g, s*(w/2+.05)), f(m+u0*g, sp+(h0-sp)*g, s*(w/2+.05))], (o[0]*s, 0, o[1]*s), (.82, .78, .68))
    for i in range(n):
        m = b*(i+.5); q = [(r, -.8), *arc, (-r, -.8)]
        for (u0, h0), (u1, h1) in zip(q, q[1:]): a = f(m+(u0+u1)/2, (h0+h1)/2, 0); z = f(m, sp*.7, 0); face(k, [f(m+u0, h0, -w/2), f(m+u1, h1, -w/2), f(m+u1, h1, w/2), f(m+u0, h0, w/2)], np.subtract(z, a), RUBBLE)
    face(k, [f(0, H, -w/2), f(L, H, -w/2), f(L, H, w/2), f(0, H, w/2)], (0, 1, 0), TOP); [face(k, [f(u, -.8, -w/2), f(u, -.8, w/2), f(u, H, w/2), f(u, H, -w/2)], (d[0]*s, 0, d[1]*s), RUBBLE) for u, s in ((0, -1), (L, 1))]


def women(k, x, z):
    """four bronze women under metal umbrellas round an old street light, on a cobbled island with flowers"""
    C = Point(x, z); y = max(k.ground(x+math.cos(a)*4, z+math.sin(a)*4) for a in range(7))+.17; k.slab(C.buffer(4.4, 16), y-1.2, y+.16, (.34, .33, .32), (.45, .44, .42))
    for a in (.3, 1.9, 3.4, 5.): q = [(x+math.cos(a+t)*r, z+math.sin(a+t)*r) for r, T in ((4.15, np.linspace(-.6, .6, 7)), (3.1, np.linspace(.6, -.6, 7))) for t in T]; k.slab(Polygon(q), y, y+.32, (.33, .41, .22), (.36, .30, .17)); [k.turned(x+math.cos(a+t)*r, z+math.sin(a+t)*r, y+.3, [(.16, 0), (.02, .14)], ((.62, .20, .17), (.80, .78, .72), (.55, .28, .42))[j % 3], 5) for j, (t, r) in enumerate((t, r) for t in np.linspace(-.5, .5, 7) for r in (3.35, 3.85))]
    for u, v, h, t in ((-2.2, .7, 1.9, 2.8), (1.3, 1.2, 1.75, .6), (.7, -1.5, 1.7, -1.2), (2.4, -.5, 1.8, -.2)):
        X, Z, d = x+u, z+v, (math.cos(t), math.sin(t)); k.figure(X, Z, y+.16, h, d, BRONZE); p = (X+d[0]*.22-d[1]*.1, Z+d[1]*.22+d[0]*.1); Y = y+.16+h+.12; k.beam((p[0], y+h*.68, p[1]), (p[0], Y+.42, p[1]), .035, .035, METAL); E = [(p[0]+math.cos(a)*.62, Y, p[1]+math.sin(a)*.62) for a in np.arange(8)*math.pi/4]; M = [(p[0]+math.cos(a)*.36, Y+.27, p[1]+math.sin(a)*.36) for a in np.arange(8)*math.pi/4]
        for i in range(8): j = (i+1) % 8; m = np.array(E[i])+np.array(E[j])-2*np.array((p[0], Y, p[1])); m = (m[0], 1., m[2]); face(k, [E[i], E[j], M[j], M[i]], m, METAL); face(k, [M[i], M[j], (p[0], Y+.38, p[1])], (0, 1, 0), METAL); face(k, [E[i], E[j], (p[0], Y+.34, p[1])], (0, -1, 0), (.33, .32, .31))
    k.turned(x, z, y+.16, [(.3, 0), (.3, .9), (.16, 1.), (.09, 1.3), (.08, 4.2), (.14, 4.3), (.02, 4.7)], IRON, 8)
    for a in np.arange(4)*math.pi/2+.4: q = (x+math.cos(a)*.95, z+math.sin(a)*.95); k.beam((x, y+3.9, z), (q[0], y+4.15, q[1]), .05, .08, IRON); k.turned(q[0], q[1], y+4.15, [(.09, 0), (.19, .42)], (.93, .90, .78), 6); k.turned(q[0], q[1], y+4.57, [(.23, 0), (.02, .24)], IRON, 6)

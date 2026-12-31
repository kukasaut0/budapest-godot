"""Districts XIII and XIV: the Geological Institute, the zoo's Biodome, main gate, palm house and Little Rock, the hall of the skating rink, the circus, the police headquarters,
the church on Bosnyák tér, the market hall on Lehel tér. Institute and church lie in blocks, the rest in the core; build() draws whatever is there.
Mapped: all outlines, the Biodome's height. From free photographs, only looked at: the forms and colours.
Guessed: every other height, which part of the police headquarters is how high, where the tower of the church stands in its outline, the net of the Biodome's frame, the shape of the Little Rock,
where the houses of Újlipótváros have their balconies. No free photograph of the Biodome and of the whole gate was found: their forms follow the outlines, details of the gate its photographs."""
import math
import numpy as np, shapely
from shapely.geometry import Point, Polygon
from kit import Front, Kit, GLASS, DARK, PALE, STONE, WHITE, GOLD, IRON
from facts import UJLIPOT
from outerpest import area, biggest, disc, frame, steps
GEOLOGY, BIODOME, GATE, PALMS, CRAG, SKATE, CIRCUS, POLICE, BOSNYAK, LEHEL, STEFANIA = 3444325, 1500976555, 6221648, 25225151, 838292028, 25228492, 25223010, 9421714, 119051092, 130102072, 257204845
PLAIN = {GEOLOGY, BIODOME, GATE, PALMS, CRAG, SKATE, CIRCUS, BOSNYAK, LEHEL, STEFANIA}      # monuments.py leaves the fronts of these alone
YELLOW, BRICK, BLUE, SKY, TILE, SHINE = (.77, .69, .50), (.45, .32, .26), (.14, .20, .42), (.36, .57, .62), (.28, .41, .54), (.36, .50, .61)
SLATE, CREAM, IVORY, MOSAIC, GREEN, PANE, RIB = (.22, .24, .28), (.80, .77, .70), (.84, .82, .76), (.16, .38, .40), (.20, .46, .36), (.63, .72, .74), (.84, .86, .85)
FRONT = {GEOLOGY: ((3189., -923.3), (3210.3, -897.9)), GATE: ((1715.9, -2304.4), (1690.3, -2256.2)), SKATE: ((1862.3, -1930.2), (1891.3, -1902.5)), CIRCUS: ((1981.1, -2428.9), (1949.6, -2414.5)),
         PALMS: ((1505.2, -2165.1), (1510.2, -2207.2)), BOSNYAK: ((4376.7, -2427.6), (4351.9, -2446.)), LEHEL: ((419.1, -2236.9), (478., -2437.5))}
TOWER = Point(1081., -3908.9).buffer(29.6, 24)


def pieces(g, least=8.): return [orient for orient in (shapely.geometry.polygon.orient(q, 1) for q in shapely.get_parts(g) if q.geom_type == 'Polygon') if orient.area > least]


# ---------------------------------------------------------------- on the map
def prepare(final):
    out = []
    for it in final:
        i, t, P = it['id'], it['t'], it['g']; bare = {k: v for k, v in t.items() if k not in ('building:levels', 'height', 'roof:height', 'roof:shape')}
        put = lambda g, **q: [out.append({**it, 'g': s, 't': {**bare, **{k.replace('_', ':') if k != 'start_date' else k: str(v) for k, v in q.items()}}}) for s in pieces(g)]
        if i not in FRONT and i not in (BIODOME, CRAG, POLICE): out.append(it); continue
        if it['part']: continue
        f = frame(*FRONT[i]) if i in FRONT else None
        if i == GEOLOGY: put(P, height=24., roof_height=7.6, roof_shape='hipped', building_colour='#c4b080', roof_colour='#48688a')
        elif i == BIODOME: put(P, height=2.7, roof_shape='flat', building='yes', building_colour='#b9b7b0', roof_colour='#7f9a66')
        elif i == CRAG: put(biggest(P.buffer(-3)), height=2.7, roof_shape='flat', building_colour='#8d8a82', roof_colour='#8d8a82')
        elif i == GATE: put(P, height=4.6, roof_shape='flat', building_colour='#d8d4c8', roof_colour='#8f8c84')
        elif i == PALMS: A = area(f, -1, 42.4, -19, 1); put(P.intersection(A), height=5.4, roof_shape='flat', building_colour='#cdbf97', roof_colour='#c6d0d0'); put(P.difference(A.buffer(.05)), height=2.7, roof_shape='flat', building_colour='#cdbf97', roof_colour='#c6d0d0')
        elif i == SKATE: A = area(f, 0, f.L, -40, 6); put(P.intersection(A), height=15.4, roof_height=3., roof_shape='hipped', building_colour='#cdc8ba', roof_colour='#3a3f48'); put(P.difference(A.buffer(.05)), height=7.4, roof_shape='flat', building_colour='#cdc8ba', roof_colour='#4a4e55')
        elif i == CIRCUS: A = area(f, -1, f.L+1, -13.2, 2); put(P.intersection(A), height=9., roof_shape='flat', building_colour='#c9c3b2', roof_colour='#77756f'); put(P.difference(A.buffer(.05)), height=11., roof_shape='flat', building_colour='#d8bd72', roof_colour='#77756f')
        elif i == POLICE: put(P.intersection(TOWER), height=55, building_levels=17, roof_shape='flat', building='office', building_material='glass', building_colour='#5f8fb0'); put(P.difference(TOWER.buffer(.05)), height=28.5, building_levels=8, roof_shape='flat', building='office', building_material='glass', building_colour='#7fa0b5')
        elif i == BOSNYAK: A = area(f, -.5, 24., -33., 1); put(P.intersection(A), height=9.6, roof_shape='flat', building_colour='#94806a', roof_colour='#7d4a3a'); put(P.difference(A.buffer(.05)), height=9., roof_height=2.4, roof_shape='hipped', building_colour='#94806a', roof_colour='#7d4a3a')
        elif i == LEHEL: put(P, height=11.2, roof_shape='flat', building='retail', building_levels=2, building_colour='#d3cdbd', roof_colour='#8f9496')
    final[:] = out


def clear(g): return shapely.union_all([area(frame(*FRONT[GATE]), 14, 40, -14, 12), area(frame(*FRONT[SKATE]), -2, 42, 0, 9), area(frame(*FRONT[GEOLOGY]), -8, 40, 0, 13), area(frame(*FRONT[CIRCUS]), 0, 34, 0, 9), area(frame(*FRONT[BOSNYAK]), 0, 30, 0, 14)])
def build(g):
    k = Kit(g); n0 = len(k.sink.v)
    for part in (biodome, gate, palms, crag, skate, circus, police, bosnyak, lehel, stefania): part(k)
    n1 = len(k.sink.v); bauhaus(k); k.sink.mark(n1, .3)      # ordinary houses: no floodlight
    if len(k.sink.v) > n0: print('XIII and XIV: tris', (len(k.sink.v)-n0)//3)
def ribs(k, at, col, w=.25):      # a bar along a row of points
    for a, b in zip(at, at[1:]): k.beam(a, b, w, w, col)
def cupola(k, f, u, y, e, r, h, spike, col=SLATE, n=8):
    """a slate dome of n sides with ribs, a lantern and a long spike"""
    c = f(u, y, e); rot = math.atan2(f.d[1], f.d[0])+math.pi/n; prof = [(r*1.12, 0), (r*1.12, h*.06), (r, h*.08), (r*1.03, h*.22), (r*.97, h*.45), (r*.80, h*.70), (r*.52, h*.90), (r*.30, h)]
    k.turned(c[0], c[2], c[1], prof, col, n, rot); q = lambda j, a, v: (c[0]+a*math.cos(rot+j*2*math.pi/n), c[1]+v, c[2]+a*math.sin(rot+j*2*math.pi/n))
    for j in range(n): ribs(k, [q(j, a*1.01, v) for a, v in prof[2:]], tuple(v*1.35 for v in col), max(r*.05, .12))
    k.turned(c[0], c[2], c[1]+h, [(r*.36, 0), (r*.36, h*.03), (r*.22, h*.05), (r*.22, h*.16), (r*.32, h*.18), (r*.06, h*.30)], col, n, rot); k.spike(c[0], c[2], c[1]+h*1.28, spike, SLATE, max(r*.06, .1))
def wavy(k, f, u, y, w, h, col, trim, e0=-.5, e1=.15):
    """a gable whose edge rises in waves, with a band of brick along it"""
    half = [(1, 0), (1, .16), (.90, .22), (.80, .20), (.74, .30), (.70, .46), (.58, .52), (.48, .50), (.42, .62), (.36, .80), (.22, .84), (.12, .92), (0, 1.)]; pts = [(u+a*w/2, y+b*h) for a, b in half]+[(u-a*w/2, y+b*h) for a, b in half[-2::-1]]
    for e in (e0, e1): [k.tri(f(u, y, e), f(*a, e), f(*b, e), col) for a, b in zip(pts, pts[1:])]
    for a, b in zip(pts, pts[1:]):
        k.quad(f(*a, e0), f(*a, e1+.25), f(*b, e1+.25), f(*b, e0), trim); m = lambda p: (u+(p[0]-u)*.94, y+(p[1]-y)*.93); k.quad(f(*a, e1+.25), f(*b, e1+.25), f(*m(b), e1+.25), f(*m(a), e1+.25), trim)


# ---------------------------------------------------------------- the zoo
def biodome(k):
    """a skin of air cushions over a net of steel: a field of heights that falls to the ground along the whole outline"""
    P, r = k.one(BIODOME)
    if P is None: return
    from scipy.ndimage import gaussian_filter
    k.blank(r); S, top = 2., 34.; x0, z0, x1, z1 = P.bounds; X, Z = np.arange(x0-6, x1+8, S), np.arange(z0-6, z1+8, S); g = np.array([[Point(a, b) for a in X] for b in Z]); shapely.prepare(P); shapely.prepare(P.exterior)
    inside = shapely.contains(P, g); d = np.where(inside, shapely.distance(P.exterior, g), 0); D = min(float(d.max()), 38.); q = np.clip(d/D, 0, 1); H = np.where(inside, np.sqrt(1-(1-q)**2), 0); soft = gaussian_filter(H, 3.2); m = np.clip(q*2.2, 0, 1); H = (H*(1-m)+soft*m); H = H/H.max()*top
    def high(x, z):
        a, b = np.clip((np.asarray(x)-X[0])/S, 0, len(X)-1.01), np.clip((np.asarray(z)-Z[0])/S, 0, len(Z)-1.01); i, j = a.astype(int), b.astype(int); u, v = a-i, b-j; return r['y']+1.6+H[j, i]*(1-u)*(1-v)+H[j, i+1]*u*(1-v)+H[j+1, i]*(1-u)*v+H[j+1, i+1]*u*v
    box = P.minimum_rotated_rectangle.exterior.coords; a, b = np.array(box[0]), np.array(box[1]); c = np.array(box[2]); ax = (b-a) if np.hypot(*(b-a)) > np.hypot(*(c-b)) else (c-b); ax = ax/np.hypot(*ax); ay = np.array((-ax[1], ax[0])); O = np.array(P.centroid.coords[0]); C = 5.
    for j in range(-40, 41):      # cushions: lozenges of 10 m by 10 m, the frame between them
        for i in range(-40, 41):
            if (i+j) % 2: continue
            m = O+ax*i*C+ay*j*C
            if not shapely.dwithin(P, Point(m), C*1.5): continue
            q = shapely.intersection(P, Polygon([m-ax*C, m-ay*C, m+ax*C, m+ay*C])); s = .97+.05*math.sin(i*1.7+j*2.3)
            for part in k.polys(q):
                if part.area < .5: continue
                fine = shapely.segmentize(part, 2.6); pts = np.array(fine.exterior.coords)[:-1]; e = np.array(part.representative_point().coords[0]); low = high(*np.array(pts).T); mid = (float(e[0]), float(high(*e))+.55*min(part.area/40, 1), float(e[1]))
                for n in range(len(pts)): p, o = pts[n], pts[(n+1) % len(pts)]; k.tri((float(p[0]), float(low[n]), float(p[1])), (float(o[0]), float(low[(n+1) % len(pts)]), float(o[1])), mid, tuple(min(v*s, .95) for v in (.76, .82, .84)))
    for way in ((ax+ay)/math.sqrt(2), (ax-ay)/math.sqrt(2)):
        n = np.array((-way[1], way[0]))
        for j in range(-40, 41):
            m = O+n*(j+.5)*C*math.sqrt(2)+ax*0; line = shapely.intersection(P, shapely.LineString([m-way*200, m+way*200]))
            for l in shapely.get_parts(line):
                if l.length < 3: continue
                pts = np.array(shapely.segmentize(l, 5.).coords); ribs(k, [(float(p[0]), float(high(*p))+.06, float(p[1])) for p in pts], (.60, .63, .65), .32)
    f0 = [(*p, ) for p in P.exterior.coords]; ribs(k, [(p[0], float(high(*p))+.2, p[1]) for p in f0], (.52, .55, .57), .7)


def beast(k, f, u, y, e, h, col):
    """an elephant's fore part looking out of the wall: chest, two legs, head with ears, trunk down to the ground"""
    for m in (-1, 1): p = f(u+m*h*.17, y, e-.1*h); k.turned(p[0], p[2], p[1], [(h*.13, 0), (h*.105, h*.12), (h*.12, h*.45)], col, 10)
    p = f(u, y+h*.30, e-.18*h); k.turned(p[0], p[2], p[1], [(h*.10, 0), (h*.29, h*.08), (h*.33, h*.25), (h*.28, h*.42), (h*.10, h*.52)], col, 12); p = f(u, y+h*.58, e+.10*h); k.turned(p[0], p[2], p[1], [(h*.06, 0), (h*.17, h*.08), (h*.20, h*.22), (h*.15, h*.35), (h*.05, h*.41)], col, 12)
    for m in (-1, 1): q = [f(u+m*h*a, y+h*b, e+h*c) for a, b, c in ((.14, .92, .08), (.36, .96, -.02), (.44, .78, -.05), (.34, .56, 0.), (.16, .62, .10))]; [k.tri(q[0], q[j], q[j+1], tuple(v*.93 for v in col)) for j in (1, 2, 3)]; k.beam(f(u+m*h*.08, y+h*.66, e+h*.26), f(u+m*h*.10, y+h*.54, e+h*.42), h*.045, h*.045, WHITE)
    T = [(.78, .24), (.62, .34), (.42, .36), (.22, .35), (.07, .40), (.05, .47)]; [k.beam(f(u, y+h*a, e+h*b), f(u, y+h*c, e+h*d), h*(.13-.017*j), h*(.13-.017*j), col) for j, ((a, b), (c, d)) in enumerate(zip(T, T[1:]))]
def gate(k):
    P, r = k.one(GATE)
    if P is None: return
    k.blank(r); y, h = r['y'], r['h']; f0 = frame(*FRONT[GATE], y); f = k.moved(f0, -6.2+.4); M, R, S = 27.1, 6.4, 5.2; k.cornice(P, y+h-.35, .35, .3, IVORY)
    for s in k.sides(P, y, 2.2):
        if s.o @ f0.o < .2: continue
        n = max(round(s.L/1.6), 1); [k.box(s, (j+.5)*s.L/n-.42, (j+.5)*s.L/n+.42, v, v+.84, 0, .07, CREAM) for j in range(n) for v in (1.5, 2.9)]; k.box(s, 0, s.L, 0, .8, 0, .14, STONE)
    arc = lambda q, n=18: [(M+q*math.cos(a), S+q*math.sin(a)) for a in np.linspace(0, math.pi, n+1)]; D = -5.6
    for e0, col, a, b in ((0., IVORY, R, 5.7), (-.05, MOSAIC, 5.7, 4.2), (0., IVORY, 4.2, 3.3)):      # rings of the front: stone, mosaic, stone
        A, B = arc(a), arc(b); [k.quad(f(*p, e0), f(*q, e0), f(*t, e0), f(*s, e0), col) for p, q, s, t in zip(A, A[1:], B, B[1:])]
        for m in (-1, 1): k.panel(f, *sorted((M+m*a, M+m*b)), 1.9, S, e0, col)
    rng = np.random.default_rng(1912)
    for _ in range(190):      # leaves, birds and flames of the mosaic
        a, q = rng.uniform(0, math.pi), rng.uniform(4.4, 5.5); p = (M+q*math.cos(a), S+q*math.sin(a)); w = rng.uniform(.10, .24); c = [(.72, .38, .16), (.22, .50, .30), (.18, .30, .56), (.30, .55, .60), (.78, .66, .34)][rng.integers(5)]; k.quad(f(p[0]-w, p[1], 0), f(p[0], p[1]-w, 0), f(p[0]+w, p[1], 0), f(p[0], p[1]+w, 0), c)
    A, I = arc(R), arc(3.3)
    for a, b in zip(A, A[1:]): k.quad(f(*a, 0), f(*b, 0), f(*b, D), f(*a, D), (.36, .44, .42))
    for a, b in zip(I, I[1:]): k.quad(f(*a, 0), f(*b, 0), f(*b, D), f(*a, D), IVORY)
    [k.tri(f(M, S, D), f(*a, D), f(*b, D), IVORY) for a, b in zip(A, A[1:])]
    for m in (-1, 1):
        k.box(f, *sorted((M+m*3.3, M+m*(R+.2))), 0, 1.9, D, .5, STONE, True); k.box(f, *sorted((M+m*3.3, M+m*R)), 1.9, S, D, -.02, IVORY, True); k.quad(f(M+m*3.3, 0, 0), f(M+m*3.3, S, 0), f(M+m*3.3, S, D), f(M+m*3.3, 0, D), IVORY); beast(k, f, M+m*4.75, .5, 1.5, 4.3, (.62, .60, .55))
        k.box(f, *sorted((M+m*(R+.2), M+m*(R+1.7))), 0, 5.6, D, .1, STONE, True); k.flat(area(f, *sorted((M+m*(R+.2), M+m*(R+1.7))), D, .1), y+5.6, STONE); p = f(M+m*(R+.95), 5.6, -.9); k.figure(p[0], p[2], p[1], 1.9, f.o, IVORY, [(v, t, a*1.9, b*2.2) for v, t, a, b in [(0, 0, .16, .2), (.3, 0, .17, .19), (.6, .02, .13, .13), (.78, .06, .08, .1), (.95, .08, .07, .1), (1., .08, .01, .01)]])
    k.panel(f, M-3.3, M+3.3, .1, 4.75, -.2, (.10, .12, .12)); k.box(f, M-3.3, M+3.3, 4.6, 4.95, -1.4, -.05, (.42, .40, .36), True)
    for m in (-1, 1): k.box(f, *sorted((M+m*3.3, M+m*.12)), .15, 3.5, -.2, -.05, GREEN, True); [k.panel(f, M+m*(.45+j*.7), M+m*(.95+j*.7), 1.7, 3.2, -.02, DARK) for j in range(4)]
    for t in k.cdt(shapely.segmentize(area(f0, 3, f0.L-3, -6, 4.5).difference(P), 4.)): k.tri(*[(q[0], k.ground(q[0], q[1])+.05, q[1]) for q in t], (.56, .54, .50))
    for a in np.linspace(.35, math.pi-.35, 9): k.beam(f(M+R*math.cos(a), S+R*math.sin(a), .1), f(M+(R+.1)*math.cos(a), S+(R+.45)*math.sin(a), .45), .4, .4, (.50, .46, .40))
    p = f(M, S+R-.3, D/2); k.turned(p[0], p[2], p[1], [(2.2, 0), (2.1, .7), (1.7, .8), (1.6, 1.6), (2., 1.7), (.4, 3.1), (0, 3.5)], (.30, .44, .42), 8)


def palms(k):
    if PALMS not in k.at: return
    f = frame(*FRONT[PALMS], k.at[PALMS][0][1]['y']); W, L, e0 = 18.1, 42.4, 0.; C = lambda u, a, q=1.: f(u, 5.4+9.4*math.sin(a)*q, -W/2+(W/2)*math.cos(a)*q)
    for P, r in k.at[PALMS]:
        k.blank(r)
        if r['h'] > 4: continue
        c = P.centroid; u = float(f.d @ (np.array((c.x, c.y))-f.a))
        if u > L-1:      # the round end
            p = f(L, 2.7, -W/2); R = 8.
            for j in range(12):
                a, b = (-math.pi/2+math.pi*q/12 for q in (j, j+1)); q = lambda t, s, v: f(L+R*s*math.cos(t), v, -W/2+R*s*math.sin(t)); k.quad(q(a, 1., 2.7), q(b, 1., 2.7), q(b, .82, 5.6), q(a, .82, 5.6), PANE); k.quad(q(a, .82, 5.6), q(b, .82, 5.6), q(b, .3, 8.), q(a, .3, 8.), PANE); ribs(k, [q(a, 1., 2.7), q(a, .82, 5.6), q(a, .3, 8.)], RIB, .16)
            continue
        s = max(k.sides(P.minimum_rotated_rectangle, r['y']), key=lambda q: q.L); c0 = np.array(s(0, 0)[::2]); D = abs(float(s.o @ (np.array((c.x, c.y))-c0)))*2; H = min(D*.32, 3.)
        k.saddle(s, 0, s.L, -D, 0, 2.7, H, PANE, 'u', WHITE)
        for j in range(int(s.L/1.5)+1): u = min(j*1.5, s.L); ribs(k, [s(u, 2.74, 0), s(u, 2.74+H, -D/2), s(u, 2.74, -D)], RIB, .1)
        k.beam(s(0, 2.8+H, -D/2), s(s.L, 2.8+H, -D/2), .3, .3, RIB)
        for w in k.sides(P, r['y'], 2.5): n = max(round(w.L/2.2), 1); [k.panel(w, (j+.12)*w.L/n, (j+.88)*w.L/n, 1.2, 2.5, .05, GLASS) for j in range(n)]
    A = np.linspace(0, math.pi, 13); n = 14
    for a, b in zip(A, A[1:]): k.quad(C(0, a), C(L, a), C(L, b), C(0, b), PANE)
    for j in range(n+1): ribs(k, [C(L*j/n, a, 1.008) for a in A], RIB, .34 if j % 7 == 0 else .16)
    for a in A[1:-1]: k.beam(C(0, a, 1.006), C(L, a, 1.006), .1, .1, RIB)
    for u in (0, L):      # the ends like fans of glass
        m = f(u, 5.4, -W/2); [k.tri(m, C(u, a), C(u, b), PANE) for a, b in zip(A, A[1:])]; [k.beam(m, C(u, a), .14, .14, RIB) for a in A]; ribs(k, [C(u, a, .55) for a in A], RIB, .16)
    k.box(f, 0, L, 5., 5.6, -W-.2, .2, RIB, True); k.box(f, 4, L-4, 14.6, 15.7, -W/2-1.1, -W/2+1.1, RIB, True); k.saddle(f, 3.6, L-3.6, -W/2-1.5, -W/2+1.5, 15.7, .9, (.42, .48, .48), 'u', RIB)
    p = f(L-6, 0, -W-2.5); k.turned(p[0], p[2], p[1], [(.9, 0), (.8, 17), (1., 17.2), (1., 17.8), (0, 17.8)], (.56, .32, .25), 4, .5)      # the boiler house's chimney


def crag(k):
    P, r = k.one(CRAG)
    if P is None: return
    P = P.buffer(3.2); k.blank(r); rim = P.exterior; shapely.prepare(P); shapely.prepare(rim); x0, z0, x1, z1 = P.bounds; big = shapely.maximum_inscribed_circle(P, 1.).length; rng = np.random.default_rng(838); G = k.ground; peaks = [(P.centroid.x-4, P.centroid.y-3, 1.)]; top = 13.
    while len(peaks) < 6:
        q = Point(rng.uniform(x0, x1), rng.uniform(z0, z1))
        if P.contains(q) and rim.distance(q) > 3: peaks.append((q.x, q.y, rng.uniform(.4, .85)))
    def rock(x, z):
        t = min(rim.distance(Point(x, z))/big, 1); h = max(p*max(1-math.hypot(x-a, z-b)/(17*p+6), 0)**.7 for a, b, p in peaks); h = top*min(h, 1)*min(t*2.8, 1)**.6
        return G(x, z)-.3+(round(h/2.2)*2.2*.6+h*.4 if h > 1.5 else h)+(.7*math.sin(x*1.1+z*.5)*math.sin(z*.9-x*.4) if h > 2 else 0)
    for i in np.arange(x0, x1, 1.9):
        for j in np.arange(z0, z1, 1.9):
            for t in k.cdt(shapely.box(i, j, i+1.9, j+1.9).intersection(P)):
                v = [np.array((c[0], rock(*c[:2]), c[1])) for c in t]; n = np.cross(v[1]-v[0], v[2]-v[0]); level = abs(n[1])/(np.linalg.norm(n)+1e-9); s = .9+.2*math.sin(i*2.1+j*1.3); k.tri(*[tuple(p) for p in v], (.30*s, .37*s, .20*s) if level > .85 and i % 3 < 1.6 else (.52*s, .49*s, .43*s))


# ---------------------------------------------------------------- the hall of the skating rink: pale stone with arches, dark slate domes
def skate(k):
    if SKATE not in k.at: return
    y = max(k.at[SKATE], key=lambda q: q[1]['h'])[1]['y']; f = frame(*FRONT[SKATE], y)
    for P, r in k.at[SKATE]:
        k.blank(r); h = r['h']; tall = h > 9; k.cornice(P, r['y']+h-.5, .5, .45, CREAM); k.cornice(P, r['y']+5.6, .3, .22, CREAM)
        for s in k.sides(P, r['y'], 2.4):
            n = max(round(s.L/4.1), 1); w = s.L/n; [k.arch(s, (j+.5)*w, .4, min(w*.62, 2.5), 4.4, trim=CREAM, t=.3, bars=2, sill=False) for j in range(n)]; [k.box(s, j*w-.25, j*w+.25, 0, h-.5, 0, .16, CREAM) for j in range(1, n)]
            if tall: [k.arch(s, (j+.5)*w, 6.9, 1.4, 3.6, trim=CREAM, t=.3, bars=1) for j in range(n)]
        if not tall:      # the glazed storey set back on the wings
            Q = P.buffer(-1.5); k.slab(Q, r['y']+h, r['y']+h+2.4, GLASS); [k.box(s, j*2.2, j*2.2+.14, h, h+2.4, 0, .08, SLATE) for s in k.sides(Q, r['y'], 3.) for j in range(int(s.L/2.2)+1)]; k.slab(P.buffer(-1.), r['y']+h+2.4, r['y']+h+2.8, SLATE); k.slab(P.buffer(-2.8), r['y']+h+2.8, r['y']+h+3.5, SLATE)
    M = 19.8; c = k.moved(f, 1.3); H = 18.6      # the middle: a great arch under a gable, the big dome behind
    k.box(f, M-5.9, M+5.9, 0, H, -10.5, 1.3, CREAM, True); k.flat(area(f, M-5.9, M+5.9, -10.5, 1.3), y+H, CREAM); [k.arch(c, M+u, .4, 2.4, 4.6, trim=CREAM, t=.3, bars=2, sill=False) for u in (-3.7, 0, 3.7)]; [k.arch(c, M+u, 6.6, 1.7, 3.6, trim=CREAM, t=.3, bars=1) for u in (-3.7, -1.25, 1.25, 3.7)]
    k.arch(c, M, 11.4, 6., 5., trim=CREAM, t=.7, n=16, bars=3); [k.box(c, M-6.2, M+6.2, v, v+.5, 0, .5, CREAM) for v in (5.6, 10.6, H-.5)]
    for m in (-1, 1): k.box(c, *sorted((M+m*5.9, M+m*4.7)), 6.1, H-.5, 0, .3, IVORY); k.squared(c, M+m*5.2, H, -.6, [(.6, 0), (.6, 1.4), (.8, 1.5), (.25, 2.2), (.4, 2.8), (0, 3.6)], CREAM)
    p = [(M+4.4*math.cos(a), H+2.6*math.sin(a)) for a in np.linspace(0, math.pi, 13)]
    for e in (-.4, .3): [k.tri(c(M, H, e), c(*a, e), c(*b, e), CREAM) for a, b in zip(p, p[1:])]
    [k.quad(c(*a, -.4), c(*b, -.4), c(*b, .5), c(*a, .5), IVORY) for a, b in zip(p, p[1:])]; disc(k, c, M, H+1.1, .8, .34, STONE, 12)
    q = f(M, 0, -5.); k.turned(q[0], q[2], y+H, [(6.2, 0), (6.2, 1.6), (6.6, 1.7), (6.6, 2.1)], CREAM, 8, math.atan2(f.d[1], f.d[0])+math.pi/8); cupola(k, f, M, H+2.1, -5., 5.7, 7.6, 5.5)
    for u, e in ((3.1, -3.1), (f.L-3.1, -3.1), (3.1, -23.), (f.L-3.1, -23.)):
        k.squared(f, u, 11, e, [(3., 0), (3., 4.6), (3.4, 4.8), (3.4, 5.2), (0, 5.2)], CREAM); cupola(k, f, u, 16.2, e, 2.9, 3.7, 2.4)
        for w in k.faces(f, u, 0, e, 3.): k.arch(w, 0, 12.6, 1.8, 2.4, trim=CREAM, t=.3, bars=1)
    for x, z in ((1839.2, -1944.3), (1907.6, -1878.8)):      # the pavilions where the wings bend
        u, e = float(f.d @ (np.array((x, z))-f.a)), float(f.o @ (np.array((x, z))-f.a)); k.squared(f, u, 0, e, [(4.6, 0), (4.6, 10.4), (5.1, 10.6), (5.1, 11.1), (0, 11.1)], CREAM); cupola(k, f, u, 11.1, e, 4.4, 5.6, 3.4)
        for w in k.faces(f, u, 0, e, 4.6): k.arch(w, 0, .4, 2.7, 4.8, trim=IVORY, t=.35, bars=2, sill=False); [k.arch(w, m, 6.6, 1.2, 2.8, trim=IVORY, t=.25, bars=1) for m in (-1.7, 1.7)]; k.box(w, -4.6, 4.6, 5.7, 6.1, 0, .3, IVORY)


# ---------------------------------------------------------------- the circus: a round hall under a striped roof, a glass front with coloured fins
def circus(k):
    if CIRCUS not in k.at: return
    for P, r in k.at[CIRCUS]:
        k.blank(r); y, h = r['y'], r['h']
        if h < 10:
            f = frame(*FRONT[CIRCUS], y); L = f.L; k.box(f, .3, L-.3, 3.2, 3.9, 0, 2.4, (.20, .24, .34)); k.quad(f(.3, 3.2, 0), f(L-.3, 3.2, 0), f(L-.3, 3.2, 2.4), f(.3, 3.2, 2.4), DARK); n = 14
            for j in range(n): k.panel(f, .6+(L-1.2)*(j+.06)/n, .6+(L-1.2)*(j+.94)/n, .15, 3.1, .07, GLASS)
            k.panel(f, .6, L-.6, 4., h-.4, .07, (.30, .37, .42)); n = 30; hue = ((.62, .16, .16), (.80, .64, .18), (.20, .42, .60), (.24, .50, .40), (.44, .30, .56))
            for j in range(n+1): u = .6+(L-1.2)*j/n; k.box(f, u-.09, u+.09, 3.9, h+.5, .5, .95, hue[j % 5], True)
            for a, b, c, d, q in ((.10, .27, 4.6, 7.6, (.48, .12, .16)), (.36, .64, 4.4, 5.9, (.16, .30, .56)), (.44, .56, 6.3, 8.9, (.52, .14, .18)), (.73, .90, 4.6, 7.6, (.48, .12, .16))): k.box(f, L*a, L*b, c, d, .95, 1.1, q, True); k.panel(f, L*a+.25, L*b-.25, c+.25, d-.25, 1.13, tuple(min(v*1.5+.1, .9) for v in q))
            for s in k.sides(P, y, 5.):
                if s.o @ f.o < .9: n = max(round(s.L/3.4), 1); [k.window(s, (j+.5)*s.L/n, 5., 1.8, 1.6, trim=PALE, t=.1) for j in range(n)]
            continue
        c = Point(1953., -2450.4); O = lambda R, a, v: (c.x+R*math.cos(a), y+h+v, c.y+R*math.sin(a)); n = 32
        for s in k.sides(P, y, 3.):
            if Point(*s(s.L/2, 0)[::2]).distance(c) < 21: continue
            m = max(round(s.L/2.2), 1); k.panel(s, 0, s.L, 5.4, 8.6, .06, GLASS); k.panel(s, 0, s.L, .3, 3., .06, (.55, .50, .40)); [k.box(s, s.L*j/m-.11, s.L*j/m+.11, 0, h-.3, 0, .3, (.84, .72, .42)) for j in range(m+1)]; k.box(s, 0, s.L, h-.9, h, 0, .6, (.86, .80, .66))
        for j in range(n): a, b = 2*math.pi*j/n, 2*math.pi*(j+1)/n; k.quad(O(24.2, a, -.1), O(24.2, b, -.1), O(3.9, b, 6.), O(3.9, a, 6.), (.50, .53, .26) if j % 2 else (.25, .40, .58)); k.quad(O(24.2, a, -.1), O(24.2, b, -.1), O(24.2, b, -.6), O(24.2, a, -.6), (.36, .42, .44))
        k.turned(c.x, c.y, y+h+5.8, [(3.9, 0), (3.9, .5), (3.4, .6), (3.4, 2.2), (4.3, 2.3), (4.3, 2.7), (.3, 3.6), (0, 3.7)], (.30, .36, .38), 16); [k.beam(O(3.45, 2*math.pi*j/16, 6.5), O(3.45, 2*math.pi*j/16, 8.), .5, .1, PALE) for j in range(16)]; k.spike(c.x, c.y, y+h+9.4, 3., PALE, .1)


# ---------------------------------------------------------------- the police headquarters: the mast on the round tower
def police(k):
    P, r = max(k.at.get(POLICE, [(None, {'h': 0})]), key=lambda q: q[1]['h'])
    if P is None: return
    y = r['y']+r['h']; x, z = 1081., -3908.9; k.cornice(P, y-.6, .9, .5, (.62, .66, .70)); k.turned(x, z, y, [(12., 0), (12., 3.4), (0, 3.4)], (.52, .58, .63), 24); k.turned(x, z, y+3.4, [(4., 0), (4., 2.2), (0, 2.2)], (.60, .63, .66), 12)
    for j in range(9): v = y+5.6+j*3.4; col = (.62, .14, .12) if j % 2 == 0 else (.86, .85, .82); [k.beam((x+a, v, z+b), (x+a, v+3.4, z+b), .2, .2, col) for a in (-.75, .75) for b in (-.75, .75)]; [k.beam((x+a, v, z+b), (x+c, v+3.4, z+d), .12, .12, col) for a, b, c, d in ((-.75, -.75, .75, -.75), (.75, -.75, .75, .75), (.75, .75, -.75, .75), (-.75, .75, -.75, -.75))]; k.turned(x, z, v+1.2, [(1.9, 0), (1.9, .9)], col, 10)
    k.beam((x, y+36.2, z), (x, y+41, z), .16, .16, (.62, .14, .12))


# ---------------------------------------------------------------- the church on Bosnyák tér: rough brick, a wide low gable with a ring of white stone, the tower at its side
def bosnyak(k):
    if BOSNYAK not in k.at: return
    ROUGH, RUST = (.55, .47, .38), (.44, .24, .18)
    P, r = max(k.at[BOSNYAK], key=lambda q: q[0].area); y = r['y']; f = frame(*FRONT[BOSNYAK], y); M = 12.
    for Q, q in k.at[BOSNYAK]:
        k.blank(q); k.cornice(Q, q['y']+q['h']-.35, .35, .35, PALE)
        for s in k.sides(Q, q['y'], 4.):
            if s.o @ f.o > .9 and s.L > 15: continue
            n = max(round(s.L/4.6), 1); [k.arch(s, (j+.5)*s.L/n, q['h']-4.6, 2., 3.2, trim=PALE, t=.22, bars=1) for j in range(n)]
    k.arch(f, M, .1, 7.4, 8.8, DARK, PALE, .7, e=.1, n=20, sill=False); k.arch(f, M, .1, 5.2, 7.2, (.34, .24, .17), ROUGH, .4, e=.16, n=16, bars=3, sill=False); steps(k, f, M-6, M+6, 0, .5, 2.4, .3, STONE); k.saddle(f, -.9, 24.4, -33.2, .5, r['h'], 6.2, (.47, .28, .22), 'e', ROUGH); k.gable(f, 11.75, r['h'], 25., 6.3, ROUGH, -.3, .1, PALE); p = f(11.75, r['h']+6.3, -.6); k.cross(p[0], p[2], p[1], 1.6, f.d, IRON)
    B, u, e, T = 3.5, 27.4, -3.6, 25.; k.squared(f, u, -.5, e, [(B, 0), (B-.15, T+.5), (B+.5, T+.8), (B+.5, T+1.8), (0, T+1.8)], ROUGH); k.squared(f, u, T+.3, e, [(B+.55, 0), (B+.55, 1.05)], PALE)
    for w in k.faces(f, u, 0, e, B): [k.arch(w, m*1.6, 17.6, 1.1, 2.2, DARK, PALE, .14, sill=False) for m in (-1, 0, 1)]; disc(k, w, 0, 21.8, 1.35, .1, RUST, 18); disc(k, w, 0, 21.8, 1.2, .14, WHITE, 18); k.beam(w(0, 21.8, .18), w(.4, 22.3, .18), .09, .04, DARK); k.beam(w(0, 21.8, .18), w(-.1, 22.7, .18), .07, .04, DARK)
    c = f(u, T+1.2, e); k.turned(c[0], c[2], c[1], [(3.4, 0), (1.9, 2.6), (1.5, 4.6), (.08, 15.5)], (.20, .22, .24), 8, math.atan2(f.d[1], f.d[0])+math.pi/8); k.cross(c[0], c[2], c[1]+15.3, 2.4, f.d, GOLD)


# ---------------------------------------------------------------- the market hall on Lehel tér: a painted ship with a car park for a deck
def lehel(k):
    P, r = k.one(LEHEL)
    if P is None: return
    k.blank(r); y, h = r['y'], r['h']; f = frame(*FRONT[LEHEL], y); L = f.L; RED, GOLDEN, SEA, FRAME, MUR = (.60, .27, .22), (.84, .66, .20), (.20, .40, .46), (.16, .34, .58), (.72, .68, .58)
    for s in k.sides(P, y, 3.):
        west = float(s.o @ f.o) > .97 and s.L > 60; n = max(round(s.L/8.7), 1); w = s.L/n
        k.panel(s, .2, s.L-.2, .1, 3.5, .07, SEA); k.panel(s, 0, s.L, 3.5, 3.9, .1, WHITE); k.panel(s, 0, s.L, 8.7, 10.2, .07, (.25, .31, .35)); k.box(s, 0, s.L, 10.4, h, 0, .3, MUR)
        for j in range(n*4+1): u = s.L*j/n/4; k.panel(s, u-.07, u+.07, .1, 3.5, .12, FRAME); k.panel(s, u-.06, u+.06, 8.7, 10.2, .12, GOLDEN)
        ribs(k, [s(u, 1.7+.55*math.sin(u*.55), .14) for u in np.linspace(0, s.L, max(int(s.L/1.4), 2))], (.62, .18, .18), .09)
        W = [(float(u), 5.9+1.7*math.sin(u*.115+.6)) for u in np.linspace(0, s.L, max(int(s.L/2.), 2))]      # waves of red brick over rubble
        for (a, p), (b, q) in zip(W, W[1:]): k.quad(s(a, 3.9, .1), s(b, 3.9, .1), s(b, q, .1), s(a, p, .1), RED); k.quad(s(a, p, .12), s(b, q, .12), s(b, q+.3, .12), s(a, p+.3, .12), WHITE)
        for j in range(n+1 if s.L > 12 else 0):
            u = min(max(j*w, .8), s.L-.8); k.pillar(s, u, 0, 7.4, .46, 1.3, WHITE, 12)
            if j % 2 == 0 or not west:
                for a, b, c, d in ((2.1, 7.3, 7.9, 1.9), (2.5, 7.9, 8.3, 2.2), (2.9, 8.3, 9., 2.6)): k.box(s, max(u-a, 0), min(u+a, s.L), b, c, 0, d, GOLDEN, True)
                for m in range(6): v = u-2.3+m*.92; k.squared(s, min(max(v, .4), s.L-.4), 8.9, 1.9, [(.42, 0), (.50, .35), (.24, .5+.35*((m*7+j) % 3))], (.32, .46, .22))
        for u in np.arange(0, s.L+.1, 3.): k.beam(s(min(u, s.L), h, -.2), s(min(u, s.L), h+1.15, -.2), .09, .09, (.66, .18, .15))
        [k.beam(s(0, h+v, -.2), s(s.L, h+v, -.2), .08, .08, (.66, .18, .15)) for v in (.4, .8, 1.15)]
    # stairs, the deck that sticks out on blue struts, sign pole, mast
    k.box(f, 128, 156, 10.2, h, 0, 5.4, MUR, True); k.flat(area(f, 128, 156, 0, 5.4), y+h+.01, (.56, .57, .57))
    for u in np.arange(129.5, 156, 4.2): k.beam(f(u, 6.4, .2), f(u, 10.2, 5.), .28, .28, FRAME); k.beam(f(u, 8.4, .2), f(u, 10.2, 2.6), .22, .22, FRAME)
    k.beam(f(159, 0, 4.4), f(164, 21, 6.4), .5, .5, GOLDEN, (float(f.o[0]), 0., float(f.o[1]))); [k.box(k.moved(f, 6.1+j*.18), 162.2+j*.42-.8, 162.2+j*.42+.8, 12.+j*1.8, 13.4+j*1.8, 0, .25, (.18, .28, .50), True) for j in range(5)]
    for a, b, c, d in ((66, 84, 9., 3.2), (100, 116, 9., 3.6)):      # escalators under slanting glass
        k.quad(f(a, c, 1.2), f(b, d, 1.2), f(b, d+3., 1.2), f(a, c+3., 1.2), (.52, .62, .68)); k.beam(f(a, c-.2, 1.3), f(b, d-.2, 1.3), .7, .8, GOLDEN); [k.beam(f(a+(b-a)*t, c+(d-c)*t, 1.28), f(a+(b-a)*t, c+(d-c)*t+3., 1.28), .1, .1, FRAME) for t in np.linspace(0, 1, 9)]; k.beam(f(a, c+3., 1.3), f(b, d+3., 1.3), .3, .3, WHITE)
    k.beam(f(1.2, 6, .3), f(-2.6, 27, 2.2), .5, .5, (.62, .16, .14)); q = f(-2.4, 26.2, 2.1); [k.tri(q, (q[0]+1.9*a, q[1]-.1-b, q[2]+.5*a), (q[0]+1.9*a, q[1]-.75-b, q[2]+.5*a), c) for a, b, c in ((1., 0., (.70, .18, .16)), (1., .3, (.24, .46, .30)))]; [k.beam(f(-2.2, 24, 2.), f(u, h, e), .06, .06, IRON) for u, e in ((12, -.4), (4, -18))]
    # on the deck: ramps and the long lantern like a pile of plates
    for j, (a, b, c, d, t) in enumerate(((52, 148, -21, -46, 1.1), (60, 140, -24, -43, 2.2), (70, 134, -27, -41, 3.3), (82, 128, -29, -39, 4.4), (96, 124, -31, -37.5, 5.6))):
        q = shapely.intersection(area(f, a, b, d, c), P.buffer(-2)); k.slab(q, y+h, y+h+t, (.70, .71, .70) if j % 2 else (.62, .64, .65))
    for u in np.arange(86, 126, 3.4): k.panel(k.moved(f, -29.), u, u+2.4, h+3.4, h+4.3, .06, GLASS)


# ---------------------------------------------------------------- Stefánia Palace: yellow stone, a middle under three rolling arches over a round porch
def stefania(k):
    P, r = k.one(STEFANIA)
    if P is None: return
    k.blank(r); y, h = r['y'], r['h']; COAT, TRIMS = (.80, .74, .58), (.86, .82, .70); k.cornice(P, y+h-.5, .5, .5, TRIMS); k.cornice(P, y+5.2, .35, .3, TRIMS)
    for s in k.sides(P, y, 2.2, .9):
        n = max(round(s.L/3.6), 1); w = s.L/n; [k.arch(s, (j+.5)*w, .9, 1.5, 3.4, trim=TRIMS, t=.25, bars=1) for j in range(n)]; [k.arch(s, (j+.5)*w, 6., 1.7, 4., trim=TRIMS, t=.3, bars=2) for j in range(n)]; k.balustrade(s, .2, max(s.L-.2, .5), h, -.1, 1., TRIMS)
    o = np.array((.82, -.572)); d = np.array((-o[1], o[0])); f = Front(np.array((2824.6, -1360.))-d*9, d, 18., y, o); k.box(f, 0, 18, 0, h+1., -10, .2, COAT, True); k.flat(area(f, 0, 18, -10, .2), y+h+1., COAT)
    for u, a, b in ((2.9, 2.9, 1.5), (15.1, 2.9, 1.5), (9., 3.7, 4.4)):
        q = [(u+a*math.cos(t), h+1.+b*math.sin(t)) for t in np.linspace(0, math.pi, 15)]
        for e in (-5., .3): [k.tri(f(u, h+1., e), f(*s, e), f(*t, e), COAT) for s, t in zip(q, q[1:])]
        for s, t in zip(q, q[1:]): k.quad(f(*s, -5), f(*t, -5), f(*t, .75), f(*s, .75), TRIMS); m = lambda p: (u+(p[0]-u)*.88, h+1.+(p[1]-h-1.)*.86); k.quad(f(*s, .75), f(*t, .75), f(*m(t), .75), f(*m(s), .75), TRIMS)
    k.arch(f, 9., 5.7, 3., 7.2, trim=TRIMS, t=.5, e=.26, bars=2); disc(k, f, 9., h+2.6, 1.2, .4, TRIMS, 14)
    for u in (3.2, 14.8): k.window(f, u, 5.9, 2., 3.6, trim=TRIMS, e=.26, hood=True); disc(k, f, u, 11.4, .95, .3, TRIMS, 14); disc(k, f, u, 11.4, .7, .34, GLASS, 14)
    c = f(9., 0, 0); R = 6.4; at = lambda t, v, q=R: (c[0]+f.d[0]*q*math.cos(t)+o[0]*q*.62*math.sin(t), y+v, c[2]+f.d[1]*q*math.cos(t)+o[1]*q*.62*math.sin(t)); T = np.linspace(0, math.pi, 21)      # the porch
    for a, b in zip(T, T[1:]): k.quad(at(a, 4.2), at(b, 4.2), at(b, 5.2), at(a, 5.2), TRIMS); k.tri(at(a, 5.2), at(b, 5.2), f(9., 5.2, 0), STONE); [k.beam(at(a, v), at(b, v), .06, .06, IRON) for v in (5.6, 6.2)]; k.beam(at(a, 5.2), at(a, 6.2), .05, .05, IRON)
    for a in T[::4]: p = at(a, 0, R*.95); k.turned(p[0], p[2], y, [(.5, 0), (.36, .4), (.32, 3.6), (.55, 4.2)], TRIMS, 10)


# ---------------------------------------------------------------- Újlipótváros: what its houses of 1928-40 have in common: thin roof slabs, a stone ground floor, white balconies one above the other
def bauhaus(k):
    TRAV, LIMEW = (.74, .69, .60), (.87, .85, .79)
    for it, r in zip(k.g['kept'], k.g['rec']):
        P = it['g']
        if r['yr'] != 1936 or it['part'] or r['f'] < 5 or not UJLIPOT.contains(P.centroid): continue
        y, h, n = r['y'], r['h'], int(r['f']); fh = h/n; rng = np.random.default_rng(it['id']); k.cornice(P, y+h-.12, .22, .55, LIMEW); way = rng.integers(3); solid = rng.random() < .55
        c = np.array(P.exterior.coords)[:-1]
        for e, a, b in zip(r['e'][0], c, np.roll(c, -1, 0)):
            L = float(np.hypot(*(b-a)))
            if e not in (0, 5) or L < 9: continue      # only what looks on a street or square
            s = Front(a, (b-a)/L, L, y); k.box(s, 0, L, fh+.55, fh+.8, 0, .32, LIMEW)
            for u in np.arange(0, L-.5, 5.4): k.panel(s, u, u+.55, .5, fh+.5, .05, TRAV)
            at = [L*.25, L*.75] if L < 26 and way else [L/2] if L < 16 else list(np.arange(L/round(L/9.5)/2, L, L/round(L/9.5))); w = (3.4, 4.6, 2.7)[way]
            for u in at:
                for j in range(1, n):
                    v = j*fh+.05
                    if v < fh+1: v = fh+.82
                    q = [(-w/2, 0), (-w/2, .7), (-w/2+.35, 1.05), (w/2-.35, 1.05), (w/2, .7), (w/2, 0)]      # round corners
                    for (p0, e0), (p1, e1) in zip(q, q[1:]):
                        k.quad(s(u+p0, v, e0), s(u+p1, v, e1), s(u+p1, v+.18, e1), s(u+p0, v+.18, e0), LIMEW)
                        if solid: k.quad(s(u+p0, v+.18, e0), s(u+p1, v+.18, e1), s(u+p1, v+.85, e1), s(u+p0, v+.85, e0), LIMEW)
                        else: [k.beam(s(u+p0, v+z, e0), s(u+p1, v+z, e1), .035, .035, IRON) for z in (.42, .64, .86)]
                        k.beam(s(u+p0, v+1.05, e0), s(u+p1, v+1.05, e1), .05, .05, IRON)
                    for v2 in (v, v+.18): k.quad(s(u-w/2, v2, 0), s(u-w/2, v2, .7), s(u+w/2, v2, .7), s(u+w/2, v2, 0), LIMEW); k.quad(s(u-w/2, v2, .7), s(u-w/2+.35, v2, 1.05), s(u+w/2-.35, v2, 1.05), s(u+w/2, v2, .7), LIMEW)

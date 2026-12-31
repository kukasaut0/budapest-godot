"""Svábhegy and Normafa, called by monuments.py (the houses are dressed by villas.py).
From the map (osm/sv.q, sv2.q -> sv.json, sv2.json): footprints, heights of water tower and masts, paths and their surfaces, playground pieces, fireplaces,
tables, crosses, stations of the cross, boundary stones, platforms, cogwheel line. After an aerial photo: outline and roof of the visitor centre, roofs of the
ski house, colour of the domes. Invented: fronts, all equipment shapes, inner proportions of the water tower.
Writes data/norma.json, norma_h.bin, norma.png: a 35 cm ground picture of the Normafa park, ski run and Anna-rét; the ground itself keeps its shape."""
import json, math
import numpy as np, shapely
from shapely.geometry import Point, LineString, Polygon
from shapely.strtree import STRtree
from PIL import Image, ImageDraw, ImageFilter
from kissvab import smooth, noise
SUB, PX = 2, .35; WANT = (-7145., -1210., -6380., -330.)
TOWER, CENTRE, SKI = 317775604, 831757373, 304437438; DOMES = {304430264: (6.0, (.26, .46, .42)), 349669750: (3.0, (.56, .57, .56)), 838912232: (3.2, (.62, .62, .60))}      # height of the drum, colour of the dome
OWN = (TOWER, CENTRE, SKI, *DOMES)
WOOD, DARKWOOD, IRON, CONCRETE, STONE, WHITE, GLASS, ZINC = (.44, .31, .19), (.30, .21, .13), (.12, .14, .13), (.56, .56, .55), (.70, .67, .59), (.82, .81, .77), (.02, .06, .065), (.50, .51, .52)


def build(g):
    SRC, OUT, proj, m, hgt, roads, G, rec, level = (g[k] for k in ('SRC', 'OUT', 'proj', 'meta', 'hgt', 'roads', 'G', 'rec', 'level')); beam, lathe, ball, quad, tri, solid, Wall, FINE = (g[k] for k in ('beam', 'lathe', 'ball', 'quad', 'tri', 'solid', 'Wall', 'FINE')); dice = np.random.default_rng(41); C, NX = m['cell'], int(m['nx'])
    ways, dots, made = [], [], {}
    for e in json.load(open(SRC/'sv.json'))['elements']:
        t = e.get('tags') or {}
        if e.get('geometry'): ways.append((e['id'], t, np.array([proj(a['lat'], a['lon']) for a in e['geometry'] if a])))
        elif 'lat' in e: dots.append((e['id'], t, np.array(proj(e['lat'], e['lon']))))
    at = {b['id']: i for i, b in enumerate(rec)}; hood = shapely.box(-7150, -1400, -4430, 570); count = lambda k, n=1: made.__setitem__(k, made.get(k, 0)+n)
    def own(i, h): g['note'](i); g['roof_things'](i, g['ROOFK'], None); b = rec[i]; b.update(own=True, pe=b['e'][0], s=1, shape='flat', rh=0, h=round(h, 2)); b['e'] = [[2]*len(e) for e in b['e']]
    def face(x, z, w, yaw): o = np.array([math.sin(yaw), math.cos(yaw)]); d = np.array([o[1], -o[0]]); return Wall(np.array([x, z])-d*w/2, d, o, w, level(x, z))
    def pane(w, u, v, wd, h, col=WHITE): w.box(u-wd/2-.08, u+wd/2+.08, v-.08, v+h+.08, 0, .05, col); quad(w.at(u-wd/2, v, .07), w.at(u+wd/2, v, .07), w.at(u+wd/2, v+h, .07), w.at(u-wd/2, v+h, .07), GLASS); w.box(u-.03, u+.03, v, v+h, .06, .09, col)
    ring = lambda i: np.array(shapely.geometry.polygon.orient(G[i], 1).exterior.coords)
    # ------------------------------------------------------------ the water tower of 1913 (Zielinski): reinforced concrete, mapped height 30 m
    i = at[TOWER]; c = np.array(G[i].centroid.coords[0]); x, z = map(float, c); y = min(level(*p) for p in ring(i)); H = 30.; own(i, 28.); K = (.66, .64, .58); K2 = (.72, .70, .64); rot = math.pi/8; R = 5.9
    lathe(x, z, y-.6, [(R+.3, 0), (R+.3, 1.1), (R, 1.1)], (.52, .51, .47), 8, rot); lathe(x, z, y, [(3.9, .3), (3.7, 20.2)], K2, 8, rot); lathe(x, z, y, [(4.6, 20.), (R+.1, 22.2), (R+.1, 22.7), (R-.15, 22.7), (R-.15, 27.6), (R+.35, 27.6), (R+.45, 28.1), (R+.45, 28.3)], K, 8, rot)
    lathe(x, z, y, [(R+.45, 28.25), (1.1, H)], (.55, .60, .60), 8, rot); lathe(x, z, y, [(1.1, H-.1), (1.1, H+1.1), (1.35, H+1.1), (0, H+2.0)], (.60, .63, .62), 8, rot); beam((x, y+H+1.9, z), (x, y+H+3.4, z), .06, .06, IRON, (1, 0, 0))
    for k in range(8):
        a = rot+k*math.pi/4; o = np.array([math.cos(a), math.sin(a)]); p = lambda r, h: (x+o[0]*r, y+h, z+o[1]*r); up = (-o[1], 0, o[0]); beam(p(5.6, -.4), p(4.55, 13.5), .85, .85, K, up); beam(p(4.55, 13.5), p(4.5, 20.4), .7, .7, K, up); beam(p(3.6, 13.5), p(5.0, 13.5), .5, .6, K); beam(p(R-.1, 22.7), p(R-.1, 27.7), .45, .35, K2, up)
        a += math.pi/8; o = np.array([math.cos(a), math.sin(a)]); d = np.array([-o[1], o[0]]); L = 2*3.75*math.tan(math.pi/8); w = Wall(c+o*3.62-d*L/2, d, o, L, y)
        for v in (4.6, 9.2, 15.4): pane(w, L/2, v, .75, 1.7, K)
        w = Wall(c+o*(R*math.cos(math.pi/8)-.12)-d*2, d, o, 4., y); [pane(w, u, 24.6, .42, .8, K) for u in (1., 2., 3.)]; b0, b1 = (rot+k*math.pi/4, rot+(k+1)*math.pi/4)
        for h_, r_ in ((13.5, 4.6), (7., 5.1)): beam((x+math.cos(b0)*r_, y+h_, z+math.sin(b0)*r_), (x+math.cos(b1)*r_, y+h_, z+math.sin(b1)*r_), .3, .45, K)
        if k == 6: w = Wall(c+o*3.62-d*L/2, d, o, L, y); w.box(L/2-.6, L/2+.6, .2, 2.5, 0, .1, (.22, .30, .26))
    solid([(x+math.cos(a)*5.9, z+math.sin(a)*5.9) for a in rot+np.arange(8)*math.pi/4]); count('water tower')
    # ------------------------------------------------------------ the domes of the observatory: white drum, turning dome with its slit
    for id_, (hd, col) in DOMES.items():
        i = at[id_]; c = np.array(G[i].centroid.coords[0]); x, z = map(float, c); q = ring(i); r = float(np.hypot(*(q-c).T).mean()); gl = [level(*p) for p in q]; y = max(gl); own(i, y-rec[i]['y']+hd); n = 32; dark = tuple(v*.72 for v in col)
        lathe(x, z, y, [(r+.12, min(gl)-y-.4), (r+.12, .5), (r, .5), (r, hd-.35), (r+.22, hd-.35), (r+.22, hd)], (.78, .77, .72), n); lathe(x, z, y+hd, [(r+.1, 0), (r+.1, .3)]+[((r+.05)*math.cos(t), .3+r*math.sin(t)) for t in np.linspace(0, math.pi/2, 10)], col, n)
        s0 = math.radians(60); ax = np.array([math.cos(s0), math.sin(s0)]); sd = np.array([-ax[1], ax[0]]); P = lambda t, u, l=.06: (x+ax[0]*(r+l)*math.cos(t)+sd[0]*u, y+hd+.3+(r+l)*math.sin(t), z+ax[1]*(r+l)*math.cos(t)+sd[1]*u); hw = r*.17
        for t0, t1 in zip(np.linspace(.12, 1.75, 13), np.linspace(.12, 1.75, 13)[1:]): quad(P(t0, -hw), P(t0, hw), P(t1, hw), P(t1, -hw), dark); [beam(P(t0, u, .1), P(t1, u, .1), .12, .16, dark) for u in (-hw, hw)]
        for a in np.arange(16)*math.pi/8:      # standing seams
            for t0, t1 in zip(np.linspace(0, 1.4, 6), np.linspace(0, 1.4, 6)[1:]): beam(*[(x+math.cos(a)*(r+.05)*math.cos(t), y+hd+.3+r*math.sin(t), z+math.sin(a)*(r+.05)*math.cos(t)) for t in (t0, t1)], .05, .05, dark)
        for k in range(8 if r > 4 else 6):
            a = k*2*math.pi/(8 if r > 4 else 6); o = np.array([math.cos(a), math.sin(a)]); d = np.array([-o[1], o[0]]); w = Wall(c+o*(r*.985)-d*.8, d, o, 1.6, y)
            if k == 0: w.box(.25, 1.35, 0, 2.2, 0, .14, DARKWOOD); w.box(.1, 1.5, -.5, 0, 0, 1., CONCRETE, True)
            else: [pane(w, .8, v, .7, 1.1) for v in ((1.1, 3.6) if hd > 4 else (1.1,))]
        count('domes')
    # ------------------------------------------------------------ Normafa visitor centre: a folded metal roof over a fence of wooden slats
    i = at[CENTRE]; Q = ring(i)[:-1]; top_, low_ = np.array([-6580., -520.]), np.array([-6618., -441.]); ax = low_-top_; ya, yb = level(*top_)+5.4, level(*low_)+6.2
    def roof(p, up=0.): t = float(np.clip((np.asarray(p)-top_)@ax/(ax@ax), 0, 1)); return max(ya+(yb-ya)*t, level(*p)+3.2)+up
    metal = (.46, .49, .50); TR = [np.array(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(Polygon(Q).buffer(.9, join_style='mitre')).geoms]
    for t in TR:      # each field is folded up to a point of its own
        mid = t.mean(0); lift = min(1.5, math.sqrt(Polygon(t).area)*.16); cy = float(np.mean([roof(p) for p in t]))+lift
        for a, b in zip(t, np.roll(t, -1, 0)): k = .90+.2*(abs((b-a)[0])/max(np.hypot(*(b-a)), .01)); tri((a[0], roof(a), a[1]), (b[0], roof(b), b[1]), (mid[0], cy, mid[1]), tuple(v*k for v in metal))
        tri(*[(p[0], roof(p, -.35), p[1]) for p in t], (.42, .33, .23))
    E = np.array(Polygon(Q).buffer(.9, join_style='mitre').exterior.coords); [quad((a[0], roof(a, -.36), a[1]), (b[0], roof(b, -.36), b[1]), (b[0], roof(b, .03), b[1]), (a[0], roof(a, .03), a[1]), ZINC) for a, b in zip(E, E[1:])]
    I_ = np.array(Polygon(Q).buffer(-.55, join_style='mitre').exterior.coords)
    for a, b in zip(I_, I_[1:]):
        L = math.dist(a, b); n = max(int(L/2.4), 1)
        for k in range(n): p, q = a+(b-a)*k/n, a+(b-a)*(k+1)/n; yp, yq = level(*p), level(*q); quad((p[0], yp-.5, p[1]), (q[0], yq-.5, q[1]), (q[0], yq+1.1, q[1]), (p[0], yp+1.1, p[1]), CONCRETE); quad((p[0], yp+1.1, p[1]), (q[0], yq+1.1, q[1]), (q[0], roof(q, -.3), q[1]), (p[0], roof(p, -.3), p[1]), GLASS); beam((p[0], yp+1, p[1]), (p[0], roof(p, -.3), p[1]), .1, .1, DARKWOOD, (1, 0, 0))
    F_ = Polygon(Q).exterior; n = int(F_.length/.42); FINE[0] = False
    for k in range(n): p = F_.interpolate(k*F_.length/n).coords[0]; yp = level(*p); beam((p[0], yp+.9, p[1]), (p[0], roof(p, -.3), p[1]), .09, .16, tuple(v*dice.uniform(.88, 1.1) for v in (.50, .38, .25)), (1, 0, 0)); count('slats')
    for k in range(int(F_.length/3)): p, q = (F_.interpolate(s*3.).coords[0] for s in (k, k+1)); beam((p[0], level(*p)+.45, p[1]), (q[0], level(*q)+.45, q[1]), .22, 1.0, CONCRETE)
    own(i, max(roof(p) for p in Q)-rec[i]['y'])
    # ------------------------------------------------------------ the ski house of 1930: two low wings with metal gables and a round bay between them
    i = at[SKI]; y0 = max(level(*p) for p in ring(i)); y1 = min(level(*p) for p in ring(i))-.5; own(i, y0+5.4-rec[i]['y']); wall = (.80, .78, .71)
    for A_ in ([(-6652.1, -591.1), (-6642.1, -584.5), (-6647.1, -577.1), (-6656.9, -583.6)], [(-6674.3, -595.1), (-6664.3, -588.4), (-6659., -595.7), (-6669.4, -602.6)]):
        q = np.array(A_); cen = q.mean(0); u = q[1]-q[0]; L = float(np.hypot(*u)); u /= L; v = q[2]-q[1]; W_ = float(np.hypot(*v)); v = np.array([-u[1], u[0]]); v = v if v@(q[2]-q[1]) > 0 else -v; pt = lambda a, b: cen+u*a*L/2+v*b*W_/2; e = y0+5.4; rh = 2.7
        for s in (-1, 1):
            w = Wall(pt(-1, s), u, v*s, L, y0); w.box(0, L, y1-y0, 5.4, -.2, 0, wall); [pane(w, a, h_, 1.2, 1.3) for h_ in (.95, 3.5) for a in np.linspace(1.5, L-1.5, 4)]; w.box(-.02, L+.02, y1-y0, .45, 0, .06, STONE)
            a, b, c1, d = pt(-1.06, s*1.13), pt(1.06, s*1.13), pt(1.06, 0), pt(-1.06, 0); quad((a[0], e-.35, a[1]), (b[0], e-.35, b[1]), (c1[0], e+rh, c1[1]), (d[0], e+rh, d[1]), (.50, .53, .53) if s < 0 else (.60, .62, .62)); w.box(-.4, L+.4, 5.0, 5.12, .5, .62, ZINC)
            w = Wall(pt(s, -1), v, u*s, W_, y0); w.box(0, W_, y1-y0, 5.4, -.2, 0, wall); a, b, c1 = pt(s, -1), pt(s, 1), pt(s, 0); tri((a[0], e, a[1]), (b[0], e, b[1]), (c1[0], e+rh, c1[1]), wall); [pane(w, W_*k, h_, 1.1, 1.3) for h_ in (.95, 3.5) for k in (.28, .72)]; pane(w, W_/2, 5.9, .8, .9)
    c = np.array([-6659.6, -587.4]); lathe(c[0], c[1], y0, [(5.2, y1-y0), (5.2, 5.6), (5.7, 5.6), (5.7, 5.85), (.3, 7.4), (0, 7.4)], wall, 20); [pane(Wall(c+np.array([math.cos(a), math.sin(a)])*5.15-np.array([-math.sin(a), math.cos(a)])*.7, np.array([-math.sin(a), math.cos(a)]), np.array([math.cos(a), math.sin(a)]), 1.4, y0), .7, h_, 1.1, 1.5) for a in np.arange(.6, 2.7, .4) for h_ in (.9, 3.4)]
    w = Wall(np.array([-6646.9, -576.9])-u*7.5, u, np.array([-u[1], u[0]]), 7., y0); w.text('NORMAFA SÍHÁZ', 3.5, 4.95, 5., 5*48/256, .25, 0) if hasattr(w, 'text') else None; count('ski house')
    # ------------------------------------------------------------ the cogwheel line: rack between the rails, platforms with name boards
    lanes = shapely.union_all([LineString(np.reshape(r['p'], (-1, 2))).buffer(r['w']/2+.2) for r in roads if r['k'] not in ('tram', 'ped') and LineString(np.reshape(r['p'], (-1, 2))).intersects(shapely.box(-7150, -2600, -2000, 700))])      # as far as the rack runs, down to Varosmajor
    shapely.prepare(lanes)
    rail = [LineString([proj(a['lat'], a['lon']) for a in e['geometry'] if a]) for e in json.load(open(SRC/'r2.json'))['elements'] if (e.get('tags') or {}).get('rack') not in (None, 'no') and len(e.get('geometry') or []) > 1]; rt = STRtree(rail); old = FINE[0]; FINE[0] = True
    for r in roads:
        if r['k'] != 'tram': continue
        q = np.reshape(r['p'], (-1, 2)); mid = Point(LineString(q).interpolate(.5, normalized=True)); near = rt.query(mid, predicate='dwithin', distance=.6)
        if not len(near): continue
        for (a, ya), (b, yb) in zip(zip(q, r['y']), list(zip(q, r['y']))[1:]):
            if lanes.distance(LineString([a, b])) < .6: continue      # at a level crossing the rack lies in a groove
            beam((a[0], ya+.33, a[1]), (b[0], yb+.33, b[1]), .09, .12, (.30, .25, .21)); count('rack m', int(round(math.dist(a, b))))
    FINE[0] = old; track = shapely.union_all([LineString(np.reshape(r['p'], (-1, 2))) for r in roads if r['k'] == 'tram' and LineString(np.reshape(r['p'], (-1, 2))).intersects(hood)])
    for i, t, q in ways:
        if t.get('railway') != 'platform' or not hood.contains(Point(q[0])): continue
        a = Polygon(q).buffer(0) if len(q) > 3 and np.allclose(q[0], q[-1]) else LineString(q).buffer(1.1, cap_style='flat'); a = a.difference(track.buffer(1.5)).difference(lanes).difference(shapely.union_all([G[j] for j in g['build_t'].query(a) if j < len(G)]))
        for p in getattr(a, 'geoms', [a]):
            if p.geom_type != 'Polygon' or p.area < 8: continue
            p = shapely.segmentize(p.simplify(.1), 5.); up = lambda v: level(*v)+.42; e = np.array(p.exterior.coords); [quad((a_[0], level(*a_)-.3, a_[1]), (b_[0], level(*b_)-.3, b_[1]), (b_[0], up(b_), b_[1]), (a_[0], up(a_), a_[1]), CONCRETE) for a_, b_ in zip(e, e[1:])]
            for s in shapely.constrained_delaunay_triangles(p).geoms: tri(*[(v[0], up(v), v[1]) for v in list(s.exterior.coords)[:3]], (.60, .59, .56))
            count('platforms'); mr = np.array(p.minimum_rotated_rectangle.exterior.coords); s = [np.hypot(*(mr[k+1]-mr[k])) for k in (0, 1)]; d = (mr[1]-mr[0])/s[0] if s[0] > s[1] else (mr[2]-mr[1])/s[1]; c = np.array(p.representative_point().coords[0])
            f = Wall(c-d*1.3, d, np.array([d[1], -d[0]]), 2.6, level(*c)+.42); [f.box(u, u+.08, 0, 2.6, -.04, .04, IRON, True) for u in (.1, 2.42)]; f.box(0, 2.6, 1.95, 2.5, -.04, .04, (.12, .20, .42), True)
            for f_ in (f, Wall(c+d*1.3, -d, np.array([-d[1], d[0]]), 2.6, level(*c)+.42)): f_.text(t.get('name') or 'Normafa', 1.3, 2.22, 2.2, 2.2*48/256, .055, 1)
    # ------------------------------------------------------------ small things that are on the map
    seen = STRtree([G[j] for j in range(len(G))])
    def clear(x, z, r): return not len(seen.query(Point(x, z).buffer(r), predicate='intersects')) and lanes.distance(Point(x, z)) > r and track.distance(Point(x, z)) > r+1.2
    def cross_(x, z, y, h, col, d): beam((x, y, z), (x, y+h, z), .13, .13, col, (1, 0, 0)); beam((x-d[0]*h*.3, y+h*.7, z-d[1]*h*.3), (x+d[0]*h*.3, y+h*.7, z+d[1]*h*.3), .13, .13, col)
    def table(x, z):
        f = face(x, z, 1.8, dice.uniform(0, 3.1)); f.box(0, 1.8, .70, .76, -.38, .38, WOOD, True); [f.box(0, 1.8, .42, .47, *sorted((s*.62, s*.88)), WOOD, True) for s in (-1, 1)]; [f.box(u, u+.08, -.2, .72, -.6, .6, DARKWOOD, True) for u in (.25, 1.45)]
    def lattice(x, z, h, foot=False, ant=0.):
        """a steel lattice: a slim mast, or a tower standing on spread legs. red and white from 30 m up"""
        y = level(x, z); n = max(int(h/(1.6 if h < 100 else 2.9)), 3); hw = lambda f: (.35+h*.05*(1-f)**1.6) if foot else .16+min(h, 130)*.008; pts = lambda f: [(x+math.cos(b)*hw(f), y+h*f, z+math.sin(b)*hw(f)) for b in (.5, .5+2.0944, .5+4.1888)]; th = .08 if h < 100 else .16
        for a in pts(0): lathe(a[0], a[2], level(a[0], a[2])-.4, [(.5 if h < 100 else 1.1, 0), (.5 if h < 100 else 1.1, .7), (0, .7)], CONCRETE, 6)
        for j in range(n):
            A_, B_ = pts(j/n), pts((j+1)/n); cc = ((.62, .12, .09) if (j*7//n) % 2 == 0 else (.80, .79, .77)) if h > 30 else (.62, .64, .64)
            for k_ in range(3): beam(A_[k_], B_[k_], th, th, cc, (1, 0, 0)); beam(A_[k_], B_[(k_+1) % 3], th*.55, th*.55, cc); beam(B_[k_], B_[(k_+1) % 3], th*.55, th*.55, cc)
        if ant: beam((x, y+h, z), (x, y+h+ant, z), .55, .55, (.80, .79, .77), (1, 0, 0)); [beam((x+math.cos(b)*.5, y+h+v, z+math.sin(b)*.5), (x+math.cos(b)*.5, y+h+v+1.1, z+math.sin(b)*.5), .3, .14, (.62, .12, .09), (1, 0, 0)) for v in np.arange(.6, ant-1.5, 1.6) for b in (.5, 2.6, 4.7)]
        for f_ in (.55, .80, .97) if h < 100 else (.18, .32, .5): [beam((x+math.cos(b)*(hw(f_)+.25), y+h*f_-1.7, z+math.sin(b)*(hw(f_)+.25)), (x+math.cos(b)*(hw(f_)+.25), y+h*f_, z+math.sin(b)*(hw(f_)+.25)), .3, .16, WHITE, (1, 0, 0)) for b in (.5, 2.6, 4.7)]
    g['lattice'] = lattice; tv = next(q for i, t, q in dots if i == 1492003962); x, z = map(float, tv); lattice(x, z, 175., ant=17.); y = level(x, z)      # the television mast on Szechenyi-hegy: 175 m of steel with a 17 m aerial, held by ropes
    rot = max(np.arange(0, 2.09, .1), key=lambda a: min(min(seen.geometries.take(seen.nearest(Point(x+math.cos(a+b)*r_, z+math.sin(a+b)*r_))).distance(Point(x+math.cos(a+b)*r_, z+math.sin(a+b)*r_)), lanes.distance(Point(x+math.cos(a+b)*r_, z+math.sin(a+b)*r_))) for b in (0, 2.0944, 4.1888) for r_ in (55, 95)))
    for b in (0, 2.0944, 4.1888):
        for r_, hs in ((55, (45, 85)), (95, (125, 165))):
            ex_, ez_ = x+math.cos(rot+b)*r_, z+math.sin(rot+b)*r_; ey = level(ex_, ez_); beam((ex_, ey-.5, ez_), (ex_, ey+1.0, ez_), 1.6, 1.6, CONCRETE, (1, 0, 0)); [beam((x, y+v, z), (ex_, ey+1., ez_), .07, .07, IRON) for v in hs]
    count('television mast')
    for i, t, q in dots:
        x, z = map(float, q)
        if not hood.contains(Point(x, z)): continue
        k = t.get('historic') or t.get('leisure') or t.get('playground') or t.get('man_made') or ('gate' if t.get('artwork_type') == 'szekely_gate' else None)
        if k not in ('boundary_stone', 'wayside_shrine', 'wayside_cross', 'cross', 'firepit', 'picnic_table', 'swing', 'basketswing', 'baby_swing', 'seesaw', 'springy', 'sandpit', 'slide', 'structure', 'playhouse', 'climbingframe', 'mast', 'tower', 'snow_cannon', 'gate') and i != 736140407: continue
        if k == 'tower' and t.get('tower:type') != 'communication': continue
        if t.get('location') == 'roof' or not clear(x, z, .5): continue
        y = level(x, z); a = dice.uniform(0, 3.1); d = np.array([math.cos(a), math.sin(a)]); col = [(.70, .16, .12), (.16, .34, .58), (.82, .62, .12), (.20, .46, .22)][dice.integers(4)]
        if k == 'boundary_stone': beam((x, y-.2, z), (x, y+.62, z), .28, .22, STONE, (1, 0, 0)); lathe(x, z, y+.62, [(.18, 0), (.10, .1), (0, .12)], STONE, 8)
        elif i == 736140407: lathe(x, z, y-.1, [(1.0, 0), (1.0, .3), (.55, .3), (.42, 1.5), (.25, 1.9), (0, 1.95)], STONE, 7); w = face(x, z+.45, .8, 0); w.text('Normafa', .4, 1.1, .7, .13, .06, 1)
        elif k == 'wayside_shrine': f = face(x, z, .7, math.pi*.85); f.box(0, .7, -.3, 1.75, -.25, .25, STONE, True); f.box(-.08, .78, 1.75, 1.85, -.33, .33, STONE, True); f.box(.14, .56, .95, 1.55, .24, .27, (.34, .26, .16)); beam((x, y+1.85, z), (x, y+2.3, z), .06, .06, IRON, (1, 0, 0)); beam((x-.13, y+2.13, z), (x+.13, y+2.13, z), .05, .05, IRON)
        elif k in ('wayside_cross', 'cross'): h_ = float(t.get('height', 0)) or 2.8; lathe(x, z, y-.2, [(.45, 0), (.45, .55), (.32, .6), (.32, .9), (0, .92)], STONE, 4, math.pi/4); cross_(x, z, y+.6, h_, DARKWOOD if k == 'cross' else (.62, .60, .55), d)
        elif k == 'firepit': [ball(x+math.cos(b)*.62, z+math.sin(b)*.62, y-.03, .17, .2, (.58, .55, .48), 6, 2) for b in np.arange(11)*2*math.pi/11]; lathe(x, z, y, [(.5, .04), (0, .05)], (.09, .085, .08), 8); [beam((x+math.cos(b)*1.7-math.sin(b)*.8, y+.2, z+math.sin(b)*1.7+math.cos(b)*.8), (x+math.cos(b)*1.7+math.sin(b)*.8, y+.2, z+math.sin(b)*1.7-math.cos(b)*.8), .34, .34, WOOD) for b in (0, 2.1, 4.2)]
        elif k == 'picnic_table': table(x, z)
        elif k in ('swing', 'basketswing', 'baby_swing'):
            f = face(x, z, 3.2, a)
            for u in (0, 3.2): [beam(f.at(u, -.1, v), f.at(u, 2.3, 0), .1, .1, WOOD) for v in (-.9, .9)]
            beam(f.at(0, 2.3, 0), f.at(3.2, 2.3, 0), .11, .11, WOOD)
            for u in ((1.0, 2.2) if k != 'basketswing' else (1.6,)): s = .2 if k != 'basketswing' else .5; [beam(f.at(u+e, 2.3, 0), f.at(u+e, .5, .1), .025, .025, IRON) for e in (-s, s)]; beam(f.at(u-s, .48, .1), f.at(u+s, .48, .1), .2 if s < .3 else .9, .06, IRON)
        elif k == 'seesaw': beam((x, y-.1, z), (x, y+.5, z), .16, .16, IRON, (1, 0, 0)); beam((x-d[0]*1.5, y+.3, z-d[1]*1.5), (x+d[0]*1.5, y+.72, z+d[1]*1.5), .22, .08, col)
        elif k == 'springy': lathe(x, z, y, [(.1, 0), (.1, .4), (0, .4)], IRON, 8); beam((x-d[0]*.4, y+.5, z-d[1]*.4), (x+d[0]*.4, y+.55, z+d[1]*.4), .22, .3, col); beam((x+d[0]*.25, y+.6, z+d[1]*.25), (x+d[0]*.3, y+.95, z+d[1]*.3), .1, .1, col)
        elif k == 'sandpit': f = face(x, z, 3., a); [f.box(*b, -.1, .28, *c_, WOOD, True) for b, c_ in (((0, 3), (-1.5, -1.3)), ((0, 3), (1.3, 1.5)), ((0, .2), (-1.5, 1.5)), ((2.8, 3), (-1.5, 1.5)))]; quad(f.at(.1, .12, -1.4), f.at(2.9, .12, -1.4), f.at(2.9, .12, 1.4), f.at(.1, .12, 1.4), (.72, .64, .47))
        elif k in ('slide', 'structure', 'playhouse', 'climbingframe'):
            f = face(x, z, 1.6, a); h_ = 1.4; [f.box(u, u+.1, -.2, 2.9, v, v+.1, WOOD, True) for u in (0, 1.5) for v in (-.8, .7)]; f.box(0, 1.6, h_-.08, h_, -.8, .8, WOOD, True); [f.box(0, 1.6, h_+.35*j, h_+.35*j+.08, -.8, -.72, WOOD, True) for j in (1, 2)]
            for s in (-1, 1): quad(f.at(-.15, 2.75, s*.95), f.at(1.75, 2.75, s*.95), f.at(1.75, 3.35, 0), f.at(-.15, 3.35, 0), col)
            beam(f.at(.8, h_, .8), f.at(.8, .25, 3.1), .5, .05, (.62, .64, .64)); [beam(f.at(.8+e, h_+.1, .8), f.at(.8+e, .35, 3.1), .05, .2, col) for e in (-.27, .27)]; [beam(f.at(1.6, .3*j, -.4+.0), f.at(1.6, .3*j, .4), .05, .05, DARKWOOD) for j in (1, 2, 3, 4)]
        elif k == 'snow_cannon': lathe(x, z, y, [(.5, 0), (.12, .15), (.12, 1.1)], IRON, 8); beam((x-d[0]*.5, y+1.4, z-d[1]*.5), (x+d[0]*.5, y+1.7, z+d[1]*.5), .75, .75, (.80, .66, .14))
        elif k == 'gate':      # a carved Szekler gate over the path
            f = face(x, z, 4.4, math.pi/4); [f.box(u, u+.28, -.3, 3.1, -.14, .14, DARKWOOD, True) for u in (0, 1.2, 4.1)]; f.box(-.2, 4.6, 3.1, 3.4, -.16, .16, DARKWOOD, True); [quad(f.at(-.4, 3.4, s*.6), f.at(4.8, 3.4, s*.6), f.at(4.8, 3.95, 0), f.at(-.4, 3.95, 0), (.26, .19, .13)) for s in (-1, 1)]; [beam(f.at(u, 2.3, 0), f.at(u+e, 3.1, 0), .16, .12, DARKWOOD) for u, e in ((1.45, .7), (4.1, -.7))]
        elif k in ('mast', 'tower'): lattice(x, z, float(t.get('height') or 12), k == 'tower')
        count('normafa stone' if i == 736140407 else k)
    # ------------------------------------------------------------ the ground picture of Normafa, the ski run and Anna-rét
    i0, j0 = int((WANT[0]-m['x0'])//C), int((WANT[1]-m['z0'])//C); i1, j1 = int((WANT[2]-m['x0'])//C)+1, int((WANT[3]-m['z0'])//C)+1; h_ = np.asarray(hgt, float).reshape(-1, NX); X0, Z0, X1, Z1, c = m['x0']+i0*C, m['z0']+j0*C, m['x0']+i1*C, m['z0']+j1*C, C/SUB; nx, nz = (i1-i0)*SUB+1, (j1-j0)*SUB+1; gx, gz = np.meshgrid(np.arange(nx)/SUB+i0, np.arange(nz)/SUB+j0)
    a, b = gx.astype(int), gz.astype(int); u, v = gx-a, gz-b; F = np.where(u+v <= 1, h_[b, a]+(h_[b, a+1]-h_[b, a])*u+(h_[b+1, a]-h_[b, a])*v, h_[b+1, a+1]+(h_[b+1, a]-h_[b+1, a+1])*(1-u)+(h_[b, a+1]-h_[b+1, a+1])*(1-v)); F.astype(np.float32).tofile(OUT/'norma_h.bin')
    def ground(x, z): a, b = (x-X0)/c, (z-Z0)/c; i, k = int(a), int(b); a, b = a-i, b-k; return float(F[k, i]+(F[k, i+1]-F[k, i])*a+(F[k+1, i]-F[k, i])*b if a+b <= 1 else F[k+1, i+1]+(F[k+1, i]-F[k+1, i+1])*(1-a)+(F[k, i+1]-F[k+1, i+1])*(1-b))
    (OUT/'norma.json').write_text(json.dumps(dict(x0=X0, z0=Z0, x1=X1, z1=Z1, nx=nx, nz=nz, cell=c)))
    window = shapely.box(X0, Z0, X1, Z1); IW, IH = round((X1-X0)/PX), round((Z1-Z0)/PX); ex, ez = (X1-X0)/IW, (Z1-Z0)/IH; im = Image.open(OUT/'ground.png').convert('RGBA'); sx, sz = im.width/(m['x1']-m['x0']), im.height/(m['z1']-m['z0']); im = im.transform((IW, IH), Image.AFFINE, (ex*sx, 0, (X0-m['x0'])*sx, 0, ez*sz, (Z0-m['z0'])*sz), Image.BILINEAR); A = np.asarray(im).astype(np.float32).copy()
    px, pz = np.meshgrid(X0+(np.arange(IW)+.5)*ex, Z0+(np.arange(IH)+.5)*ez); n1, n2, n3 = (noise(px/s, pz/s, k).astype(np.float32) for s, k in ((8, 1), (1.9, 2), (.7, 3)))
    def mask(geoms, blur=1.2, rough=0.):
        k = Image.new('L', (IW, IH), 0); d = ImageDraw.Draw(k)
        for q in geoms:
            for r in getattr(q, 'geoms', [q]):
                if r.geom_type == 'Polygon' and not r.is_empty: d.polygon([((x-X0)/ex, (z-Z0)/ez) for x, z in r.exterior.coords], fill=255); [d.polygon([((x-X0)/ex, (z-Z0)/ez) for x, z in h.coords], fill=0) for h in r.interiors]
        return smooth((np.asarray(k.filter(ImageFilter.GaussianBlur(blur/PX))).astype(np.float32)/255+rough*(.55*n2+.45*n1-.5)-.32)/.36)
    def paint(k, col, alpha=None):
        for q in range(3): A[..., q] = A[..., q]*(1-k)+col[q]*k
        if alpha is not None: A[..., 3] = A[..., 3]*(1-k)+alpha*k
    pol = lambda key, *v: [Polygon(q).buffer(0) for _, t, q in ways if t.get(key) in v and len(q) > 3 and Polygon(q).intersects(window)]; dry = .55*n1+.45*n2
    paint(mask(pol('landuse', 'meadow')+pol('natural', 'grassland'), 1.8, .6), (98+30*dry, 124+12*dry, 62+14*dry)); runs = [LineString(q).buffer(11) for i, t, q in ways if t.get('cutline') == 'piste' and len(q) > 1]; paint(mask(runs, 3, .7), (100+28*dry, 124+12*dry, 62+14*dry)); paint(mask(pol('leisure', 'playground'), .5, .4), [v*(.88+.24*n3) for v in (158, 141, 110)], 160)
    look = {'gravel': (172, 162, 142), 'fine_gravel': (180, 169, 146), 'pebblestone': (165, 156, 138), 'compacted': (170, 157, 131), 'asphalt': (104, 103, 100), 'paving_stones': (150, 146, 138), 'sett': (128, 124, 116), 'dirt': (112, 96, 74), 'wood': (120, 94, 66)}; hard = ('asphalt', 'paving_stones', 'concrete', 'sett'); paths = []
    for i, t, q in ways:
        if t.get('highway') in ('path', 'footway', 'track', 'cycleway', 'steps') and t.get('footway') not in ('sidewalk', 'crossing') and len(q) > 1 and LineString(q).intersects(window): sf = t.get('surface', 'ground'); w = float(t.get('width', 0)) or {'track': 2.6, 'cycleway': 2.2, 'footway': 1.9}.get(t['highway'], 1.3); paths.append((LineString(q), w, sf)); paint(mask([paths[-1][0].buffer(w/2+.2)], .4, 0. if sf in hard else .5), [v*(.87+.26*n3) for v in look.get(sf, (118, 103, 80))], 160)
    Image.fromarray(np.clip(__import__('bare').mark(A, OUT, X0, Z0, X1, Z1), 0, 255).astype(np.uint8), 'RGBA').save(OUT/'norma.png'); way = shapely.union_all([l.buffer(w/2+.4) for l, w, _ in paths]); shapely.prepare(way); cut = shapely.union_all(runs+[Polygon(Q).buffer(2)]); shapely.prepare(cut)
    things = shapely.union_all([Point(q).buffer(2.6) for i, t, q in dots if (t.get('playground') or t.get('leisure') in ('firepit', 'picnic_table') or t.get('historic') in ('wayside_shrine', 'wayside_cross', 'boundary_stone', 'memorial') or t.get('man_made') in ('mast', 'tower', 'cross')) and hood.contains(Point(q))]); shapely.prepare(things)
    for name in ('trees', 'shrubs'):
        v = np.fromfile(OUT/f'{name}.bin', np.float32).reshape(-1, 4); x, z = v[:, 0].astype(float), v[:, 2].astype(float); near = np.flatnonzero((x > -7150) & (x < -4430) & (z > -1400) & (z < 570)); p, q = x[near], z[near]; bad = shapely.contains_xy(way, p, q) | shapely.contains_xy(things, p, q) | (shapely.contains_xy(cut, p, q) & (dice.random(len(near)) < .96)); count(name+' cleared', int(bad.sum())); np.delete(v, near[bad], 0).tofile(OUT/f'{name}.bin')
    tr = json.load(open(OUT/'traffic.json')); shut = shapely.union_all([Polygon(q).buffer(.6) for q in g['BLOCK'] if window.contains(Point(q[0]))]+[G[i] for i in g['build_t'].query(window) if i < len(G)]+[lanes.intersection(window)])
    for l, w, sf in paths:
        if l.length < 25 or not window.contains(l) or l.distance(shut) < .3: continue
        q = [l.interpolate(s).coords[0] for s in np.linspace(0, l.length, max(int(l.length/4), 2)+1)]; y = [ground(*a)+.02 for a in q]; tr['walks'].append(dict(p=[round(float(v), 2) for a, b in zip(q, y) for v in (a[0], b, a[1])], k=0)); count('walks')
    json.dump(tr, open(OUT/'traffic.json', 'w'), separators=(',', ':')); print('svabhegy: picture %d x %d,' % (IW, IH), made)

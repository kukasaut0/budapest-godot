"""The Buda Castle district, called by monuments.py: cobbled squares, ramparts along the mapped walls, gates and towers, the
funicular, the tunnel portals, monuments of the squares, house colours. Lines and places are from the map; shapes are stylised."""
import json, math, flowerbeds
import numpy as np, shapely
from shapely.geometry import Point, LineString, Polygon
from shapely.strtree import STRtree
from PIL import Image, ImageDraw
OLD = (.70, .65, .54); COPE = (.80, .77, .68); DARKER = (.60, .55, .45); IRON = (.10, .11, .11); BRONZE = (.24, .31, .25); RED = (.42, .12, .10); CREAM = (.86, .80, .62)
PAINT = [(.86, .74, .50), (.83, .66, .47), (.80, .60, .50), (.74, .76, .62), (.70, .74, .76), (.87, .82, .70), (.82, .70, .58), (.78, .72, .56), (.85, .78, .62), (.72, .66, .58)]
def plateau(SRC, proj):
    """the top of Castle Hill: what the mapped city walls enclose, gaps up to 48 m closed"""
    L = [LineString([proj(a['lat'], a['lon']) for a in e['geometry'] if a]) for e in json.load(open(SRC/'f.json'))['elements'] if (e.get('tags') or {}).get('barrier') == 'city_wall' and len(e.get('geometry') or []) > 1]
    L = [l for l in L if -2150 < l.coords[0][0] < -940 and -900 < l.coords[0][1] < 420]; ring = shapely.union_all(L).buffer(24); ring = max(getattr(ring, 'geoms', [ring]), key=lambda p: Polygon(p.exterior).area)
    p = Polygon(ring.exterior).buffer(-23.5); return max(getattr(p, 'geoms', [p]), key=lambda q: q.area)
def terrace(hgt, SRC, proj, xs, zs):
    """The elevation data smooths the ramparts into a slope. Bring back the step: level ground up to the wall, the foot of
    the slope right below it (at most 4 m each way), fading out where a street passes a gate. Called by build_data.py."""
    P = plateau(SRC, proj); edge = P.exterior; cx, cz = np.meshgrid(xs, zs); near = shapely.dwithin(shapely.points(cx, cz), edge, 17); out = hgt.copy(); cell = xs[1]-xs[0]
    gates, ways = [], []
    for e in json.load(open(SRC/'r.json'))['elements']:
        t = e.get('tags') or {}; k = t.get('highway')
        if not k or t.get('tunnel') == 'yes' or len(e.get('geometry') or []) < 2: continue
        l = LineString([proj(a['lat'], a['lon']) for a in e['geometry'] if a])
        if l.distance(P) > 5: continue
        q = l.intersection(edge.buffer(.5)); walk = k in ('footway', 'path', 'steps', 'pedestrian', 'cycleway', 'corridor')
        if not walk: ways.append(l)
        if not q.is_empty: gates.append((q, 12 if walk else 40))
    ways = shapely.union_all(ways)
    for j, i in zip(*np.nonzero(near)):
        p = np.array([cx[j, i], cz[j, i]]); s = edge.project(Point(p)); a, b = (np.array(edge.interpolate(max(min(s+k, edge.length), 0)).coords[0]) for k in (-6, 6)); t = b-a
        if np.hypot(*t) < 1: continue
        n = np.array([t[1], -t[0]])/np.hypot(*t); q = np.array(edge.interpolate(s).coords[0]); n = n if P.contains(Point(q+n*2)) else -n; d = (p-q)@n      # n = into the castle
        def h(r):
            u, v = (q[0]+n[0]*r-xs[0])/cell, (q[1]+n[1]*r-zs[0])/cell; a_, b_ = int(u), int(v); u -= a_; v -= b_; return float((hgt[b_, a_]*(1-u)+hgt[b_, a_+1]*u)*(1-v)+(hgt[b_+1, a_]*(1-u)+hgt[b_+1, a_+1]*u)*v)
        w = min([1.]+[max(0., (g.distance(Point(p))-r*.35)/(r*.65)) for g, r in gates])*(.45 if ways.distance(Point(p)) < 13 else 1.); hi, lo = h(17), h(-17)
        if hi-lo < 2: continue
        aim = hi if d > -1.5 else lo; k = 1. if abs(d) < 11 else (17-abs(d))/6; out[j, i] = hgt[j, i]+np.clip(aim-hgt[j, i], -4, 4)*w*max(k, 0)
    print('castle terrace: %d points, up to +%.1f / %.1f m' % ((out != hgt).sum(), (out-hgt).max(), (out-hgt).min())); return out
def build(g):
    SRC, OUT, proj, ground, level, rec, G = (g[k] for k in ('SRC', 'OUT', 'proj', 'ground', 'level', 'rec', 'G'))
    Wall, beam, lathe, ball, quad, tri, figure, cross, solid = (g[k] for k in ('Wall', 'beam', 'lathe', 'ball', 'quad', 'tri', 'figure', 'cross', 'solid'))
    STONE, PALE, WHITE, GLASS, DOOR, GOLD, COPPER, SLATE, TILE = (g[k] for k in ('STONE', 'PALE', 'WHITE', 'GLASS', 'DOOR', 'GOLD', 'COPPER', 'SLATE', 'TILE'))
    city, keepw, rail = [], [], []; got = set()
    for f in ('f', 'r', 'r2'):
        for e in json.load(open(SRC/f'{f}.json'))['elements']:
            t = e.get('tags') or {}; k = t.get('barrier')
            if e['id'] in got or 'geometry' not in e or not (k in ('city_wall', 'retaining_wall') or t.get('railway') == 'funicular'): continue
            q = [proj(a['lat'], a['lon']) for a in e['geometry'] if a]
            if len(q) < 2 or not (-2150 < q[0][0] < -940 and -900 < q[0][1] < 420): continue
            got.add(e['id']); (rail if k is None else city if k == 'city_wall' else keepw).append((e['id'], LineString(q)))
    HILL = plateau(SRC, proj)
    # ---- squares and yards: cobbles instead of hillside grass
    lawns = []
    for f in ('a', 'a2'):
        for e in json.load(open(SRC/f'{f}.json'))['elements']:
            t = e.get('tags') or {}
            if 'geometry' in e and len(e['geometry']) > 3 and not t.get('building') and (t.get('leisure') in ('park', 'garden') or t.get('landuse') in ('grass', 'forest', 'flowerbed')) and t.get('garden:type') != 'courtyard':
                p = Polygon([proj(a['lat'], a['lon']) for a in e['geometry']]).buffer(0)
                if p.intersects(HILL) and p.area < 60000: lawns.append(p)
    stone = HILL.buffer(-1.2).difference(shapely.union_all(lawns)); im = Image.open(OUT/'ground.png').convert('RGBA'); w, h = im.size; m = g['meta']; X, Z = w/(m['x1']-m['x0']), h/(m['z1']-m['z0']); mask = Image.new('L', im.size, 0); d_ = ImageDraw.Draw(mask)
    for p in getattr(stone, 'geoms', [stone]):
        pix = lambda r: [((x-m['x0'])*X, (z-m['z0'])*Z) for x, z in r.coords]; d_.polygon(pix(p.exterior), fill=255); [d_.polygon(pix(r), fill=0) for r in p.interiors]
    im.paste((128, 121, 109, 200), mask=mask); im.save(OUT/'ground.png')      # alpha 200 = cobbles, see terrain.gdshader
    s = np.fromfile(OUT/'shrubs.bin', np.float32).reshape(-1, 4); out = shapely.contains_xy(stone, s[:, 0].astype(float), s[:, 2].astype(float)); s[~out].tofile(OUT/'shrubs.bin')
    # ---- ramparts
    cuts = [g['lines'][i].buffer(g['roads'][i]['w']/2+.45) for i in range(len(g['roads'])) if g['lines'][i].distance(HILL) < 60 and g['roads'][i]['k'] != 'tram']+[l.buffer(.8) for l in g['walks'].geometries if l.distance(HILL) < 60]
    cuts += [G[i].buffer(.25) for i in g['build_t'].query(HILL.buffer(60)) if i < len(G)]; cuts = shapely.union_all(cuts); nice = {222572102, 33300729, 202164202, 234250243, 222572104}; total = 0.; high = 0.
    def rampart(l, kind, seed):
        nonlocal total, high
        pts = np.array(shapely.segmentize(l, 3.5).coords); L = l.length; n = len(pts); t = np.gradient(pts, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; nr = np.column_stack([t[:, 1], -t[:, 0]])
        side = np.sign(sum(ground(*(p+q*6))-ground(*(p-q*6)) for p, q in zip(pts, nr))) or 1.; out_ = -nr*side      # out_ = downhill, away from the castle
        top = np.array([max(ground(*(p-o*k)) for k in ((0, 1.5, 3., 6., 9.) if kind != 'keep' else (0, 1.5, 3.))) for p, o in zip(pts, out_)]); low = np.array([min(ground(*(p+o*k)) for k in (0, 1.2, 2.4, 3.2)) for p, o in zip(pts, out_)])-1.2
        if n > 4: k = np.array([1, 2, 1])/4; top = np.maximum(top, np.convolve(np.pad(top, 1, 'edge'), k, 'valid'))
        solid_h = {'nice': .15, 'war': 1.25, 'city': 1.15, 'keep': .75}[kind]; line = np.array([ground(*p) for p in pts]); y1 = np.maximum(top+solid_h, line+(1.95 if kind != 'nice' else .15)); r = np.random.default_rng(seed); th = .62 if kind != 'keep' else .36
        P = lambda i, o, y: (pts[i][0]+out_[i][0]*o, y, pts[i][1]+out_[i][1]*o); batter = np.clip((y1-low)*.07, .05, .7)
        for i in range(n-1):
            j = i+1; f = r.uniform(.90, 1.07); col = tuple(c*f for c in OLD); foot = tuple(c*f*.88 for c in OLD); yi, yj = low[i]+(y1[i]-low[i])*.35, low[j]+(y1[j]-low[j])*.35; bi, bj = batter[i]*.6, batter[j]*.6
            quad(P(i, th+batter[i], low[i]), P(j, th+batter[j], low[j]), P(j, th+bj, yj), P(i, th+bi, yi), foot); quad(P(i, th+bi, yi), P(j, th+bj, yj), P(j, th, y1[j]), P(i, th, y1[i]), col)
            quad(P(i, -th, line[i]-1), P(j, -th, line[j]-1), P(j, -th, y1[j]), P(i, -th, y1[i]), col); e = .12
            for a, b, c, d in (((th+e, 0), (th+e, .22), 0, 0), ((-th-e, 0), (-th-e, .22), 0, 0), ((-th-e, .22), (th+e, .22), 0, 0), ((th+e, 0), (th, 0), 0, 0)): quad(P(i, a[0], y1[i]+a[1]), P(j, a[0], y1[j]+a[1]), P(j, b[0], y1[j]+b[1]), P(i, b[0], y1[i]+b[1]), COPE)
            if kind != 'keep' and y1[i]-low[i] > 3.5: beam(P(i, th+.08, y1[i]-1.5), P(j, th+.08, y1[j]-1.5), .22, .28, COPE)      # string course
        for i in (0, n-1): quad(P(i, th+batter[i], low[i]), P(i, -th, low[i]), P(i, -th, y1[i]), P(i, th, y1[i]), OLD)
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]); at = lambda u: (np.array([np.interp(u, s, pts[:, 0]), np.interp(u, s, pts[:, 1])]), float(np.interp(u, s, y1)), out_[min(int(np.searchsorted(s, u)), n-1)])
        g['FINE'][0] = True
        if kind == 'nice':
            for u in np.arange(.4, s[-1]-.3, .62): p, y, _ = at(u); lathe(p[0], p[1], y+.22, [(.09, 0), (.13, .22), (.06, .5), (.10, .74)], WHITE, 6)
        if kind == 'war':
            for u in np.arange(1.1, s[-1]-.9, 2.3): p, y, o = at(u); beam((p[0], y+.2, p[1]), (p[0], y+1.15, p[1]), 1.05, 1.3, OLD, (o[0], 0, o[1])); beam((p[0], y+1.15, p[1]), (p[0], y+1.27, p[1]), 1.2, 1.5, COPE, (o[0], 0, o[1]))
        g['FINE'][0] = False
        if kind == 'nice':
            for i in range(n-1): beam(P(i, 0, y1[i]+1.03), P(i+1, 0, y1[i+1]+1.03), .42, .16, COPE)
            for u in np.arange(0, s[-1], 7.): p, y, o = at(u); beam((p[0], y, p[1]), (p[0], y+1.25, p[1]), .55, .55, WHITE, (o[0], 0, o[1])); ball(p[0], p[1], y+1.25, .24, .42, WHITE, 8, 3)
        for a, b, o, q in zip(pts, pts[1:], out_, y1): solid([a+o*(th+.3), b+o*(th+.3), b-o*(th+.1), a-o*(th+.1)])
        total += L; high = max(high, float((y1-low).max()-1.2))
    done = shapely.union_all([l for _, l in city]).buffer(1.5)
    for i, l in city+keepw:
        keep_ = i not in {k for k, _ in city}; l = l.difference(cuts)
        if keep_: l = l.difference(done)
        if keep_ and (l.is_empty or l.distance(HILL) > 90 or any(l.distance(r) < 6 for _, r in rail) or l.centroid.x > -1050 and l.centroid.y < 0): continue
        l = shapely.line_merge(l) if l.geom_type == 'MultiLineString' else l
        for k, q in enumerate(getattr(l, 'geoms', [l])):
            if q.geom_type == 'LineString' and q.length > 1.2: rampart(q, 'keep' if keep_ else 'nice' if i in nice else 'war' if q.centroid.y > 110 else 'city', i % 9999+k)
    # ---- towers and gates
    by = {}
    for i, b in enumerate(rec): by.setdefault(b['id'], []).append(i)
    note, raise_to, steepen, roof_things, edges, wall = (g[k] for k in ('note', 'raise_to', 'steepen', 'roof_things', 'edges', 'wall')); c_of = lambda i: np.array(G[i].centroid.coords[0])
    def blank(i, col): note(i); b = rec[i]; b['e'] = [[2]*len(e) for e in b['e']]; b['c'] = list(col); roof_things(i, g['ROOFK'], None); return b
    def medieval(i, h, rh, roof, merlon=True):
        b = blank(i, OLD); raise_to(i, h); steepen(i, rh) if rh else None; b['rc'] = list(roof); y = b['y']; c = c_of(i); R = math.sqrt(G[i].area/math.pi); top = y+b['h']
        lathe(c[0], c[1], y-1, [(R*1.22, 0), (R*1.05, h*.35)], OLD, 20); lathe(c[0], c[1], top-2.2, [(R*1.02, 0), (R*1.17, .7), (R*1.17, 2.3), (R*.98, 2.3)], COPE if not merlon else OLD, 20)
        for k in range(20): t = k*math.pi/10; o = np.array([math.cos(t), math.sin(t)]); q = c+o*R*1.1; beam((q[0], top-2.3, q[1]), (q[0], top-1.5, q[1]), .35, .5, COPE, (o[0], 0, o[1]))
        for k in range(8):
            t = k*math.pi/4+.2; o = np.array([math.cos(t), math.sin(t)]); w = Wall(c+o*R*1.02-np.array([-o[1], o[0]])*.5, np.array([-o[1], o[0]]), o, 1., y)
            for v in np.arange(h*.42+(k % 2)*2, h-3.4, 5.): w.box(.32, .68, v, v+1.5, 0, .06, GLASS); w.box(.2, .8, v-.16, v, -.1, .14, COPE); w.box(.2, .8, v+1.5, v+1.7, -.1, .14, COPE)
            if merlon and not rh: q = c+o*R*1.08; beam((q[0], top, q[1]), (q[0], top+1.2, q[1]), R*.45, .6, OLD, (o[0], 0, o[1]))
        cross(c[0], c[1], top+(rh or 0)+.2, .5) if rh else None
    for i in by.get(486454446, []): medieval(i, 19., 9., TILE)
    for i in by.get(592850906, []): medieval(i, 22., 8., TILE)
    for i in by.get(306003619, []):
        b = blank(i, OLD)
        for a, d, o, L in edges(i, 1.5):
            w = wall(i, a, d, o, L); hh = b['y']+b['h']-w.y; [w.box(u-.55, u+.55, hh, hh+1.1, -.6, .1, OLD) for u in np.arange(.8, L-.5, 2.)]; w.box(0, L, hh-.3, hh, 0, .3, COPE); w.box(L/2-.2, L/2+.2, hh*.45, hh*.45+1.4, 0, .08, GLASS)
    for i in by.get(306002212, []):      # Vienna Gate
        b = blank(i, (.80, .74, .62)); raise_to(i, 9.5)
        for a, d, o, L in edges(i, 9.):
            w = wall(i, a, d, o, L); hh = b['y']+b['h']-w.y; w.arch(L/2, 0, 5.2, hh-3., .08, DOOR, PALE, 12, key=False); w.box(0, L, hh-1.9, hh-1.45, 0, .45, PALE); w.box(-.2, L+.2, hh-.3, hh+.25, 0, .6, PALE); w.text('BÉCSI KAPU', L/2, hh-.95, 5.6, .36*2, .1, 0)
            for u in (L/2-4.2, L/2+4.2):
                if .9 < u < L-.9: w.box(u-.6, u+.6, 0, hh-1.9, 0, .35, PALE)
            w.gable(L/2-3.2, L/2+3.2, hh+.25, 1.5, -.4, .5, PALE)
    # ---- the square in front of the church: plague column, St Stephen, town hall clock
    def spot(x, z, r):
        for k in range(400):
            a = k*2.4; q = math.sqrt(k)*1.1; p = (x+math.cos(a)*q, z+math.sin(a)*q)
            if not any(g['near'](g[t], *p, r+e) for t, e in (('build_t', .5), ('drive_t', .6), ('walks', .3))): return p
        return None
    disc = lambda x, z, r: solid([(x+math.cos(t)*r, z+math.sin(t)*r) for t in np.arange(12)*math.pi/6]); put = []
    if p := spot(-1608, -470, 4.):
        x, z = p; y = level(x, z); disc(x, z, 4.2); lathe(x, z, y-.5, [(4.0, 0), (4.0, .75), (3.6, .75), (3.6, 1.), (3.2, 1.), (3.2, 1.25)], STONE, 6)
        for k in range(6):
            t = k*math.pi/3; a = np.array([x+math.cos(t)*3.0, z+math.sin(t)*3.0]); b = np.array([x+math.cos(t+math.pi/3)*3.0, z+math.sin(t+math.pi/3)*3.0]); L = np.hypot(*(b-a)); d = (b-a)/L; Wall(a, d, np.array([d[1], -d[0]]), L, y+.75).rail(0, L, 0, 0, WHITE, .95, 3)
        lathe(x, z, y+.75, [(1.9, 0), (1.9, .4), (1.6, .5), (1.5, 2.6), (1.9, 2.9), (1.9, 3.1), (1.2, 3.2), (1.05, 5.4), (1.4, 5.6), (1.4, 5.8), (.75, 5.9), (.5, 10.6)], PALE, 6)
        for n, r, h, H in ((6, 1.62, 3.85, 2.1), (3, 1.15, 6.55, 1.9)):
            for k in range(n): t = k*2*math.pi/n+.5; figure(x+math.cos(t)*r, z+math.sin(t)*r, y+h, H, WHITE)
        for k in range(16): t = k*2.4; h = 7.2+k*.24; ball(x+math.cos(t)*.6, z+math.sin(t)*.6, y+h, .26, .3, PALE, 6, 3)
        for k in range(12): t = k*math.pi/6; beam((x, y+12.2, z), (x+math.cos(t)*1.15, y+12.2+math.sin(t)*1.15, z), .09, .09, GOLD)
        for k in (-.4, .4): figure(x+k, z, y+11.2, 1.3, WHITE)
        lathe(x, z, y+12., [(0, 0), (.3, .25), (0, .5)], GOLD, 8)
    NAMES = g['names']; K = NAMES.index('st_rider')
    if p := spot(-1532, -474, 3.4):
        x, z = p; y = level(x, z); disc(x, z, 3.7); lathe(x, z, y-.5, [(3.6, 0), (3.6, .8), (3.2, .8), (3.2, 1.1), (2.8, 1.1), (2.8, 2.4), (3.0, 2.5), (3.0, 2.7), (0, 2.7)], WHITE, 20)
        for k in range(20): t = k*math.pi/10; o = (math.cos(t), math.sin(t)); g['FINE'][0] = True; lathe(x+o[0]*2.86, z+o[1]*2.86, y+.65, [(.12, 0), (.09, 1.1)], PALE, 6); g['FINE'][0] = False
        print('St Stephen at', round(x, 1), round(z, 1)); put.append([K, x, y+2.15, z, 2.2, 0, 1.15, .5]); o = np.array([math.sin(2.2), math.cos(2.2)]); d = np.array([o[1], -o[0]]); Wall(np.array([x, z])-d*.9, d, o, 1.8, y+2.15).text('Szent István király', .9, 1.5, 1.7, 1.7*48/256, 1.97+.02, 1)
    for i in by.get(4511791, []):
        c = np.array(max(G[i].exterior.coords, key=lambda q: -math.dist(q, (-1616, -439)))); c = c+(c_of(i)-c)/np.hypot(*(c_of(i)-c))*4.5; b = rec[i]; y = b['y']+b['h']; beam((c[0], y-1, c[1]), (c[0], y+7, c[1]), 4.2, 4.2, CREAM); beam((c[0], y+6.8, c[1]), (c[0], y+7.3, c[1]), 5, 5, PALE)
        for o in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            o = np.array(o, float); d = np.array([-o[1], o[0]]); w = Wall(c+o*2.1-d*2.1, d, o, 4.2, y); t = np.linspace(0, 2*math.pi, 17); f = lambda a, r: w.at(2.1+r*math.cos(a), 5.1+r*math.sin(a), .1)
            [tri(w.at(2.1, 5.1, .1), f(a, 1.2), f(q, 1.2), WHITE) for a, q in zip(t, t[1:])]; beam(w.at(2.1, 5.1, .16), w.at(2.1, 6.1, .16), .1, .05, IRON); beam(w.at(2.1, 5.1, .16), w.at(2.8, 5.4, .16), .1, .05, IRON)
        g['spire'](c[0], c[1], y+7.3, 4.2, 7.5, 'b', (1, 0), COPPER)
    # ---- Matthias Fountain on the palace wall
    F = np.array([-1197.6, 151.7]); u = np.array([.6587, .7524]); q = np.array([-1097., 190.])-u*93.5+np.array([u[1], -u[0]])*-50.5      # the face of the palace's west wing (tools/hybrid/palace_model.py)
    o = -u; d = np.array([-o[1], o[0]]); q = q+o*.9
    if math.dist(q, F) < 14:
        w = Wall(q-d*6, d, o, 12, level(*(q+o*3))); w.box(-.3, 12.3, -.5, 14.4, -1.2, .1, STONE); w.box(-.6, 12.6, 14.2, 14.7, -1.2, .5, PALE); w.box(0, 12, -.5, .5, 0, 5.2, STONE); w.box(.6, 11.4, .5, .56, .4, 4.8, (.10, .20, .24)); w.box(0, 12, .5, .95, 4.8, 5.2, PALE); [w.box(u, u+.4, .5, .95, 0, 5.2, PALE) for u in (0, 11.6)]
        w.arch(6, .5, 7., 10.5, .25, DARKER, PALE, 14, key=False); [w.column(u, .9, .5, .42, 8., PALE, 12) for u in (.9, 2., 10., 11.1)]; w.box(.2, 11.8, 8.5, 9.3, 0, 1.5, PALE); w.gable(2, 10, 11.6, 2., 0, .9, PALE); g_ = np.random.default_rng(3)
        for k in range(26): u = g_.uniform(2.8, 9.2); v = max(.4, 4.6-abs(u-6)*1.2)*g_.uniform(.2, 1); c = w.at(u, .5, g_.uniform(.8, 1.4)+(4.6-v)*.35); lathe(c[0], c[2], c[1], [(g_.uniform(.5, .9), 0), (g_.uniform(.4, .7), v*.7), (.15, v)], DARKER, 6)
        for u, v, z, H in ((6, 5., 1.3, 2.7), (3.6, 2.7, 1.8, 2.), (8.5, 2.7, 1.8, 2.), (2.6, 1.4, 2.9, 1.8), (9.5, 1.4, 2.9, 1.8)): c = w.at(u, v, z); figure(c[0], c[2], c[1], H, BRONZE)
        for u in (4.6, 6., 7.4): c = w.at(u, 1.2, 3.); beam(c, w.at(u+.9, 1.35, 3.2), .32, .4, BRONZE); beam(w.at(u+.9, 1.5, 3.2), w.at(u+1.2, 1.75, 3.3), .22, .24, BRONZE)      # hounds
        solid([w.at(u, 0, z)[::2] for u, z in ((0, .1), (12, .1), (12, 5.3), (0, 5.3))])
    # ---- funicular: two inclined tracks between stone walls, two stepped cars
    if rail:
        tr = [np.array(l.coords) for _, l in rail]; P = np.concatenate(tr); ax = np.array([-1., .28]); ax /= np.hypot(*ax); lo = P[np.argmin(P@ax)]; hi = P[np.argmax(P@ax)]; ax = (hi-lo)/np.hypot(*(hi-lo)); nx = np.array([-ax[1], ax[0]]); off = (P-lo)@nx; mid = (off.min()+off.max())/2; A = lo+nx*mid; L = float((hi-lo)@ax)
        gy = np.array([ground(*(A+ax*u)) for u in np.linspace(0, L, 60)]); ya, yb = gy[0]+.2, gy[-1]+.2; line = np.linspace(ya, yb, 60); lift = max(float((gy[4:-4]+.25-line[4:-4]).max()), 0.); Y = lambda u: float(np.interp(u, [0, 6, L-6, L], [ya, ya+(yb-ya)*6/L+lift, yb-(yb-ya)*6/L+lift, yb])); at = lambda u, v, dy=0.: (A[0]+ax[0]*u+nx[0]*v, Y(u)+dy, A[1]+ax[1]*u+nx[1]*v); N = 24; us = np.linspace(0, L, N+1)
        for u0, u1 in zip(us, us[1:]):
            quad(at(u0, -4.2), at(u1, -4.2), at(u1, 4.2), at(u0, 4.2), (.50, .47, .42))
            for v in (-4.5, 4.5):
                bot = lambda u: ground(A[0]+ax[0]*u+nx[0]*v, A[1]+ax[1]*u+nx[1]*v)-1; top = lambda u: Y(u)+1.; s = .35
                for k in (-s, s): quad((*at(u0, v+k)[:1], min(bot(u0), Y(u0)-.5), at(u0, v+k)[2]), (*at(u1, v+k)[:1], min(bot(u1), Y(u1)-.5), at(u1, v+k)[2]), at(u1, v+k, 1.), at(u0, v+k, 1.), OLD)
                beam(at(u0, v, 1.1), at(u1, v, 1.1), .95, .22, COPE)
            for v in (-2.72, -1.28, 1.28, 2.72): beam(at(u0, v, .22), at(u1, v, .22), .09, .16, (.34, .34, .35))
        g['FINE'][0] = True; [beam(at(u, v-1.15, .1), at(u, v+1.15, .1), .24, .14, (.22, .17, .13), (0, 1, 0)) for u in np.arange(1, L-1, 1.1) for v in (-2, 2)]; g['FINE'][0] = False
        for u, v in ((L*.30, -2.), (L*.66, 2.)):
            for k in range(3):      # each car: three level cabins, one above the other
                p, q = at(u+k*2.7, v), at(u+(k+1)*2.7, v); f = Y(u+(k+1)*2.7)+.55; c = lambda s, y: (p[0]+(q[0]-p[0])*s, y, p[2]+(q[2]-p[2])*s); beam(c(.02, f-.75), c(.98, f-.75), 2.3, 1.7, RED); beam(c(.02, f+.35), c(.98, f+.35), 2.3, .5, RED); beam(c(.04, f+1.2), c(.96, f+1.2), 2.2, 1.25, GLASS); beam(c(-.02, f+1.95), c(1.02, f+1.95), 2.5, .24, CREAM)
                for s in (.04, .5, .96): beam(c(s, f), c(s, f+1.9), 2.34, .12, CREAM, (ax[0], 0, ax[1]))
        for u in (L*.45, L*.82):      # footbridges over the track
            a, b = at(u, -6.2, 5.), at(u, 6.2, 5.); beam(a, b, 2.4, .35, IRON); [beam((a[0]+ax[0]*k, a[1]+1.1, a[2]+ax[1]*k), (b[0]+ax[0]*k, b[1]+1.1, b[2]+ax[1]*k), .08, .08, IRON) for k in (-1.1, 1.1)]
            for v in (-5.6, 5.6): p = at(u, v, 5.); beam((p[0], ground(p[0], p[2])-1, p[2]), (p[0], p[1], p[2]), 1.4, 1.2, OLD, (ax[0], 0, ax[1]))
            for v in np.arange(-6, 6.1, .6):
                for k in (-1.1, 1.1): p = at(u, v, 5.2); beam((p[0]+ax[0]*k, p[1], p[2]+ax[1]*k), (p[0]+ax[0]*k, p[1]+.9, p[2]+ax[1]*k), .05, .05, IRON)
        solid([at(u, v)[::2] for u, v in ((1, -4.8), (L-1, -4.8), (L-1, 4.8), (1, 4.8))]); bare = Polygon([at(u, v)[::2] for u, v in ((-4, -10), (L+2, -10), (L+2, 10), (-4, 10))])      # trees stand back from the track
        for f in ('trees', 'shrubs'): v = np.fromfile(OUT/f'{f}.bin', np.float32).reshape(-1, 4); v[~shapely.contains_xy(bare, v[:, 0].astype(float), v[:, 2].astype(float))].tofile(OUT/f'{f}.bin')
        for i in g['build_t'].query(LineString([lo, hi]).buffer(12)):
            if i < len(rec) and rec[i]['t'] == 'train_station':
                b = blank(i, CREAM); y1 = b['y']+b['h']
                for a, d, o, SL in edges(i, 2.):
                    w = wall(i, a, d, o, SL); hh = y1-w.y; n = max(int(SL/2.6), 1); w.box(0, SL, w.low, .6, 0, .2, STONE); w.box(0, SL, hh-.35, hh, 0, .5, PALE); w.box(0, SL, hh-1.4, hh-1.25, 0, .2, PALE); [w.arch((k+.5)*SL/n, .6, min(SL/n*.6, 1.7), max(hh-2.4, 1.6), .08, GLASS, PALE) for k in range(n)]; w.rail(0, SL, hh, .2, PALE, .8, 2.6)
                s = g['side'](i, tuple(lo-ax*40) if G[i].distance(Point(lo)) < G[i].distance(Point(hi)) else tuple(hi+ax*40))
                if s: note(i); a, d, o, SL = s; w = wall(i, a, d, o, SL); hh = rec[i]['y']+rec[i]['h']-w.y; W = min(SL*.8, 6); w.box(SL/2-W/2, SL/2+W/2, hh-1.25, hh-.55, 0, .3, PALE); w.text('BUDAVÁRI SIKLÓ', SL/2, hh-.9, W, W/16, .32, 0)
    # ---- Castle Hill tunnel: classical portals
    def portal(w, L, H, name):
        uc = L/2; [w.box(0, L, v, v+.86, 0, .12, STONE) for v in np.arange(0, H-1, .95)]; w.box(uc-8.2, uc+8.2, -1, H, -.3, .5, STONE); w.arch(uc, 0, 9.2, 8.2, .56, (.035, .03, .03), PALE, 16, key=False)
        for v in np.arange(.4, H-3, .8): [w.box(*sorted((uc+k*5.2, uc+k*8.2)), v, v+.68, .5, .62, PALE) for k in (-1, 1)]
        for u in (-7.4, -5.7, 5.7, 7.4): w.column(uc+u, 1.45, 0, .55, H-2.6, PALE, 14)
        w.box(uc-8.6, uc+8.6, H-2.6, H-1.2, 0, 2.3, PALE); w.box(uc-8.9, uc+8.9, H-1.2, H-.8, 0, 2.6, WHITE); w.box(uc-7., uc+7., H-.8, H+1., 0, 1.4, STONE); w.box(uc-7.3, uc+7.3, H+1., H+1.35, 0, 1.7, WHITE); w.text(name, uc, H-1.9, 9., 9/16, 2.34, 0)
    for i in by.get(293068538, []):
        b = blank(i, OLD); raise_to(i, 11.); s = g['side'](i, (-1094, -96))
        if s: a, d, o, L = s; b['c'] = [.76, .74, .68]; w = wall(i, a, d, o, L); m = min((g['lines'][k] for k in range(len(g['roads'])) if g['roads'][k]['k'] != 'tram'), key=lambda l: l.distance(Point(-1161, -76.2))); portal(w, L, b['y']+b['h']-w.y, 'BUDAVÁRI ALAGÚT')
    o = np.array([-1496.9+1161, 19.9+76.2]); o /= np.hypot(*o); d = np.array([-o[1], o[0]]); q = np.array([-1496.9, 19.9]); near_b = [k for k in g['build_t'].query(Point(q+o*2).buffer(8.5), predicate='intersects') if k < len(G)]
    if not near_b: portal(Wall(q-d*9, d, o, 18, level(*(q+o*3))), 18, 10., 'BUDAVÁRI ALAGÚT')
    # ---- Clark Adam ter: flower bed in the roundabout and the zero kilometre stone
    way = shapely.union_all([p for p in g['drive_t'].geometries if p.distance(Point(-1094, -96)) < 60]); holes = [Polygon(q) for p in getattr(way, 'geoms', [way]) for q in p.interiors]; holes = [q for q in holes if 150 < q.area < 3000 and 4*math.pi*q.area/q.length**2 > .8]
    r = 0
    if holes: q = min(holes, key=lambda q: q.distance(Point(-1094, -96))); x, z = q.centroid.coords[0]; r = min(q.exterior.distance(q.centroid)-1.6, 20)
    print('roundabout', len(holes), 'radius %.1f' % r, 'centre', (round(x), round(z)) if r else None)
    if r > 6:
        disc(x, z, r); F_ = lambda q, t: (x+math.cos(t)*q, z+math.sin(t)*q); pt = lambda q, t, dy: (F_(q, t)[0], ground(*F_(q, t))+dy, F_(q, t)[1]); A_ = np.linspace(0, 2*math.pi, 41)      # the square slopes: the bed follows it
        for t0, t1 in zip(A_, A_[1:]):
            quad(pt(r, t0, -.3), pt(r, t1, -.3), pt(r, t1, .62), pt(r, t0, .62), COPE); quad(pt(r, t0, .62), pt(r, t1, .62), pt(r-.35, t1, .62), pt(r-.35, t0, .62), COPE)
            for a, b, col in ((r-.35, r*.80, (.21, .26, .13)), (r*.80, r*.66, (.17, .145, .11)), (r*.66, r*.40, (.21, .26, .13)), (r*.40, r*.24, (.17, .145, .11)), (r*.24, .01, (.21, .26, .13))): quad(pt(a, t0, .5), pt(a, t1, .5), pt(b, t1, .5), pt(b, t0, .5), col)
        ring = lambda a, b: Point(x, z).buffer(r*a, 24).difference(Point(x, z).buffer(r*b, 24)); BL = NAMES.index('blooms')
        for i_, area in ((1, ring(.80, .66)), (2, ring(.40, .24))): put += [[BL, a, ground(a, b)+.5, b, yaw, 0, .95+.25*((ph*97) % 1), ph] for a, b, yaw, ph in flowerbeds.rows(area, i_)]      # flowers in two rings
    if p := spot(-1118, -46, 1.3):
        x, z = p; y = level(x, z); disc(x, z, 1.2); beam((x, y-.3, z), (x, y+.7, z), 1.7, 1.3, STONE); t = np.linspace(0, 2*math.pi, 21)
        for a, b in zip(t, t[1:]): beam((x+.62*math.cos(a), y+2.05+1.2*math.sin(a), z), (x+.62*math.cos(b), y+2.05+1.2*math.sin(b), z), .5, .42, PALE, (0, 0, 1))
        Wall((x-.6, z+.65), (1, 0), (0, 1), 1.2, y).text('0 km', .6, .35, 1., 1*48/256, .02, 1)
    # ---- heights, colours, roofs of the houses
    for i in by.get(25540067, []): note(i); rec[i]['rc'] = [.52, .34, .20]
    n = 0
    for i in g['build_t'].query(HILL, predicate='intersects'):
        if i >= len(rec): continue
        b = rec[i]
        if b['s'] in (1, 5) and not b['c'] and i not in g['WAS'] and not b['m'] and HILL.contains(G[i].centroid): note(i); b['c'] = list(PAINT[(b['id']*7919) % len(PAINT)]); n += 1
    near_put = [k for k in range(len(g['inst'])) if put and g['inst'][k, 0] == K and any(math.dist(g['inst'][k, [1, 3]], (q[1], q[3])) < 1.5 for q in put)]; g['keep'][near_put] = False
    g['inst'] = np.concatenate([g['inst'], np.asarray(put, np.float32).reshape(-1, 8)]); g['keep'] = np.concatenate([g['keep'], np.ones(len(put), bool)]); g['LATE'].extend(range(len(g['inst'])-len(put), len(g['inst'])))
    (OUT/'castle.json').write_text(json.dumps([[round(float(v), 1) for v in q] for q in HILL.simplify(4).exterior.coords])); print('castle: plateau %.0f m2, cobbles %.0f m2, shrubs off paving %d, ramparts %.0f m, highest %.1f m, houses painted %d' % (HILL.area, stone.area, out.sum(), total, high, n))

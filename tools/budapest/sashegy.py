"""Sas-hegy, called by monuments.py: a window of the ground in a 1.25 m mesh with its own 25 cm picture, as at Kissvábhegy (kissvab.py).
From the map (osm/sh.q, sh2.q -> sh.json, sh2.json): bare rock, dry grassland, woods, scrub, paths, boards, view points, masts, the covered
reservoir, the visitor centre, Ugató-szikla. The rock ribs are only roughly placed (RIBS), their shapes, all equipment and flowers are stylised.
Writes data/sas.json, sas_h.bin (heights), sas_rock_*.bin (rocks), sas.png (ground picture)."""
import json, math
import numpy as np, shapely
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import polygonize
from shapely.strtree import STRtree
from PIL import Image, ImageDraw, ImageFilter
from kissvab import smooth, noise, boulder
SUB, PX = 10, .25
WANT = (-3215., 1560., -2495., 1845.)          # x0, z0, x1, z1, widened to whole grid cells
# ribs of white dolomite: line, half width m, rise of the ground m, size of the blocks m
RIBS = [([(-2846, 1680), (-2839, 1692), (-2832, 1704), (-2825, 1714), (-2814, 1729)], 3.4, 1.7, 1.15), ([(-2923, 1717), (-2906, 1720), (-2889, 1728)], 3.6, 1.3, 1.),
        ([(-2645, 1636), (-2647, 1648), (-2644, 1660)], 4., 1.2, 1.), ([(-2646, 1702), (-2641, 1713), (-2624, 1720)], 3., 1.3, 1.05), ([(-2616, 1741), (-2606, 1748), (-2596, 1744)], 3.5, 1.2, 1.),
        ([(-2612, 1680), (-2605, 1689), (-2600, 1696)], 4., 1.1, 1.), ([(-2574, 1726), (-2563, 1733), (-2566, 1742)], 4., 1.6, 1.25), ([(-2549, 1780), (-2543, 1771), (-2537, 1761)], 3.6, 1.8, 1.3),
        ([(-2546, 1796), (-2534, 1792), (-2521, 1787)], 4., 1.7, 1.25), ([(-2700, 1791), (-2682, 1785), (-2662, 1784), (-2646, 1787), (-2627, 1797)], 2.8, 1.2, .95), ([(-2715, 1800), (-2706, 1812), (-2702, 1824)], 4., 1., 1.)]
WOOD, DARKWOOD, IRON, CONCRETE, WHITE = (.44, .31, .19), (.30, .21, .13), (.12, .14, .13), (.56, .56, .55), (.84, .84, .82)
CENTRE = 116915979; TANK = 561114942


def build(g):
    SRC, OUT, proj, m, hgt, roads, G, rec = (g[k] for k in ('SRC', 'OUT', 'proj', 'meta', 'hgt', 'roads', 'G', 'rec'))
    beam, lathe, quad, tri, solid, Wall, FINE = (g[k] for k in ('beam', 'lathe', 'quad', 'tri', 'solid', 'Wall', 'FINE')); dice = np.random.default_rng(23); C, NX = m['cell'], int(m['nx']); ways, dots = [], []
    for e in json.load(open(SRC/'sh.json'))['elements']:
        t = e.get('tags') or {}
        if e.get('geometry'): ways.append((e['id'], t, np.array([proj(a['lat'], a['lon']) for a in e['geometry'] if a])))
        elif 'lat' in e: dots.append((e['id'], t, np.array(proj(e['lat'], e['lon']))))
    R = {e['id']: e for e in json.load(open(SRC/'sh2.json'))['elements']}
    def area(i):
        ring = lambda role: shapely.union_all(list(polygonize(shapely.union_all([LineString([proj(p['lat'], p['lon']) for p in q['geometry'] if p]) for q in R[i]['members'] if (q.get('role') or 'outer') == role and q.get('geometry')]))))
        return ring('outer').difference(ring('inner'))
    bare, heath, woods = area(8019020), area(8019025), shapely.union_all([area(i) for i in (8019021, 8019023, 8019024)])
    # ------------------------------------------------------------ the fine height field
    i0, j0 = int((WANT[0]-m['x0'])//C), int((WANT[1]-m['z0'])//C); i1, j1 = int((WANT[2]-m['x0'])//C)+1, int((WANT[3]-m['z0'])//C)+1; h_ = np.asarray(hgt, float).reshape(-1, NX)
    X0, Z0, X1, Z1, c = m['x0']+i0*C, m['z0']+j0*C, m['x0']+i1*C, m['z0']+j1*C, C/SUB; nx, nz = (i1-i0)*SUB+1, (j1-j0)*SUB+1; gx, gz = np.meshgrid(X0+np.arange(nx)*c, Z0+np.arange(nz)*c)
    def lookup(H, ox, oz, cell, x, z):
        u = np.clip((np.asarray(x, float)-ox)/cell, 0, H.shape[1]-1.001); v = np.clip((np.asarray(z, float)-oz)/cell, 0, H.shape[0]-1.001); i, j = u.astype(int), v.astype(int); u, v = u-i, v-j
        a, b, p, q = H[j, i], H[j, i+1], H[j+1, i], H[j+1, i+1]; return np.where(u+v <= 1, a+(b-a)*u+(p-a)*v, q+(p-q)*(1-u)+(b-q)*(1-v))
    base = lambda x, z: lookup(h_, m['x0'], m['z0'], C, x, z); window = shapely.box(X0, Z0, X1, Z1); P = shapely.points(gx, gz)
    lines = [LineString(np.reshape(r['p'], (-1, 2))).buffer(r['w']/2+1) for r in roads if r['k'] != 'tram']; hard = shapely.union_all([G[i] for i in g['build_t'].query(window) if i < len(G)]+[l for l in lines if l.intersects(window)]); shapely.prepare(hard)
    fence = shapely.union_all([LineString(q) for _, t, q in ways if t.get('barrier') in ('fence', 'wall', 'hedge', 'retaining_wall') and len(q) > 1 and LineString(q).intersects(window)]); rim = np.minimum.reduce([gx-X0, X1-gx, gz-Z0, Z1-gz])
    loose = smooth((shapely.distance(hard, P)-2.5)/9)*smooth(rim/14)*smooth((shapely.distance(fence, P)-.6)/3)      # 0 at houses, streets, fences and the edge of the window: there the ground stays as it is
    paths = []; PAVED = ('asphalt', 'paving_stones', 'concrete')
    for i, t, q in ways:
        if t.get('highway') in ('path', 'footway') and t.get('footway') not in ('sidewalk', 'crossing') and len(q) > 1 and LineString(q).intersects(window): paths.append((LineString(q), float(t.get('width', 0)) or (1.7 if t['highway'] == 'footway' else 1.2), t.get('surface', 'ground'), t))
    way = shapely.union_all([l.buffer(w/2+.5) for l, w, _, _ in paths]); off = smooth(shapely.distance(way, P)/1.5); rocky = smooth(1-shapely.distance(bare, P)/14)
    D = (noise(gx/5.5, gz/5.5, 41)-.5)*.6+(noise(gx/1.9, gz/1.9, 42)-.5)*.22+rocky*((noise(gx/8+gz/14, gz/5, 43)-.5)*2.2+np.abs(noise(gx/3.1, gz/2.3, 44)-.5)*.9)
    for l, w, up, _ in RIBS: r = shapely.distance(LineString(l), P); D += up*smooth(1.25-r/(w*2.1))*(.65+.7*noise(gx/2.6, gz/2.6, 45))
    D = D*off-.08*(1-off); F = base(gx, gz)+D*loose
    tank = next(Polygon(q) for i, t, q in ways if i == TANK); k = smooth(1.3-shapely.distance(tank, P)/3.2); F = F*(1-k)+(float(base(tank.centroid.x, tank.centroid.y))+1.1)*k      # the reservoir lies under a flat mound
    for i, t, q in dots:      # a level place under boards, masts and look-outs
        if (t.get('information') == 'board' or t.get('tourism') == 'viewpoint' or t.get('man_made') == 'mast') and window.buffer(-12).contains(Point(q)): r = np.hypot(gx-q[0], gz-q[1]); k = smooth(1-(r-1.6)/3)*np.minimum(loose*3, 1); F += k*(float(lookup(F, X0, Z0, c, *q))-F)
    for t, q in ((t, q) for _, t, q in dots if t.get('natural') == 'peak' and window.contains(Point(q))):      # the rock itself, not the ground below it, reaches the mapped height
        r = np.hypot(gx-q[0], gz-q[1]); F -= np.minimum(loose*3, 1)*smooth((60-r)/45)*(F[r < 25].max()-(float(t['ele'])-97.))
    D = F-base(gx, gz); fine = lambda x, z: lookup(F, X0, Z0, c, x, z); inside = lambda x, z: (np.asarray(x) > X0+.1) & (np.asarray(x) < X1-.1) & (np.asarray(z) > Z0+.1) & (np.asarray(z) < Z1-.1)
    level = lambda x, z: float(fine(x, z)) if inside(x, z) else g['level'](x, z)
    F.astype(np.float32).tofile(OUT/'sas_h.bin'); (OUT/'sas.json').write_text(json.dumps(dict(x0=X0, z0=Z0, x1=X1, z1=Z1, nx=nx, nz=nz, cell=c)))
    # ------------------------------------------------------------ dolomite: broken blocks along the ribs, smaller ones over the bare slopes
    RV, RC, spots = [], [], []
    def block(x, z, r, sink=.35):
        if hard.distance(Point(x, z)) < r+.6 or way.distance(Point(x, z)) < r*.8 or fence.distance(Point(x, z)) < r: return
        n = len(RC); boulder(RV, RC, (x, z), level(x, z)-r*sink, r, dice); tone = dice.uniform(.94, 1.1); RC[n:] = [(a*1.06*tone, b*1.10*tone, d*1.20*tone, e) for a, b, d, e in RC[n:]]; spots.append((x, z, r))
    for l, w, up, size in RIBS:
        l = LineString(l); n = np.arange(0, l.length, .62*size)
        for s in n:
            p, q = l.interpolate(s), l.interpolate(min(s+.5, l.length)); d = np.array([q.x-p.x, q.y-p.y]); d /= max(np.hypot(*d), 1e-6); a = dice.normal(0, w*.42); end = smooth(min(s, l.length-s)/5+.35); block(p.x-d[1]*a, p.y+d[0]*a, size*dice.uniform(.55, 1.55)*end*(1.15-abs(a)/w*.45), .25)
        for _ in range(int(l.length*1.3)): p = l.interpolate(dice.uniform(0, l.length)); a = dice.normal(0, w*1.5, 2); block(p.x+a[0], p.y+a[1], dice.uniform(.16, .5))
    stony = bare.union(heath.intersection(shapely.box(-2905, 1786, -2490, 1850)))      # the southern rim is as rocky as the mapped bare rock
    a, b, e, f = stony.bounds; p = np.column_stack([dice.uniform(a, e, 30000), dice.uniform(b, f, 30000)]); near = smooth(1.2-shapely.distance(bare, shapely.points(p))/45); p = p[shapely.contains_xy(stony, *p.T) & (noise(p[:, 0]/7+p[:, 1]/19, p[:, 1]/6, 46) > .66-.10*near)][:1500]
    for x, z in p: block(x, z, .16+dice.exponential(.28))
    bark = next(q for i, t, q in dots if t.get('name') == 'Ugató-szikla')      # a crag beside the path, outside the window
    for k in range(26): a = dice.uniform(0, 6.3); r = 3.2*math.sqrt(dice.random()); x, z = bark+np.array([math.cos(a)*r*1.5, math.sin(a)*r]); hard.distance(Point(x, z)) > 2 and block(x, z, dice.uniform(.6, 1.5)*(1.25-r/5), .2)
    # ------------------------------------------------------------ the ground picture
    IW, IH = round((X1-X0)/PX), round((Z1-Z0)/PX); im = Image.open(OUT/'ground.png').convert('RGBA'); sx, sz = im.width/(m['x1']-m['x0']), im.height/(m['z1']-m['z0']); im = im.transform((IW, IH), Image.AFFINE, (PX*sx, 0, (X0-m['x0'])*sx, 0, PX*sz, (Z0-m['z0'])*sz), Image.BILINEAR)
    px, pz = np.meshgrid(X0+(np.arange(IW)+.5)*PX, Z0+(np.arange(IH)+.5)*PX); n1, n2, n3, n4 = noise(px/7, pz/7, 1), noise(px/1.7, pz/1.7, 2), noise(px/.5, pz/.5, 3), noise(px/23, pz/23, 4); A = np.asarray(im).astype(float).copy()
    def mask(geoms, blur=1.2, rough=0.):
        k = Image.new('L', (IW, IH), 0); d = ImageDraw.Draw(k)
        for q in geoms:
            for r in getattr(q, 'geoms', [q]):
                if r.geom_type == 'Polygon' and not r.is_empty: d.polygon([((x-X0)/PX, (z-Z0)/PX) for x, z in r.exterior.coords], fill=255); [d.polygon([((x-X0)/PX, (z-Z0)/PX) for x, z in h.coords], fill=0) for h in r.interiors]
        k = np.asarray(k.filter(ImageFilter.GaussianBlur(blur/PX))).astype(float)/255; return smooth((k+rough*(.55*n2+.45*n1-.5)-.32)/.36)
    def paint(k, col, alpha=None):
        for q in range(3): A[..., q] = A[..., q]*(1-k)+col[q]*k
        if alpha is not None: A[..., 3] = A[..., 3]*(1-k)+alpha*k
    scrub = shapely.union_all([Polygon(q).buffer(0) for _, t, q in ways if t.get('natural') == 'scrub' and len(q) > 3 and Polygon(q).intersects(window)]); dry = .4*n1+.3*n2+.3*n4
    paint(mask([woods], 2, .5), (74, 100, 52)); paint(mask([heath], 1.6, .7), (101+30*dry, 113+12*dry, 62+18*dry)); paint(mask([scrub], 1.6, .8), (92+14*n2, 108+12*n2, 58+8*n2))
    paint(mask([stony], 5, 1.3)*smooth((.40*n1+.60*n2-.42)/.24)*.72, (146+40*n3, 139+38*n3, 118+36*n3), 90); paint(mask([bare], 2.5, 1.2)*smooth((n2*.6+n1*.4-.36)/.24)*.75, (150+40*n3, 144+38*n3, 124+36*n3), 90)
    for l, w, _, _ in RIBS: paint(mask([LineString(l).buffer(w*1.15)], 2.4, 2.1)*.88, (164+40*n3, 158+38*n3, 139+36*n3), 90)
    look = {'gravel': (166, 158, 140), 'asphalt': (104, 103, 100), 'paving_stones': (150, 146, 138), 'concrete': (150, 146, 138)}
    for l, w, sf, t in paths: col = look.get(sf, (150, 139, 117) if t['highway'] == 'footway' else (142, 128, 102)); paint(mask([l.buffer(w/2+(.05 if sf in PAVED else .22))], .25 if sf in PAVED else .45, 0. if sf in PAVED else .5), [v*(.86+.28*n3) for v in col], 160)
    paint(mask([tank.buffer(-.5)], .8, .5), (138+20*n2, 122+16*n2, 86+12*n2))
    Image.fromarray(np.clip(__import__('bare').mark(A, OUT, X0, Z0, X1, Z1), 0, 255).astype(np.uint8), 'RGBA').save(OUT/'sas.png')
    # ------------------------------------------------------------ trees stand in the woods, a few on the dry grass, none on rock, paths or the mound
    b = next(i for i, q in enumerate(rec) if q['id'] == CENTRE); mid = np.array(G[b].centroid.coords[0]); keepout = [way.buffer(.6), tank.buffer(3), G[b].buffer(2.2), shapely.union_all([LineString(l).buffer(w*.9) for l, w, _, _ in RIBS]), shapely.union_all([Point(q).buffer(2.2) for i, t, q in dots if t.get('information') == 'board' or t.get('tourism') == 'viewpoint' or t.get('man_made') == 'mast'])]; open_ = heath.difference(woods).difference(scrub); moved = {}
    [shapely.prepare(q) for q in (open_, bare, *keepout)]; ST = STRtree([Point(x, z).buffer(r) for x, z, r in spots])
    for name, share, onrock in (('trees', .13, .03), ('shrubs', .50, .16)):
        v = np.fromfile(OUT/f'{name}.bin', np.float32).reshape(-1, 4); x, z = v[:, 0].astype(float), v[:, 2].astype(float); w = np.flatnonzero(inside(x, z)); q = shapely.points(x[w], z[w]); bad = shapely.contains(open_, q) & (dice.random(len(w)) > share); bad |= shapely.contains(bare, q) & (dice.random(len(w)) > onrock)
        for k in keepout: bad |= shapely.contains(k, q)
        bad[np.unique(ST.query(q, predicate='intersects')[0])] = True; moved[name] = int(bad.sum()); v = np.delete(v, w[bad], 0); x, z = v[:, 0].astype(float), v[:, 2].astype(float); w = np.flatnonzero(inside(x, z)); q = shapely.points(x[w], z[w])
        if name == 'trees': k = shapely.contains(heath, q) | shapely.contains(bare, q); v[w[k], 3] = np.minimum(v[w[k], 3], .62)      # low flowering ash and rowan on the thin soil
        v[w, 1] = fine(x[w], z[w])-(.05 if name == 'shrubs' else .1); have = STRtree(q); n = 9000 if name == 'trees' else 9000; p = np.column_stack([dice.uniform(X0+3, X1-3, n), dice.uniform(Z0+3, Z1-3, n)]); q = shapely.points(p); gap = 4.4 if name == 'trees' else 1.8      # fill the wood; loose bushes in the grass
        ok = ~shapely.dwithin(hard, q, 4 if name == 'trees' else 2) & (shapely.contains(woods.difference(heath), q) if name == 'trees' else (shapely.contains(scrub, q) | (shapely.contains(open_, q) & (noise(p[:, 0]/16, p[:, 1]/16, 47) > .60) & (dice.random(n) < .22)))); ok[have.query(q, predicate='dwithin', distance=gap)[0]] = False; ok[np.unique(ST.query(q, predicate='intersects')[0])] = False
        for k in keepout: ok &= ~shapely.contains(k, q)
        cell, new = set(), []
        for a, e in p[ok]:
            k = (int(a//gap), int(e//gap))
            if any((k[0]+i, k[1]+j) in cell for i in (0, 1, -1) for j in (0, 1, -1)): continue
            cell.add(k); new.append((a, float(fine(a, e))-.08, e, dice.uniform(.5, .9) if name == 'trees' else dice.uniform(.45, 1.1)))
        moved['new '+name] = len(new); np.concatenate([v, np.asarray(new, np.float32).reshape(-1, 4)]).tofile(OUT/f'{name}.bin')
    I = g['inst']; w = inside(I[:, 1], I[:, 3]) & ~np.isin(I[:, 0], list(g['ROOFK'].values())); I[w, 2] += (fine(I[w, 1], I[w, 3])-base(I[w, 1], I[w, 3])).astype(np.float32)
    # ------------------------------------------------------------ boards, look-outs, masts, reservoir
    def face(x, z, w, yaw): o = np.array([math.sin(yaw), math.cos(yaw)]); d = np.array([o[1], -o[0]]); return Wall(np.array([x, z])-d*w/2, d, o, w, level(x, z))
    def toward(x, z): l = min(paths, key=lambda a: a[0].distance(Point(x, z)))[0]; a = l.interpolate(l.project(Point(x, z))); return math.atan2(a.x-x, a.y-z) if math.hypot(a.x-x, a.y-z) > .3 else 0.
    zone = shapely.box(-3500, 1560, -2480, 2200); street = shapely.union_all([l for l in lines if l.intersects(zone)]); boards = views = masts = 0
    for i, t, q in dots:
        x, z = map(float, q)
        if t.get('information') == 'board' and t.get('board_type') != 'public_transport' and inside(x, z):      # the others are drawn by details.py
            if way.distance(Point(x, z)) < .6: a = toward(x, z); x, z = x+1.5*math.cos(a), z-1.5*math.sin(a)
            boards += 1; f = face(x, z, 1.3, toward(x, z)); f.box(.05, .15, -.3, 2.05, -.05, .05, DARKWOOD, True); f.box(1.15, 1.25, -.3, 2.05, -.05, .05, DARKWOOD, True); f.box(.1, 1.2, .85, 1.75, -.02, .03, (.80, .84, .74), True); f.box(.16, .62, .92, 1.42, .03, .04, (.36, .52, .30)); f.box(.68, 1.12, .92, 1.42, .03, .04, (.62, .72, .78)); f.box(-.12, 1.42, 2.02, 2.1, -.28, .28, DARKWOOD, True); f.text('Budai Sas-hegy', .65, 1.60, 1.05, 1.05*48/256, .045, 1)
        elif t.get('tourism') == 'viewpoint' and inside(x, z):      # a wooden rail above the drop, a bench behind it
            views += 1; e = [(float(level(x+math.cos(a)*9, z+math.sin(a)*9)), a) for a in np.arange(24)*math.pi/12]; a = min(e)[1]; o = np.array([math.cos(a), math.sin(a)]); d = np.array([-o[1], o[0]]); p = [np.array([x, z])+o*(2.1-.25*abs(u))+d*u*1.7 for u in (-2, -1, 0, 1, 2)]; y = [level(*v) for v in p]
            for v, h in zip(p, y): beam((v[0], h-.3, v[1]), (v[0], h+1.05, v[1]), .11, .11, DARKWOOD, (1, 0, 0))
            for (v, h), (v2, h2) in zip(zip(p, y), list(zip(p, y))[1:]): [beam((v[0], h+k, v[1]), (v2[0], h2+k, v2[1]), .09, .07, WOOD) for k in (1.02, .55)]
            f = face(x-o[0]*.4+d[0]*1.9, z-o[1]*.4+d[1]*1.9, 1.6, math.atan2(o[0], o[1])); [f.box(u, u+.1, -.2, .42, -.18, .18, DARKWOOD, True) for u in (.15, 1.35)]; f.box(0, 1.6, .42, .48, -.2, .2, WOOD, True); quad(f.at(0, .485, -.2), f.at(1.6, .485, -.2), f.at(1.6, .485, .2), f.at(0, .485, .2), WOOD)
        elif t.get('man_made') == 'mast' and inside(x, z):      # a guyed lattice mast; one of them is mapped as 24 m
            h = float(t.get('height') or 14); masts += 1; y = level(x, z); hw = .28; red, wt = (.62, .12, .09), WHITE; leg = [(x+math.cos(a)*hw, z+math.sin(a)*hw) for a in (0, 2.0944, 4.1888)]; n = int(h/1.5); lathe(x, z, y-.3, [(.8, 0), (.8, .5), (0, .5)], CONCRETE, 8)
            for k in range(n):
                y0, y1 = y+h*k/n, y+h*(k+1)/n; col = red if (k*7//n) % 2 == 0 else wt
                for a, b_ in zip(leg, leg[1:]+leg[:1]): beam((a[0], y0, a[1]), (a[0], y1, a[1]), .07, .07, col, (1, 0, 0)); beam((a[0], y0, a[1]), (b_[0], y1, b_[1]), .035, .035, col); beam((a[0], y1, a[1]), (b_[0], y1, b_[1]), .035, .035, col)
            beam((x, y+h, z), (x, y+h+2.2, z), .05, .05, WHITE, (1, 0, 0)); [beam((x+.35, y+h*k, z), (x+.35, y+h*k+1.1, z), .22, .12, WHITE, (1, 0, 0)) for k in (.82, .92)]
            for a in (.5, .5+2.0944, .5+4.1888): r = h*.38; ex, ez = x+math.cos(a)*r, z+math.sin(a)*r; [beam((x, y+h*k, z), (ex, level(ex, ez), ez), .02, .02, IRON) for k in (.55, .95)]; lathe(ex, ez, level(ex, ez)-.2, [(.25, 0), (.25, .4), (0, .4)], CONCRETE, 6)
            solid([(x+a, z+e) for a, e in ((-.9, -.9), (.9, -.9), (.9, .9), (-.9, .9))])
    cx, cz = tank.centroid.x, tank.centroid.y; q = np.array(tank.minimum_rotated_rectangle.exterior.coords)[:4]
    for u, v in ((.3, .25), (.7, .25), (.3, .5), (.7, .5), (.3, .75), (.7, .75)): x, z = (q[0]*(1-u)+q[1]*u)*(1-v)+(q[3]*(1-u)+q[2]*u)*v; lathe(x, z, level(x, z)-.1, [(.11, 0), (.11, .75), (.24, .78), (.24, .9), (0, .98)], WHITE, 8)      # air vents of the reservoir
    f = face(cx, cz, 2.2, 0.); f.box(0, 2.2, -.3, .7, -1.1, 1.1, CONCRETE, True); quad(f.at(-.05, .72, -1.15), f.at(2.25, .72, -1.15), f.at(2.25, .72, 1.15), f.at(-.05, .72, 1.15), (.46, .47, .46)); f.box(.6, 1.6, .7, .8, -.5, .5, IRON, True)
    # ------------------------------------------------------------ the round visitor centre
    B = rec[b]; g['note'](b); g['roof_things'](b, g['ROOFK'], None); ring = np.array(G[b].exterior.coords)[:-1]; R0 = float(np.hypot(*(ring-mid).T).mean()); gl = [level(*(mid+(p-mid)*1.08)) for p in ring]; g['raise_to'](b, round(max(gl)-B['y']+3.3, 2)); g['steepen'](b, .4); B['e'] = [[2]*len(e) for e in B['e']]; B['pe'] = B['e'][0]; B['c'] = [.52, .42, .31]; B['s'] = 1; top = B['y']+B['h']; x, z = map(float, mid)
    n = 36; door = toward(x, z); aim = math.pi/2-door
    for k in range(n*3):      # upright larch boards
        a = 2*math.pi*k/(n*3); o = np.array([math.cos(a), math.sin(a)]); d = np.array([-o[1], o[0]]); p = mid+o*(R0+.02); w_ = Wall(p-d*.15, d, o, .3, top); low = min(level(*(p+o*.3))-top, -.5)-.2; w_.box(.02, .28, low, -.12, 0, .05, tuple(v*dice.uniform(.86, 1.1) for v in (.50, .37, .24)), True)
    for k in range(n):
        a = 2*math.pi*(k+.5)/n; o = np.array([math.cos(a), math.sin(a)]); d = np.array([-o[1], o[0]]); p = mid+o*R0; w_ = Wall(p-d*.5, d, o, 1., top); gy = level(*(p+o*.4))-top; s = abs(math.remainder(a-aim, 2*math.pi))
        if s < .10: w_.box(-.1, 1.1, gy, -.55, .04, .12, (.20, .16, .13)); quad(w_.at(0, gy+.05, .14), w_.at(1, gy+.05, .14), w_.at(1, -.65, .14), w_.at(0, -.65, .14), (.05, .115, .125)); w_.box(-.5, 1.5, -.55, -.42, 0, 1.3, (.50, .51, .52), True); w_.box(-.2, 1.2, gy-.3, gy+.03, 0, 1.2, (.62, .61, .58), True)
        elif k % 3 != 1 and -2.3 > gy: w_.box(-.02, 1.02, -2.35, -.62, .04, .09, (.20, .16, .13)); quad(w_.at(.05, -2.28, .11), w_.at(.95, -2.28, .11), w_.at(.95, -.69, .11), w_.at(.05, -.69, .11), (.05, .115, .125))
    lathe(x, z, top, [(R0+.75, -.22), (R0+.8, 0), (R0+.8, .10), (1.6, .95)], (.52, .53, .54), 36); lathe(x, z, top, [(R0, -.2), (R0+.75, -.22)], (.40, .29, .19), 36); lathe(x, z, top, [(1.55, .9), (1.55, 1.35), (0, 1.75)], (.05, .115, .125), 12)
    # ------------------------------------------------------------ flowers and tufts on the dry grass, drawn only nearby
    FINE[0] = True; clear = open_.intersection(window).difference(way.buffer(.4)).difference(hard.buffer(1)); shapely.prepare(clear); a, b_, e, f = clear.bounds; p = np.column_stack([dice.uniform(a, e, 120000), dice.uniform(b_, f, 120000)]); p = p[shapely.contains_xy(clear, *p.T) & (noise(p[:, 0]/6, p[:, 1]/6, 51) > .60)][:11000]; kind = (noise(p[:, 0]/14, p[:, 1]/14, 53)*4).astype(int)
    for (x, z), y, k in zip(p, fine(*p.T), kind):
        col = [(.86, .74, .12), (.50, .28, .62), (.84, .83, .74), (.78, .70, .46)][k]; r = dice.uniform(.03, .058); y = float(y)+dice.uniform(.12, .28); e = dice.uniform(0, 1.5)
        for a in (e, e+2.09, e+4.19): tri((x, y, z), (x+math.cos(a-.5)*r, y+.012, z+math.sin(a-.5)*r), (x+math.cos(a+.5)*r, y+.012, z+math.sin(a+.5)*r), col)
        tri((x-.004, y-.26, z), (x+.004, y-.26, z), (x, y, z), (.24, .36, .12))
    FINE[0] = False
    # ------------------------------------------------------------ a few visitors on the paths
    tr = json.load(open(OUT/'traffic.json')); shut = shapely.union_all([Polygon(q).buffer(.6) for q in g['BLOCK'] if window.contains(Point(q[0]))]+[G[i] for i in g['build_t'].query(window) if i < len(G)]); walks = 0
    for l, w, sf, t in paths:
        if l.length < 14 or not window.contains(l) or l.distance(shut) < .3: continue
        q = [l.interpolate(s).coords[0] for s in np.linspace(0, l.length, max(int(l.length/3), 2)+1)]; y = [float(fine(*a))+.02 for a in q]
        if max(abs(b-a) for a, b in zip(y, y[1:])) > 2.2: continue
        tr['walks'].append(dict(p=[round(float(v), 2) for a, b in zip(q, y) for v in (a[0], b, a[1])], k=0)); walks += 1
    json.dump(tr, open(OUT/'traffic.json', 'w'), separators=(',', ':')); np.asarray(RV, np.float32).tofile(OUT/'sas_rock_v.bin'); np.asarray(RC, np.float32).tofile(OUT/'sas_rock_c.bin')
    print('sashegy: window %.0f x %.0f m, %d points, ground changed %.1f to +%.1f m, blocks %d (tris %d), boards %d, look-outs %d, masts %d, flowers %d, walks %d, visitor centre %.1f m high,' % (X1-X0, Z1-Z0, nx*nz, D.min(), D.max(), len(spots), len(RV)//3, boards, views, masts, len(p), walks, B['h']), 'cleared', moved)

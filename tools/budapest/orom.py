"""Ördög-orom with its quarry wall, and small things on Orbán-hegy and Márton-hegy. Called by monuments.py; the houses are dressed by villas.py.
From the map (osm/om.q -> om.json; outlines in sz2.json): quarry, cliff lines, grass, paths, steps, boards, look-outs, picnic places, bunker doors, survey marks,
playgrounds, names of public buildings. The big shape of the ridge is in altitude.json; here the slope is steepened along the mapped cliff lines.
Invented: shape of every rock, bunker fronts, rails, equipment of the playgrounds.
Writes data/orom.json, orom_h.bin (heights, 1.25 m), orom_rock_*.bin, orom.png (ground picture, 30 cm)."""
import json, math
import numpy as np, shapely
from shapely.geometry import Point, LineString, Polygon
from shapely.strtree import STRtree
from PIL import Image, ImageDraw, ImageFilter
from kissvab import smooth, noise, boulder
SUB, PX = 10, .30
WANT = (-5500., 1625., -4815., 1850.)
CLIFFS = (377469737, 436156322, 377469741, 541588943, 541588944, 436156319, 436156320)
WOODS = [[(-5500, 1712), (-5445, 1716), (-5400, 1700), (-5330, 1712), (-5240, 1702), (-5090, 1703), (-5062, 1712), (-5030, 1722), (-5012, 1735), (-5040, 1765), (-5125, 1772), (-5160, 1775), (-5215, 1775), (-5245, 1800), (-5235, 1850), (-5500, 1850)], [(-5430, 1625), (-5400, 1655), (-5335, 1690), (-5400, 1696), (-5425, 1680), (-5470, 1650), (-5500, 1650), (-5500, 1625)], [(-5060, 1625), (-5050, 1700), (-4985, 1720), (-4975, 1745), (-4915, 1765), (-4895, 1730), (-4870, 1712), (-4870, 1625)]]      # drawn by eye after the aerial photo
PULPIT = (-5084., 1726.)      # Ördög-szószék, the Devil's pulpit
WOOD, DARKWOOD, IRON, CONCRETE, STONE, WHITE = (.44, .31, .19), (.30, .21, .13), (.12, .14, .13), (.56, .56, .55), (.70, .67, .59), (.84, .84, .82)


def build(g):
    import villas
    SRC, OUT, proj, m, hgt, roads, G, rec = (g[k] for k in ('SRC', 'OUT', 'proj', 'meta', 'hgt', 'roads', 'G', 'rec')); beam, lathe, ball, quad, tri, Wall, FINE = (g[k] for k in ('beam', 'lathe', 'ball', 'quad', 'tri', 'Wall', 'FINE')); dice = np.random.default_rng(47); C, NX = m['cell'], int(m['nx']); ways, dots, made = {}, [], {}
    count = lambda k, n=1: made.__setitem__(k, made.get(k, 0)+n)
    for e in json.load(open(SRC/'om.json'))['elements']:
        t = e.get('tags') or {}
        if e.get('geometry'): ways[e['id']] = (t, np.array([proj(a['lat'], a['lon']) for a in e['geometry'] if a]))
        elif 'lat' in e: dots.append((e['id'], t, np.array(proj(e['lat'], e['lon']))))
    quarry = villas.quarter(SRC, proj, 'sz2.json', 6544275); cliffs = [LineString(ways[i][1]) for i in CLIFFS]; face_ = shapely.union_all(cliffs)
    # ------------------------------------------------------------ the fine height field
    i0, j0 = int((WANT[0]-m['x0'])//C), int((WANT[1]-m['z0'])//C); i1, j1 = int((WANT[2]-m['x0'])//C)+1, int((WANT[3]-m['z0'])//C)+1; h_ = np.asarray(hgt, float).reshape(-1, NX)
    X0, Z0, X1, Z1, c = m['x0']+i0*C, m['z0']+j0*C, m['x0']+i1*C, m['z0']+j1*C, C/SUB; nx, nz = (i1-i0)*SUB+1, (j1-j0)*SUB+1; gx, gz = np.meshgrid(X0+np.arange(nx)*c, Z0+np.arange(nz)*c)
    def lookup(H, ox, oz, cell, x, z):
        u = np.clip((np.asarray(x, float)-ox)/cell, 0, H.shape[1]-1.001); v = np.clip((np.asarray(z, float)-oz)/cell, 0, H.shape[0]-1.001); i, j = u.astype(int), v.astype(int); u, v = u-i, v-j
        a, b, p, q = H[j, i], H[j, i+1], H[j+1, i], H[j+1, i+1]; return np.where(u+v <= 1, a+(b-a)*u+(p-a)*v, q+(p-q)*(1-u)+(b-q)*(1-v))
    base = lambda x, z: lookup(h_, m['x0'], m['z0'], C, x, z); window = shapely.box(X0, Z0, X1, Z1); P = shapely.points(gx, gz)
    lines = [LineString(np.reshape(r['p'], (-1, 2))).buffer(r['w']/2+1) for r in roads if r['k'] != 'tram']; street = STRtree(lines); hard = shapely.union_all([G[i] for i in g['build_t'].query(window) if i < len(G)]+[lines[i] for i in street.query(window)]); shapely.prepare(hard)
    fence = shapely.union_all([LineString(q) for t, q in ways.values() if t.get('barrier') in ('fence', 'wall', 'hedge', 'retaining_wall') and len(q) > 1 and LineString(q).intersects(window)]); rim = np.minimum.reduce([gx-X0, X1-gx, gz-Z0, Z1-gz])
    loose = smooth((shapely.distance(hard, P)-2.5)/9)*smooth(rim/14)*smooth((shapely.distance(fence, P)-.6)/3)      # 0 at houses, streets, fences and the edge
    paths = [(LineString(q), 1.6 if t['highway'] == 'track' else 1.1, t) for t, q in ways.values() if t.get('highway') in ('path', 'footway', 'steps', 'track') and t.get('footway') not in ('sidewalk', 'crossing') and len(q) > 1 and LineString(q).intersects(window)]; way = shapely.union_all([l.buffer(w/2+.4) for l, w, _ in paths]); off = smooth(shapely.distance(way, P)/1.5)
    F = base(gx, gz); near = shapely.distance(face_, P)
    for l in cliffs:      # squeeze the rise of the slope into a narrow band at the line, the same height above and below as before
        d = shapely.distance(l, P); k = np.nonzero(d < 26); q = shapely.line_interpolate_point(l, shapely.line_locate_point(l, P[k])); qx, qz = shapely.get_x(q), shapely.get_y(q); s = 9.; ax, az = (base(qx+s, qz)-base(qx-s, qz))/(2*s), (base(qx, qz+s)-base(qx, qz-s))/(2*s); up = np.hypot(ax, az); rise = up*2*15.; h0 = base(qx, qz)
        t = ((gx[k]-qx)*ax+(gz[k]-qz)*az)/np.maximum(up, .01)/30.
        t = t+(noise(qx/13, qz/13, 65)-.5)*.42+(noise(gx[k]/4.5, gz[k]/4.5, 66)-.5)*.16; wide = .20+.42*noise(qx/21, qz/21, 67); v = smooth(t/wide+.5)      # buttresses and gullies, here steeper, there broken down
        n = np.maximum(rise/4.2, 1); led = v*n+.35*noise(gx[k]/8, gz[k]/8, 68); led = (np.floor(led)+smooth((led%1)/.62))/n; v = np.clip(np.where(v > .02, .45*v+.55*np.clip(led, 0, 1), v), 0, 1)      # ledges
        new = h0+rise*(v*.80-.40+np.clip(t, -.5, .5)*.20); w = smooth((26-d[k])/14)*smooth((up-.28)/.2); F[k] += w*(new-F[k])*np.minimum(loose[k]*1.6, 1)
    bare = smooth(1-shapely.distance(quarry, P)/8)*smooth(1-near/22); D = (noise(gx/5.5, gz/5.5, 61)-.5)*.7+(noise(gx/1.9, gz/1.9, 62)-.5)*.25+smooth(1-near/9)*((noise(gx/6, gz/5, 63)-.5)*2.6+np.abs(noise(gx/2.6, gz/2.3, 64)-.5)*1.3)
    F += (D*off-.06*(1-off))*loose
    r = np.hypot(gx-PULPIT[0], gz-PULPIT[1]); F += smooth((6.5-r)/4.5)*2.2*loose*(near < 14)
    for i, t, q in dots:      # level places
        if (t.get('information') in ('board', 'map') or t.get('tourism') in ('viewpoint', 'picnic_site')) and window.buffer(-12).contains(Point(q)): r = np.hypot(gx-q[0], gz-q[1]); k = smooth(1-(r-1.6)/3)*np.minimum(loose*3, 1); F += k*(float(lookup(F, X0, Z0, c, *q))-F)
    F -= np.minimum(loose*3, 1)*np.maximum(F-(312.2-97), 0)      # nothing is higher than the mapped top
    fine = lambda x, z: lookup(F, X0, Z0, c, x, z); inside = lambda x, z: (np.asarray(x) > X0+.1) & (np.asarray(x) < X1-.1) & (np.asarray(z) > Z0+.1) & (np.asarray(z) < Z1-.1); level = lambda x, z: float(fine(x, z)) if inside(x, z) else g['level'](x, z)
    steep = np.hypot(*np.gradient(F, c)); F.astype(np.float32).tofile(OUT/'orom_h.bin'); (OUT/'orom.json').write_text(json.dumps(dict(x0=X0, z0=Z0, x1=X1, z1=Z1, nx=nx, nz=nz, cell=c)))
    slope = lambda x, z: lookup(steep, X0, Z0, c, x, z)
    # ------------------------------------------------------------ rock: ledges on the wall, fallen blocks below it, the pulpit
    RV, RC, spots = [], [], []
    def block(x, z, r, sink=.35, y=None):
        if hard.distance(Point(x, z)) < r+.8 or way.distance(Point(x, z)) < r*.8 or fence.distance(Point(x, z)) < r or not inside(x, z): return
        n = len(RC); boulder(RV, RC, (x, z), (level(x, z) if y is None else y)-r*sink, r, dice); tone = dice.uniform(.92, 1.1); RC[n:] = [(a*1.05*tone, b*1.06*tone, d*1.10*tone, e) for a, b, d, e in RC[n:]]; spots.append((x, z, r))
    for l in cliffs:
        big = l.length > 150
        for s in np.arange(0, l.length, .8 if big else 1.3):
            p = l.interpolate(s+dice.uniform(-.5, .5)); a = dice.normal(0, 3.4 if big else 2.2, 2); q = p.x+a[0], p.y+a[1]
            if slope(*q) > .55 and inside(*q): block(*q, dice.uniform(.5, 1.7 if big else 1.1), .55)
        for _ in range(int(l.length*(1.2 if big else .5))):      # below the wall
            p = l.interpolate(dice.uniform(0, l.length)); e = 2.; dn = -np.array([base(p.x+e, p.y)-base(p.x-e, p.y), base(p.x, p.y+e)-base(p.x, p.y-e)]); dn /= max(np.hypot(*dn), 1e-6); a = dice.uniform(5, 15); o = dice.normal(0, 2, 2); block(p.x+dn[0]*a+o[0], p.y+dn[1]*a+o[1], .18+dice.exponential(.32), .3)
    y = level(*PULPIT)
    for k in range(34): v = (k/34)**1.3; a = dice.uniform(0, 6.3); r = (2.5-1.7*v)*math.sqrt(dice.random()); block(PULPIT[0]+math.cos(a)*r, PULPIT[1]+math.sin(a)*r, dice.uniform(.9, 1.5)*(1.1-.35*v), .3, y+v*3.2)
    scree = Polygon(ways[377469740][1]).buffer(0); a, b, e, f = scree.bounds; [block(x, z, .14+dice.exponential(.17), .3) for x, z in np.column_stack([dice.uniform(a, e, 2600), dice.uniform(b, f, 2600)]) if scree.contains(Point(x, z))]
    np.asarray(RV, np.float32).tofile(OUT/'orom_rock_v.bin'); np.asarray(RC, np.float32).tofile(OUT/'orom_rock_c.bin'); count('rocks', len(spots))
    # ------------------------------------------------------------ the ground picture
    IW, IH = round((X1-X0)/PX), round((Z1-Z0)/PX); ex, ez = (X1-X0)/IW, (Z1-Z0)/IH; im = Image.open(OUT/'ground.png').convert('RGBA'); sx, sz = im.width/(m['x1']-m['x0']), im.height/(m['z1']-m['z0']); A = np.asarray(im.transform((IW, IH), Image.AFFINE, (ex*sx, 0, (X0-m['x0'])*sx, 0, ez*sz, (Z0-m['z0'])*sz), Image.BILINEAR)).astype(float).copy()
    px, pz = np.meshgrid(X0+(np.arange(IW)+.5)*ex, Z0+(np.arange(IH)+.5)*ez); n1, n2, n3 = (noise(px/s, pz/s, k) for s, k in ((7, 1), (1.7, 2), (.5, 3)))
    def mask(geoms, blur=1.2, rough=0.):
        k = Image.new('L', (IW, IH), 0); d = ImageDraw.Draw(k)
        for q in geoms:
            for r in getattr(q, 'geoms', [q]):
                if r.geom_type == 'Polygon' and not r.is_empty: d.polygon([((x-X0)/ex, (z-Z0)/ez) for x, z in r.exterior.coords], fill=255); [d.polygon([((x-X0)/ex, (z-Z0)/ez) for x, z in h.coords], fill=0) for h in r.interiors]
        return smooth((np.asarray(k.filter(ImageFilter.GaussianBlur(blur/PX))).astype(float)/255+rough*(.55*n2+.45*n1-.5)-.32)/.36)
    def paint(k, col, alpha=None):
        for q in range(3): A[..., q] = A[..., q]*(1-k)+col[q]*k
        if alpha is not None: A[..., 3] = A[..., 3]*(1-k)+alpha*k
    grass = shapely.union_all([Polygon(q).buffer(0) for t, q in ways.values() if t.get('natural') == 'grassland' and len(q) > 3 and Polygon(q).intersects(window)]); dry = .5*n1+.5*n2; woods = shapely.union_all([Polygon(q) for q in WOODS]).difference(grass.buffer(1)).difference(Polygon(ways[439890159][1]).buffer(0)).intersection(window.buffer(-3)); wall = np.asarray(Image.fromarray(smooth((steep-.62)/.45).astype(np.float32)).resize((IW, IH), Image.BILINEAR)).astype(float); pale = (150+44*n3, 142+42*n3, 120+38*n3)
    paint(mask([quarry], 3, .8)*.55, (112+24*dry, 112+14*dry, 78+16*dry)); paint(mask([woods], 4, .6)*.9, (74+10*n2, 98+10*n2, 50+8*n2)); paint(mask([grass], 1.6, .7), (112+30*dry, 116+12*dry, 66+18*dry)); paint(wall*smooth((n2*.5+n1*.5-.20)/.3)*.92, pale, 90); paint(mask([scree], 1.5, 1.)*.85, pale, 90); paint(mask([Point(q).buffer(4) for i, t, q in dots if t.get('tourism') == 'viewpoint'], 1., 1.)*.7, pale, 90)
    for l, w, t in paths: paint(mask([l.buffer(w/2+.2)], .45, .5), [v*(.86+.28*n3) for v in ((120, 98, 72) if t.get('surface') in ('dirt', 'ground', 'wood') else (146, 132, 106))], 160)
    Image.fromarray(np.clip(__import__('bare').mark(A, OUT, X0, Z0, X1, Z1), 0, 255).astype(np.uint8), 'RGBA').save(OUT/'orom.png')
    # ------------------------------------------------------------ trees and bushes follow the new ground, and leave the rock, grass and paths
    keep = shapely.union_all([way.buffer(.5)]+[Point(q).buffer(4.5) for i, t, q in dots if t.get('tourism') in ('viewpoint', 'picnic_site') or t.get('information') in ('board', 'map') or t.get('military') == 'bunker']+[Point(PULPIT).buffer(5)]); shapely.prepare(keep); shapely.prepare(grass); ST = STRtree([Point(x, z).buffer(r*.8) for x, z, r in spots])
    for name in ('trees', 'shrubs'):
        v = np.fromfile(OUT/f'{name}.bin', np.float32).reshape(-1, 4); x, z = v[:, 0].astype(float), v[:, 2].astype(float); w = np.flatnonzero(inside(x, z)); q = shapely.points(x[w], z[w]); bad = shapely.contains(keep, q) | (shapely.contains(grass, q) & (dice.random(len(w)) < .9)) | (slope(x[w], z[w]) > (.95 if name == 'trees' else 1.3)); bad[np.unique(ST.query(q, predicate='intersects')[0])] = True; count(name+' cleared', int(bad.sum()))
        v = np.delete(v, w[bad], 0); x, z = v[:, 0].astype(float), v[:, 2].astype(float); w = np.flatnonzero(inside(x, z)); v[w, 1] = fine(x[w], z[w])-(.05 if name == 'shrubs' else .1)
        if name == 'trees': k = shapely.distance(face_, shapely.points(x[w], z[w])) < 14; v[w[k], 3] = np.minimum(v[w[k], 3], .6)      # low oaks on the rock
        # the wood itself: the map has none here, so the city had only scattered trees
        have = STRtree(shapely.points(v[w, 0].astype(float), v[w, 2].astype(float))); gap = 4.8 if name == 'trees' else 3.2; a, b, e, f = woods.bounds; p = np.column_stack([dice.uniform(a, e, 14000), dice.uniform(b, f, 14000)]); q = shapely.points(p)
        ok = shapely.contains(woods, q) & ~shapely.dwithin(hard, q, 4 if name == 'trees' else 2) & ~shapely.contains(keep, q) & (slope(*p.T) < (.8 if name == 'trees' else 1.2)); ok[have.query(q, predicate='dwithin', distance=gap)[0]] = False; ok[np.unique(ST.query(q, predicate='intersects')[0])] = False; cell, new = set(), []
        for a, e in p[ok]:
            k = (int(a//gap), int(e//gap))
            if any((k[0]+i, k[1]+j) in cell for i in (0, 1, -1) for j in (0, 1, -1)): continue
            cell.add(k); low = face_.distance(Point(a, e)) < 14; new.append((a, float(fine(a, e))-.08, e, (dice.uniform(.42, .62) if low else dice.uniform(.6, 1.)) if name == 'trees' else dice.uniform(.5, 1.1)))
        count('new '+name, len(new)); np.concatenate([v, np.asarray(new, np.float32).reshape(-1, 4)]).tofile(OUT/f'{name}.bin')
    I = g['inst']; w = inside(I[:, 1], I[:, 3]) & ~np.isin(I[:, 0], list(g['ROOFK'].values())); I[w, 2] += (fine(I[w, 1], I[w, 3])-base(I[w, 1], I[w, 3])).astype(np.float32)
    # ------------------------------------------------------------ things on the ridge
    def face(x, z, w, yaw): o = np.array([math.sin(yaw), math.cos(yaw)]); d = np.array([o[1], -o[0]]); return Wall(np.array([x, z])-d*w/2, d, o, w, level(x, z))
    def toward(x, z): l = min(paths, key=lambda a: a[0].distance(Point(x, z)))[0]; a = l.interpolate(l.project(Point(x, z))); return math.atan2(a.x-x, a.y-z) if math.hypot(a.x-x, a.y-z) > .3 else 0.
    def downhill(x, z, r=8): a = min(np.arange(24)*math.pi/12, key=lambda a: level(x+math.cos(a)*r, z+math.sin(a)*r)); return np.array([math.cos(a), math.sin(a)])
    for i, t, q in dots:
        x, z = map(float, q)
        if not inside(x, z): continue
        if t.get('information') in ('board', 'map') and t.get('board_type') != 'public_transport':
            if way.distance(Point(x, z)) < .6: a = toward(x, z); x, z = x+1.5*math.cos(a), z-1.5*math.sin(a)
            if hard.distance(Point(x, z)) < .9:      # mapped in the road: to the nearest free place beside it
                x, z = min(((x+r*math.cos(b), z+r*math.sin(b)) for r in np.arange(.5, 9, .5) for b in np.arange(24)*math.pi/12 if hard.distance(Point(x+r*math.cos(b), z+r*math.sin(b))) >= .9), key=lambda q_: math.dist(q_, q), default=(None, None))
                if x is None: continue
            count('boards'); f = face(x, z, 1.3, toward(x, z)); [f.box(u, u+.1, -.3, 2.05, -.05, .05, DARKWOOD, True) for u in (.05, 1.15)]; f.box(.1, 1.2, .85, 1.75, -.02, .03, (.80, .84, .74), True); f.box(.16, .62, .92, 1.42, .03, .04, (.36, .52, .30)); f.box(.68, 1.12, .92, 1.42, .03, .04, (.62, .72, .78)); f.box(-.12, 1.42, 2.02, 2.1, -.28, .28, DARKWOOD, True); f.text('Ördög-orom', .65, 1.60, 1.05, 1.05*48/256, .045, 1)
        elif t.get('information') == 'guidepost': count('guidepost'); lathe(x, z, level(x, z)-.3, [(.06, 0), (.06, 2.7), (0, 2.75)], WOOD, 8); [face(x, z, 1.5, a).box(.75, 1.5, h, h+.17, -.02, .02, (.80, .74, .30), True) for a, h in ((.4, 2.35), (2.6, 2.1))]
        elif t.get('tourism') == 'viewpoint':
            o = downhill(x, z, 9); d = np.array([-o[1], o[0]]); p = [np.array([x, z])+o*(2.1-.25*abs(u))+d*u*1.7 for u in (-2, -1, 0, 1, 2)]; y = [level(*v) for v in p]
            if hard.distance(Point(x, z)) < 5 or max(y)-min(y) > 2.2: continue
            count('look-outs'); [beam((v[0], h-.4, v[1]), (v[0], h+1.05, v[1]), .11, .11, DARKWOOD, (1, 0, 0)) for v, h in zip(p, y)]
            for (v, h), (v2, h2) in zip(zip(p, y), list(zip(p, y))[1:]): [beam((v[0], h+k, v[1]), (v2[0], h2+k, v2[1]), .09, .07, WOOD) for k in (1.02, .55)]
        elif t.get('military') == 'bunker': count('bunker doors'); o = downhill(x, z, 6); f = face(x, z, 3.4, math.atan2(o[0], o[1])); y = min(level(*f.at(u, 0, .8)[::2]) for u in (0, 1.7, 3.4))-f.y; f.box(0, 3.4, y-.4, 2.9, -3.5, .2, (.50, .49, .45), True); f.box(-.25, 3.65, 2.9, 3.2, -3.5, .55, (.46, .45, .42), True); f.box(1., 2.4, y, 2.15, .2, .26, (.26, .30, .27)); f.box(1.62, 1.68, y, 2.15, .26, .29, IRON); f.box(1.15, 1.45, 1.1, 1.2, .26, .3, IRON)
        elif t.get('tourism') == 'picnic_site':
            count('picnic places'); f = face(x+2.2, z, 1.8, dice.uniform(0, 3.1)); f.box(0, 1.8, .70, .76, -.38, .38, WOOD, True); [f.box(0, 1.8, .42, .47, *sorted((s*.62, s*.88)), WOOD, True) for s in (-1, 1)]; [f.box(u, u+.08, -.3, .72, -.6, .6, DARKWOOD, True) for u in (.25, 1.45)]
            if t.get('fireplace') == 'yes': [ball(x-1.5+math.cos(b)*.62, z+math.sin(b)*.62, level(x-1.5, z)-.05, .17, .22, STONE, 6, 2) for b in np.arange(11)*2*math.pi/11]
        elif t.get('man_made') == 'survey_point': count('survey marks'); beam((x, level(x, z)-.3, z), (x, level(x, z)+.22, z), .2, .2, CONCRETE, (1, 0, 0))
    for l, w, t in paths:      # wooden steps
        if t['highway'] != 'steps' or not window.contains(l) or l.distance(hard) < 1: continue
        for s in np.arange(.3, l.length, .75):
            a, b = l.interpolate(s), l.interpolate(min(s+.3, l.length)); d = np.array([b.x-a.x, b.y-a.y])
            if np.hypot(*d) > .05: d /= np.hypot(*d); y = level(a.x, a.y); beam((a.x-d[1]*.75, y+.05, a.y+d[0]*.75), (a.x+d[1]*.75, y+.05, a.y-d[0]*.75), .16, .2, WOOD); count('steps')
    # ------------------------------------------------------------ Orbán-hegy and Márton-hegy: shrine, crosses, playgrounds, names on public buildings
    hoods = shapely.union_all([villas.quarter(SRC, proj, 'sz2.json', i) for i in (2806937, 2787965, 2788020)]+[shapely.box(-5700, 1400, -4600, 2050)]).difference(villas.KISSVAB); shapely.prepare(hoods); seen = STRtree(G)
    clear = lambda x, z, r: not len(seen.query(Point(x, z).buffer(r), predicate='intersects')) and not len(street.query(Point(x, z).buffer(max(r-1, .1)), predicate='intersects'))
    for i, t, q in dots:
        x, z = map(float, q); k = t.get('historic')
        if k not in ('wayside_shrine', 'wayside_cross') or not hoods.contains(Point(x, z)) or not clear(x, z, .8): continue
        y = level(x, z); a = street.geometries.take(street.nearest(Point(x, z))).centroid; yaw = math.atan2(a.x-x, a.y-z); count(k); f = face(x, z, 1.1, yaw); f.box(-.25, 1.35, -.4, .25, -.55, .55, STONE, True); f.box(0, 1.1, .25, 1.25, -.35, .35, STONE, True); f.box(-.1, 1.2, 1.25, 1.38, -.45, .45, STONE, True)
        if k == 'wayside_shrine': f.box(.15, .95, 1.38, 2.5, -.3, .3, STONE, True); f.box(.3, .8, 1.55, 2.25, .3, .33, (.30, .24, .17)); f.box(.05, 1.05, 2.5, 2.6, -.4, .4, STONE, True)
        else: f.box(.46, .64, 1.38, 4., -.09, .09, STONE, True); f.box(.05, 1.05, 3.05, 3.23, -.09, .09, STONE, True)
    places = [Polygon(q).buffer(0) for t, q in ways.values() if t.get('leisure') == 'playground' and len(q) > 3]+[Point(q).buffer(7) for i, t, q in dots if t.get('leisure') == 'playground']
    for a in places:
        if not hoods.contains(a.centroid): continue
        spots_ = [p for p in dice.uniform(a.bounds[:2], a.bounds[2:], (120, 2)) if a.contains(Point(p)) and clear(*p, 2.6)]; put = []
        for p in spots_:
            if len(put) < 4 and all(math.dist(p, q) > 5.2 for q in put): put.append(p)
        for k, (x, z) in enumerate(put):
            col = [(.70, .16, .12), (.16, .34, .58), (.82, .62, .12), (.20, .46, .22)][dice.integers(4)]; f = face(x, z, 3., dice.uniform(0, 3.1)); count('playground pieces')
            if k == 0: [beam(f.at(u, -.2, v), f.at(u, 2.3, 0), .1, .1, WOOD) for u in (0, 3.) for v in (-.9, .9)]; beam(f.at(0, 2.3, 0), f.at(3., 2.3, 0), .11, .11, WOOD); [(beam(f.at(u+e, 2.3, 0), f.at(u+e, .5, .1), .025, .025, IRON), beam(f.at(u-.2, .48, .1), f.at(u+.2, .48, .1), .2, .06, IRON)) for u in (.9, 2.1) for e in (-.2, .2)]
            elif k == 1: [f.box(u, u+.1, -.2, 2.9, v, v+.1, WOOD, True) for u in (.7, 2.2) for v in (-.8, .7)]; f.box(.7, 2.3, 1.32, 1.4, -.8, .8, WOOD, True); [quad(f.at(.55, 2.75, s*.95), f.at(2.45, 2.75, s*.95), f.at(2.45, 3.35, 0), f.at(.55, 3.35, 0), col) for s in (-1, 1)]; beam(f.at(1.5, 1.4, .8), f.at(1.5, .2, 2.7), .5, .05, (.62, .64, .64)); [beam(f.at(2.35, .3*j, -.4), f.at(2.35, .3*j, .4), .05, .05, DARKWOOD) for j in (1, 2, 3, 4)]
            elif k == 2: [f.box(*b, -.1, .28, *c_, WOOD, True) for b, c_ in (((0, 3), (-1.5, -1.3)), ((0, 3), (1.3, 1.5)), ((0, .2), (-1.5, 1.5)), ((2.8, 3), (-1.5, 1.5)))]; quad(f.at(.1, .12, -1.4), f.at(2.9, .12, -1.4), f.at(2.9, .12, 1.4), f.at(.1, .12, 1.4), (.72, .64, .47))
            else: beam(f.at(1.5, -.1, 0), f.at(1.5, .5, 0), .16, .16, IRON, (1, 0, 0)); beam(f.at(0, .3, 0), f.at(3, .72, 0), .22, .08, col)
    named = [(t, Point(q)) for i, t, q in dots]+[(t, Polygon(q).buffer(0).representative_point()) for t, q in ways.values() if len(q) > 3 and 'name' in t]; done = set()
    for t, p in named:
        if not t.get('name') or not (t.get('amenity') in ('school', 'kindergarten', 'music_school', 'community_centre') or t.get('tourism') in ('museum', 'hotel', 'chalet') or t.get('office') == 'diplomatic') or not hoods.contains(p): continue
        i = int(seen.nearest(p))
        if G[i].distance(p) > 18 or i in done or rec[i]['part'] or G[i].area < 60: continue
        best = None
        for a, d, o, L in g['edges'](i, 5.):
            c_ = a+d*L/2
            if g['free'](i, c_+o*1.5): s = lines[int(street.nearest(Point(c_+o*2)))].distance(Point(c_+o*2)); best = min(best or (1e9,), (s-L*.4, tuple(a), tuple(d), tuple(o), L))
        if best is None or len(best) < 2: continue
        _, a, d, o, L = best; a, d, o = map(np.array, (a, d, o)); done.add(i); w = min(L*.8, 5.2, .16*len(t['name'])+1.4); f = Wall(a, d, o, L, max(level(*(a+d*L/2+o*.6)), rec[i]['y'])); f.box(L/2-w/2, L/2+w/2, 2.72, 2.72+w/16+.12, 0, .18, (.10, .16, .15), True); f.text(t['name'][:60], L/2, 2.78+w/32, w*.96, w*.96/16*1.0, .19, 1 if len(t['name']) < 26 else 0) if len(t['name']) < 26 else f.text(t['name'][:25].rsplit(' ', 1)[0], L/2, 2.78+w/32, w*.96, w*.96/16, .19, 1); count('name plates')
    # ------------------------------------------------------------ people on the paths of the ridge
    tr = json.load(open(OUT/'traffic.json')); shut = shapely.union_all([Polygon(q).buffer(.6) for q in g['BLOCK'] if window.contains(Point(q[0]))]+[hard])
    for l, w, t in paths:
        l = l.difference(shut.buffer(.4)).intersection(window.buffer(-1))
        for s in getattr(l, 'geoms', [l]):
            if s.length < 20: continue
            q = [s.interpolate(v).coords[0] for v in np.linspace(0, s.length, max(int(s.length/2.5), 2)+1)]; y = [float(fine(*a))+.02 for a in q]
            if max(abs(b-a) for a, b in zip(y, y[1:])) > 2.2: continue
            tr['walks'].append(dict(p=[round(float(v), 2) for a, b in zip(q, y) for v in (a[0], b, a[1])], k=0)); count('walks')
    json.dump(tr, open(OUT/'traffic.json', 'w'), separators=(',', ':')); print('orom: window %.0f x %.0f m, top %.1f, ground changed %.1f to +%.1f m, steepest %.0f degrees' % (X1-X0, Z1-Z0, F.max()+97, (F-base(gx, gz)).min(), (F-base(gx, gz)).max(), math.degrees(math.atan(steep.max()))), made)

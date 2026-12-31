"""The real city beyond the mapped square, from OpenStreetMap (osm/o?.q). Called by horizon.py.
cover():     woods, built-up land, water and main roads for 25 km around -> horizon.png (R woods, G built-up, B water, A roads)
buildings(): every mapped building within 1.5 km outside the city, as simple blocks, and trees between them"""
import json, math
import numpy as np, shapely
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import Polygon, LineString
from shapely.ops import polygonize
from meshio import save_mesh
LAT0, LON0, R = 47.4975, 19.0550, 6378137.0
proj = lambda g: [((p['lon']-LON0)*math.pi/180*R*math.cos(math.radians(LAT0)), -(p['lat']-LAT0)*math.pi/180*R) for p in g if p]
SPAN = 50400.0

def shapes(e):
    if e['type'] == 'way':
        c = proj(e.get('geometry') or []); return [Polygon(c)] if len(c) > 3 and c[0] == c[-1] else []
    side = {'outer': [], 'inner': []}
    for m in e.get('members', []):
        c = proj(m.get('geometry') or [])
        if len(c) > 1: side['inner' if m.get('role') == 'inner' else 'outer'].append(LineString(c))
    mk = lambda L: shapely.make_valid(shapely.union_all(list(polygonize(shapely.union_all(L))))) if L else Polygon()
    g = mk(side['outer']).difference(mk(side['inner'])); return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and not p.is_empty]

def cover(src, out, at, W=3072):
    load = lambda n: json.load(open(src/f'{n}.json'))['elements']; px = lambda r: [((x/SPAN+.5)*W, (z/SPAN+.5)*W) for x, z in r.coords]
    lay = {k: Image.new('L', (W, W), 0) for k in 'wtbr'}; dr = {k: ImageDraw.Draw(v) for k, v in lay.items()}
    def paint(k, items):      # large first, so that a wood inside a hole of another one survives
        for p, v in sorted(items, key=lambda q: -q[0].area):
            if p.is_empty: continue
            dr[k].polygon(px(p.exterior), fill=v)
            for h in p.interiors: dr[k].polygon(px(h), fill=0)
    paint('w', [(p, 255) for e in load('ow') for p in shapes(e)])
    paint('t', [(p, 150 if e['tags'].get('landuse') == 'residential' else 255) for e in load('ot') for p in shapes(e)])
    water = []
    for e in load('or'):
        t = e.get('tags', {})
        if 'highway' in t:
            c = proj(e.get('geometry') or []); w = {'motorway': 26, 'trunk': 20, 'primary': 16, 'secondary': 13}.get(t['highway'], 9)
            if len(c) > 1: dr['r'].line([((x/SPAN+.5)*W, (z/SPAN+.5)*W) for x, z in c], fill=int(min(w/16.4, 1)*255), width=max(1, round(w/16.4)))
        else:
            for p in shapes(e):
                c = p.representative_point(); low = t.get('water') == 'river' or float(at(np.array(c.x), np.array(c.y))) < 100.5; water.append((p, 255 if low else 110))      # 255: open to the Danube's surface, 110: a lake higher up
    paint('b', water); im = Image.merge('RGBA', [lay['w'].filter(ImageFilter.GaussianBlur(.7)), lay['t'].filter(ImageFilter.GaussianBlur(.8)), lay['b'], lay['r']])
    im.save(out/'horizon.png'); a = np.asarray(im); print('cover: woods %.0f%% built-up %.0f%% water %.1f%%' % tuple((a[..., k] > 100).mean()*100 for k in range(3))); return a

def buildings(out, world, surface, a):
    from cityground import elements; rng = np.random.default_rng(11); inst, tri, col, G = [], [], [], []
    num = lambda v: next((float(q) for q in [str(v).replace(',', '.').split(';')[0].split(' ')[0]] if q.replace('.', '', 1).isdigit()), None)
    for e in elements('b'):
        if e['type'] != 'way' or 'building' not in e['tags']: continue
        t = e['tags']; c = proj(e['geometry'])
        if len(c) < 4 or c[0] != c[-1] or t.get('location') == 'underground': continue
        p = Polygon(c)
        if not p.is_valid: p = shapely.make_valid(p); p = max((q for q in getattr(p, 'geoms', [p]) if q.geom_type == 'Polygon'), key=lambda q: q.area, default=None)
        if p is None or p.area < 22 or shapely.contains(world, p.centroid): continue
        b = t['building']; ar = p.area; lv = num(t.get('building:levels')); h = num(t.get('height'))
        if not h: h = lv*3.0+.8 if lv else {'garage': 2.6, 'garages': 2.6, 'shed': 2.5, 'roof': 4, 'industrial': 8, 'warehouse': 8, 'retail': 6, 'supermarket': 6, 'apartments': 13, 'church': 14, 'school': 10}.get(b) or (2.7 if ar < 40 else 4.6 if ar < 260 else 7.5 if ar < 900 else 9)
        q = p.minimum_rotated_rectangle; r = np.array(q.exterior.coords); u, v = r[1]-r[0], r[2]-r[1]; L, M = np.hypot(*u), np.hypot(*v)
        if L < M: u, v, L, M = v, u, M, L
        g = surface(np.array([k[0] for k in r]), np.array([k[1] for k in r])); lo = float(g.min())-.4; h += float(g.max()-g.min())*.5+.4; pitched = ar < 750 and h < 15 and (lv or 0) < 5 and b not in ('garages', 'roof', 'industrial', 'retail', 'supermarket'); seed = float(rng.random()); G.append(p)
        if ar > .74*L*M or ar < 160:      # close to a rectangle: one shared model
            cen = q.centroid; s = math.sqrt(ar/(L*M)); inst.append((cen.x, lo, cen.y, L*s, h, M*s, math.atan2(-u[1], u[0]), min(M*s*.36, 4.2)/h if pitched else 0., seed))
        else:      # perimeter blocks and L shapes keep their true outline
            s = shapely.orient_polygons(p.simplify(.6)); k = (seed, 1. if h < 24 and ar < 5000 and b in ('yes', 'apartments', 'residential', 'house', 'school', 'hospital') and seed < .75 else 0., 0.); cc = list(s.exterior.coords)
            for t3 in shapely.constrained_delaunay_triangles(s).geoms: tri += [(x, lo+h, z) for x, z in t3.exterior.coords[:3]]; col += [k]*3
            for ring in (s.exterior, *s.interiors):
                cc = list(ring.coords)
                for m, n in zip(cc, cc[1:]): A, B, C, E = (m[0], lo, m[1]), (n[0], lo, n[1]), (n[0], lo+h, n[1]), (m[0], lo+h, m[1]); tri += [A, B, C, A, C, E]; col += [k]*6
    np.asarray(inst, np.float32).tofile(out/'outhouse.bin'); save_mesh(out, 'outblock', tri, col)
    # trees: dense in mapped woods, scattered through gardens and streets
    lim = 1000; x0, z0, x1, z1 = world.bounds; n = int((x1-x0+2*lim)*(z1-z0+2*lim)*.0033); x = rng.uniform(x0-lim, x1+lim, n); z = rng.uniform(z0-lim, z1+lim, n); zone = world.buffer(lim); shapely.prepare(zone); W = a.shape[0]; k = a[((z/SPAN+.5)*W).astype(int), ((x/SPAN+.5)*W).astype(int)].astype(float)
    want = np.where(k[:, 0] > 120, .95, np.where(k[:, 1] > 200, .07, np.where(k[:, 1] > 90, .42, .05))); ok = (rng.random(n) < want) & (k[:, 2] < 40) & (k[:, 3] < 60) & shapely.contains_xy(zone, x, z) & ~shapely.contains_xy(world.buffer(4), x, z); x, z = x[ok], z[ok]
    T = shapely.STRtree(G); hit = np.unique(T.query(shapely.points(x, z), predicate='dwithin', distance=2.5)[0]); keep = np.setdiff1d(np.arange(len(x)), hit); x, z = x[keep], z[keep]
    np.column_stack([x, surface(x, z)-.1, z, rng.uniform(.7, 1.25, len(x))]).astype(np.float32).tofile(out/'outtrees.bin'); print('outskirts: houses', len(inst), 'outlined blocks', len(G)-len(inst), 'tris', len(tri)//3, 'trees', len(x))

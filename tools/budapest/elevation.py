"""Ground height in metres above sea level = Terrarium tiles, minus the rooftops they contain, plus the known heights in altitude.json.
check it alone: build_data.py <osm_dir> <scratch_dir> terrain   (writes only height.bin there, and lists every known height)
altitude.json: offset  - metres added everywhere
               streets - known street levels in flat Pest; the whole Pest plain is fitted to them
               patches - a hill taken from a second elevation model (see patch)
               lifts   - summits at the core's edge: metres added, the same in cityground.py
               points  - any single place: met exactly, fading out at `radius` metres
               plains  - level town at the foot of a hill, where the tiles hold the houses: no higher than the heights at its corners, and outside no steeper than `rise` for `reach` metres
               strips  - a street or square cut into a slope: level across, from height to height along its line; with "raise" one that is lifted instead: the head of a bridge"""
import json, math, sys
from pathlib import Path
import numpy as np, shapely
from PIL import Image, ImageDraw
LAT0, LON0, R = 47.4975, 19.0550, 6378137.0
FILE = Path(__file__).with_name('altitude.json')
LEAK = .39      # share of the building volume (75 m around) that shows up in the tiles, fitted on Pest
REACH = 700.0   # metres over which a street level speaks for its surroundings
BANK = 14.0, 80.0      # quay height up to here, full street level from here (metres from the river)

def to_xz(lat, lon): return (lon-LON0)*math.pi/180*R*math.cos(math.radians(LAT0)), -(lat-LAT0)*math.pi/180*R
def blur(a, s):
    k = np.exp(-.5*(np.arange(-3*s, 3*s+1)/s)**2); k /= k.sum(); p = len(k)//2
    for ax in (0, 1): a = np.apply_along_axis(lambda r: np.convolve(np.pad(r, p, 'edge'), k, 'valid'), ax, a)
    return a

def buildings(src, x0, z0, nx, nz, cell, sub=5):
    """mean building height per grid cell, from footprints and mapped storeys"""
    im = Image.new('F', (nx*sub, nz*sub)); d = ImageDraw.Draw(im); seen = set()
    def num(v):
        try: return float(str(v).split()[0].split(';')[0].replace(',', '.'))
        except (ValueError, IndexError): return None
    for f in ('b', 'b2', 'br'):
        for e in json.load(open(src/f'{f}.json'))['elements']:
            t = e.get('tags') or {}
            if (e['type'], e['id']) in seen or 'building' not in t or t.get('location') == 'underground': continue
            seen.add((e['type'], e['id'])); parts = [(m['geometry'], m.get('role') == 'inner') for m in e.get('members', []) if m.get('geometry')] or [(e.get('geometry') or [], False)]
            h = num(t.get('height')) or (num(t.get('building:levels')) or (2 if t['building'] in ('house', 'detached') else 1 if t['building'] in ('garage', 'garages', 'shed', 'roof', 'carport') else 4))*3.6
            for g, hole in sorted(parts, key=lambda q: q[1]):
                c = [to_xz(p['lat'], p['lon']) for p in g if p]
                if len(c) > 3 and c[0] == c[-1]: d.polygon([((x-x0)/cell*sub+sub/2, (z-z0)/cell*sub+sub/2) for x, z in c], fill=0. if hole else float(h))
    return np.asarray(im).reshape(nz, sub, nx, sub).mean((1, 3)).astype(float)

def fit(known, have, want, x, z, low):
    """street level at x, z, where the tiles say `low`: a share of the tiles' relief + a smooth surface through what is left at `known`.
    The known heights decide the share, because most of the relief the tiles show in the city is buildings, not ground."""
    K = lambda d: np.exp(-.5*(d/REACH)**2); d = np.hypot(*(known[:, None]-known[None]).transpose(2, 0, 1)); a = have-have.mean()
    share = float(np.clip((a*(want-want.mean())).sum()/max((a*a).sum(), 1e-6), 0, 1)); base = want.mean()+share*(np.asarray(low)-have.mean())
    w = np.linalg.solve(K(d)+.05*np.eye(len(known)), want-want.mean()-share*a)      # .05: do not chase the last decimetres
    for (a, b), v in zip(known, w): base = base+v*K(np.hypot(x-a, z-b))
    return base, share

def patch(h, src, q, gx, gz):
    """a hill the tiles get wrong, taken from a second elevation model. `open` ground (rock, dry grass) is believed fully;
    elsewhere that model still contains roofs and tree tops, so only what differs by more than 5 m is used. Fades out `reach` m from `region`."""
    import shapely
    from shapely.geometry import LineString
    from shapely.ops import polygonize, unary_union
    E = {e['id']: e for f in q['outlines'].split() for e in json.load(open(src/f))['elements'] if e['type'] != 'node'}
    def ring(i, role):      # a boundary relation, or a mapped line or area
        if E[i]['type'] == 'way': return LineString([to_xz(p['lat'], p['lon']) for p in E[i]['geometry'] if p])
        return unary_union(list(polygonize(unary_union([LineString([to_xz(p['lat'], p['lon']) for p in m['geometry'] if p]) for m in E[i]['members'] if (m.get('role') or 'outer') == role and m.get('geometry')]))))
    g = np.load(src/q['grid']); G = g['h']; step = float(g['step']); lon = LON0+np.degrees(gx/(R*math.cos(math.radians(LAT0)))); lat = LAT0-np.degrees(gz/R)
    region = ring(q['region'], 'outer'); near = shapely.box(*region.buffer(q['reach']).bounds); m = shapely.contains_xy(near, gx, gz); u, v = (lon[m]-float(g['lon0']))/step, (float(g['lat0'])-lat[m])/step
    i, j = u.astype(int), v.astype(int); u, v = u-i, v-j; other = (G[j, i]*(1-u)+G[j, i+1]*u)*(1-v)+(G[j+1, i]*(1-u)+G[j+1, i+1]*u)*v
    P = shapely.points(gx[m], gz[m]); s_ = lambda t: (lambda t: t*t*(3-2*t))(np.clip(t, 0, 1)); op = s_(1-shapely.distance(unary_union([ring(i_, 'outer') for i_ in q['open']]), P)/60); edge = s_(1-shapely.distance(region, P)/q['reach'])
    d = other-h[m]; d = op*d+(1-op)*np.sign(d)*np.maximum(np.abs(d)-5, 0); add = np.zeros_like(h); add[m] = d*edge; return h+blur(add, 1)

class Elevation:
    """h: heights on the grid x0+i*cell, z0+j*cell. river: shapely geometry in the same metres"""
    def __init__(s, src, dem, gx, gz, cell, river, corrections=FILE, verbose=True):
        import shapely
        src = Path(src); s.x0, s.z0, s.cell = float(gx[0, 0]), float(gz[0, 0]), cell; nz, nx = gx.shape; P = shapely.points(gx, gz); shapely.prepare(river)
        c = json.load(open(corrections)); s.pts = c.get('points', []); s.streets = c.get('streets', []); s.strips = c.get('strips', [])
        off = shapely.distance(river, P); h = dem-LEAK*blur(buildings(src, s.x0, s.z0, nx, nz, cell), 6)
        # the Pest plain: everything east of the river
        zs = gz[:, 0]; wet = off <= 0; east = np.array([gx[j][wet[j]].max() if wet[j].any() else np.nan for j in range(nz)]); ok = np.isfinite(east); east = np.interp(zs, zs[ok], east[ok]); pest = (gx > east[:, None]) & (off > 0)
        s.loo = []
        if s.streets:
            land = pest & (off > 40); w = blur(land.astype(float), 12); low = np.where(w > .02, blur(np.where(land, h, 0.), 12)/np.maximum(w, .02), h)      # street level varies slowly: 150 m average of dry land only
            p = np.array([to_xz(q['lat'], q['lon']) for q in s.streets]); s.h = low; have = np.array([s.at(*q) for q in p]); want = np.array([q['asl'] for q in s.streets])
            low, s.share = fit(p, have, want, gx, gz, low)
            s.loo = [float(fit(np.delete(p, i, 0), np.delete(have, i), np.delete(want, i), *p[i], have[i])[0]-want[i]) for i in range(len(p))] if len(p) > 2 else []
            h = np.where(pest, low, h)
        for q in c.get('patches', []): h = patch(h, src, q, gx, gz)
        K = lambda q: (lambda q: (1-q)**4*(4*q+1))(np.minimum(q, 1))      # 1 at the point, 0 at its radius
        for q in c.get('lifts', []): x, z = to_xz(q['lat'], q['lon']); h = h+q['add']*K(np.hypot(gx-x, gz-z)/q['radius'])
        h = h+float(c.get('offset', 0)); s.pest, s.off, s.h = pest, off, h
        if s.pts:
            p = np.array([to_xz(q['lat'], q['lon']) for q in s.pts]); r = np.array([float(q['radius']) for q in s.pts])
            A = np.array([[s.sample(K(np.hypot(gx-p[k, 0], gz-p[k, 1])/r[k]), *p[i]) for k in range(len(p))] for i in range(len(p))])
            if np.linalg.cond(A) > 1e6: raise SystemExit('altitude.json: two points are almost in the same place, remove one')
            for q, a, k in zip(p, r, np.linalg.solve(A, [q['asl']-s.at(*v) for q, v in zip(s.pts, p)])): s.h = s.h+k*K(np.hypot(gx-q[0], gz-q[1])/a)
        for q in c.get('plains', []):
            v = np.array([[*to_xz(*p[:2]), p[2]] for p in q['outline']]); d = shapely.distance(shapely.Polygon(v[:, :2]).buffer(0), shapely.points(gx, gz)); near = d < q['reach']-1; w = np.stack([((gx[near]-x)**2+(gz[near]-z)**2+80**2)**-1.5 for x, z, _ in v]); f = d[near]
            s.h = s.h.copy(); s.h[near] = np.minimum(s.h[near], (w*v[:, 2, None]).sum(0)/w.sum(0)+q['rise']*f/(1-(f/q['reach'])**3))
        s.hold = np.zeros_like(s.h)      # 1 where a bridge head keeps its height although it stands on the bank
        for q in c.get('strips', []):      # after everything else
            l = shapely.LineString([to_xz(*p[:2]) for p in q['line']]); P = shapely.points(gx, gz); d = shapely.distance(l.buffer(q['half'], cap_style='flat'), P); t = np.clip(1-d/q['fade'], 0, 1); t = t*t*(3-2*t)
            if q.get('raise'): a_, b_ = (np.array(l.coords[k]) for k in (-2, -1)); w_ = (b_-a_)/np.hypot(*(b_-a_)); t = t*np.clip(1-((gx-b_[0])*w_[0]+(gz-b_[1])*w_[1])/6, 0, 1)      # short toward the river
            top = np.maximum if q.get('raise') else np.minimum; s.hold = np.maximum(s.hold, t) if q.get('raise') else s.hold
            s.h = s.h+(top(np.interp(shapely.line_locate_point(l, P), [l.project(shapely.Point(to_xz(*p[:2]))) for p in q['line']], [p[2] for p in q['line']]), s.h)-s.h)*t
    def sample(s, h, x, z):
        u = min(max((x-s.x0)/s.cell, 0), h.shape[1]-1.001); v = min(max((z-s.z0)/s.cell, 0), h.shape[0]-1.001); i, j = int(u), int(v); u -= i; v -= j; a, b, c, d = h[j, i], h[j, i+1], h[j+1, i], h[j+1, i+1]
        return float(a+(b-a)*u+(c-a)*v if u+v <= 1 else d+(c-d)*(1-u)+(b-d)*(1-v))
    def at(s, x, z): return s.sample(s.h, x, z)
    def with_quay(s, quay):
        """heights with the Pest bank rising smoothly from the quay to street level"""
        k = np.clip((s.off-BANK[0])/(BANK[1]-BANK[0]), 0, 1); k = np.maximum(k*k*(3-2*k), s.hold); return np.maximum(np.where(s.pest, quay+(s.h-quay)*k, s.h), quay)
    def known(s):
        """the places with a height of their own, for those who shape the ground further"""
        import shapely
        return shapely.union_all([shapely.Point(to_xz(q['lat'], q['lon'])).buffer(1.6*s.cell) for q in s.streets+s.pts]+[shapely.LineString([to_xz(*p[:2]) for p in q['line']]).buffer(q['half'], cap_style='flat') for q in s.strips])
    def points(s):
        """the same places as single points, for grading.py: the ground may move beside them"""
        import shapely; out = [to_xz(q['lat'], q['lon']) for q in s.streets+s.pts]
        for q in s.strips:
            l = shapely.LineString([to_xz(*p[:2]) for p in q['line']]); out += [tuple(shapely.line_interpolate_point(l, v).coords[0]) for v in np.arange(0, l.length+1, 8.)]
        return np.array(out)
    def report(s, final=None):
        f = final or s.at
        for q in s.streets+s.pts:
            v = f(*to_xz(q['lat'], q['lon'])); print('  %-28s known %6.1f  model %6.1f  %+.1f' % (q['name'], q['asl'], v, v-q['asl']))
        if s.loo: print('  street levels predicted from the others: typical miss %.1f m, worst %.1f m (relief kept: %.0f%%)' % (np.median(np.abs(s.loo)), np.abs(s.loo).max(), 100*s.share))

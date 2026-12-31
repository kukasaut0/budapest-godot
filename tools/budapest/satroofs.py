"""Measured colours of large roofs: the satellite Sentinel-2 sees points of 10 m, so a roof wide enough holds some that show nothing else.
  python satroofs.py <folder>...      each with B02.npz B03.npz B04.npz B08.npz of one cloudless summer day (satellite.py); writes ../budapest_source/city/osm/satroofs.json
id of the building: [red, green, blue as shares of the light thrown back, times 1000; plants 0..100 (vegetation index); points]. Middle value of all points and days.
Contains modified Copernicus Sentinel data 2024 to 2026."""
import json, sys
from pathlib import Path
import numpy as np, shapely
from shapely.geometry import LineString, Polygon
from shapely.ops import polygonize, unary_union
import satellite
HERE = Path(__file__).resolve().parent; OSM = HERE.parents[2]/'budapest_source'/'city'/'osm'; EDGE = 7.      # a point must lie this far inside
def main(*days):
    S = []
    for d in days:
        a = np.stack([np.load(Path(d)/f'{b}.npz')['a'].astype('f4')*1e-4-.1 for b in ('B04', 'B03', 'B02', 'B08')], -1); q = np.load(Path(d)/'B04.npz'); S.append(a)
    x0, y1 = float(q['x0']), float(q['y1']); S = np.stack(S); T = satellite.bands(); out = {}; xy = lambda g: [satellite.utm(p['lat'], p['lon']) for p in g if p]
    for e in json.load(open(OSM/'b.json'))['elements']:
        if e['type'] == 'way': g = Polygon(xy(e['geometry'])) if len(e.get('geometry') or []) > 3 else None
        elif e['type'] == 'relation' and e.get('members'):
            r = {k: [LineString(xy(m['geometry'])) for m in e['members'] if m['type'] == 'way' and len(m.get('geometry') or []) > 1 and (m['role'] == 'inner') == (k == 'inner')] for k in ('outer', 'inner')}
            g = unary_union(list(polygonize(unary_union(r['outer'])))) if r['outer'] else None
            if g is not None and r['inner']: g = g.difference(unary_union(list(polygonize(unary_union(r['inner'])))))
        else: g = None
        if g is None or g.is_empty or g.area < 500: continue
        g = shapely.make_valid(g).buffer(-EDGE)
        if g.is_empty: continue
        a, b, c, d = g.bounds; X, Y = np.meshgrid(np.arange(np.ceil((a-x0)/10-.5), (c-x0)/10-.5+1e-6), np.arange(np.ceil((y1-d)/10-.5), (y1-b)/10-.5+1e-6)); X, Y = X.ravel().astype(int), Y.ravel().astype(int)
        w = shapely.contains_xy(g, x0+(X+.5)*10, y1-(Y+.5)*10) & (X >= 0) & (Y >= 0) & (X < S.shape[2]) & (Y < S.shape[1])
        if not w.any(): continue
        v = np.median(S[:, Y[w], X[w]], 0); m = np.median(v, 0); rgb = np.clip(T@m[:3], .005, .95); out[str(e['id'])] = [*(int(round(c*1000)) for c in rgb), int(round(100*max((m[3]-m[0])/max(m[3]+m[0], .02), 0))), int(w.sum())]
    json.dump(out, open(OSM/'satroofs.json', 'w'), separators=(',', ':')); a = np.array(list(out.values())); Y = a[:, :3]@[.2126, .7152, .0722]/1000
    print(len(a), 'roofs; brightness, shares of 10 to 90 %:', np.percentile(Y, (10, 25, 50, 75, 90)).round(3), 'with plants', int((a[:, 3] > 35).sum()))
if __name__ == '__main__': main(*sys.argv[1:])

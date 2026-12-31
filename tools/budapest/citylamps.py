"""All street lamps of the city in one file for night.gd: python tools/budapest/citylamps.py  (3 s; after the core and the blocks)
city/lamps.bin: two tables of 16 floats a lamp, ready to be the buffer of a MultiMesh: first the pools of light for the light map (2D), then the
bright points (3D). Also here: runway and approach lights of the airport and red lamps on tall things.
Afterwards skylight.py, which needs the same: all buildings of the core and the blocks."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lamps
ROOT = Path(__file__).resolve().parents[2]
#          height of the light, how far out the arm holds it, strength below it, reach of the pool
KIND = dict(lamp=(4.6, 0., .95, 17.), mast=(8.7, 1.7, 1.15, 28.), armlamp=(7.1, 1.1, .80, 23.), polelamp=(7.1, 1.25, .80, 23.), wirelamp=(0., 0., .95, 22.), parklamp=(3.75, 0., .70, 13.))
#          the same for lights of the season (xmas.py), then the share of white and when they burn: 2 from 15 November to 6 January, 4 until 10 March (pool.gdshader, night.gd)
PARTY = dict(xm_hut=(2.1, 1.9, .55, 8., .40, 2), xm_tree=(4., 0., .22, 11., .60, 2), xm_ice3=(6., 0., .11, 11., .90, 4), xm_ice1=(6., 0., .013, 11., .90, 4))


def regions(): return [d for d in [ROOT/'data', *sorted((ROOT/'data'/'blocks').glob('*/'))] if (d/'inst.bin').exists()]
def main():
    P, F = [], []
    for d in regions():
        names = json.loads((d/'inst_kinds.json').read_text()); a = np.fromfile(d/'inst.bin', np.float32).reshape(-1, 8)
        for k, (h, out, peak, reach) in KIND.items():
            if k not in names: continue
            b = a[a[:, 0] == names.index(k)]; x, y, z = b[:, 1]+np.sin(b[:, 4])*out, b[:, 2]+h, b[:, 3]+np.cos(b[:, 4])*out; H = 7.8 if k == 'wirelamp' else h
            P.append(np.column_stack([x, y, z, y-H, np.full(len(b), H), np.full(len(b), peak), np.full(len(b), reach), np.floor(b[:, 7]*4)]))
        for k, (h, out, peak, reach, white, when) in PARTY.items():
            if k in names: b = a[a[:, 0] == names.index(k)]; F.append(np.column_stack([np.full(len(b), reach), *[np.zeros(len(b))]*2, b[:, 1]+np.sin(b[:, 4])*out, np.zeros(len(b)), np.full(len(b), reach), np.zeros(len(b)), b[:, 3]+np.cos(b[:, 4])*out, *[np.ones(len(b))]*4, np.full(len(b), peak), np.full(len(b), white+when), b[:, 2], np.full(len(b), reach/h)]))
    P = np.concatenate(P) if P else np.zeros((0, 8)); n = len(P); x, y, z, g, H, peak, R, c = P.T; O, I = np.zeros(n), np.ones(n)
    led = np.where(c == 1, .75, np.where(c == 2, 1., np.where(c == 3, .22, 0.))); peak = np.where(c == 3, peak*.8, peak)
    pools = np.column_stack([R, O, O, x, O, R, O, z, I, I, I, I, peak, led, g, R/H]); size = np.where(peak < .75, .16, .22)
    points = np.column_stack([I, O, O, x, O, I, O, y, O, O, I, z, peak, led, size, O]); more = airfield()+singles()
    if more: m = np.array(more, float); k = len(m); points = np.concatenate([points, np.column_stack([np.ones(k), np.zeros((k, 2)), m[:, 0], np.zeros(k), np.ones(k), np.zeros(k), m[:, 1], np.zeros((k, 2)), np.ones(k), m[:, 2], m[:, 3:6], np.zeros(k)])])
    pools = np.concatenate([pools, *F]); order = np.lexsort((pools[:, 7]//500, pools[:, 3]//500)); f = ROOT/'city'/'lamps.bin'
    with open(f, 'wb') as o: np.array([len(pools), len(points)], np.int32).tofile(o); pools[order].astype(np.float32).tofile(o); points.astype(np.float32).tofile(o)
    (ROOT/'city'/'glows.json').write_text(json.dumps([[round(v, 2) for v in g] for g in glows()]))
    print(f'{n} lamps', {k: int((c == i).sum()) for i, k in enumerate(('sodium', 'warm white', 'white', 'candle'))}, f'{len(more)} other lights, {len(pools)-n} of the season, {f.stat().st_size/1e6:.0f} MB')


def heights():
    """the ground of all regions: a function of x, z"""
    R = []
    for d in regions():
        m = json.loads((d/'meta.json').read_text()); b = m.get('world') or [m['x0'], m['z0'], m['x1'], m['z1']]; R.append((b, m, np.fromfile(d/'height.bin', np.float32).reshape(m['nz'], m['nx'])))
    def at(x, z):
        for b, m, h in R:
            if b[0] <= x < b[2] and b[1] <= z < b[3]: return float(h[int(np.clip(round((z-m['z0'])/m['cell']), 0, m['nz']-1)), int(np.clip(round((x-m['x0'])/m['cell']), 0, m['nx']-1))])
        return None
    return at


def singles(): return [l for d in regions() if (d/'lights.json').exists() for l in json.loads((d/'lights.json').read_text())]
def airfield():
    """Runways and taxiways are mapped; the lights along them follow the usual pattern: white edges every 60 m, a white centre line, green
    thresholds, red ends, 900 m of approach lights with cross bars, green centre lines on the taxiways."""
    import airplan, shapely
    R = airplan.read(); run = {}; g = heights(); P = []; put = lambda q, s, c, r, up=.4: (y := g(*q)) is not None and P.append((q[0], y+up, q[1], s, c, r))
    for a, t, l, i in R['lane']:
        if a == 'runway': run.setdefault(t.get('ref', ''), []).append(l)
        elif a == 'taxiway': [put(l.interpolate(v).coords[0], .28, 3, .07) for v in np.arange(8, l.length, 24.)]
    for ref, L in run.items():
        m = shapely.line_merge(shapely.union_all(L)); m = max(shapely.get_parts(m), key=lambda q: q.length)
        if '/' not in ref or m.length < 2000: continue
        A, B = np.array(m.coords[0]), np.array(m.coords[-1]); n = np.hypot(*(B-A)); d = (B-A)/n; r = np.array([-d[1], d[0]])
        for v in np.arange(0, n+1, 60.): [put(A+d*v+r*s, .8, 1.2, .14) for s in (-24, 24)]
        for v in np.arange(30, n, 30.): put(A+d*v, .35, 1.2, .08)
        for o, e in ((A, -1), (B, 1)):
            [put(o+r*s-d*e*3, .7, 3, .12) for s in np.arange(-22, 23, 4.)]; [put(o+r*s+d*e*2, .5, 2, .12) for s in np.arange(-20, 21, 8.)]
            for v in np.arange(30, 901, 30.): [put(o+d*e*v+r*s, .9, 1.3, .14, 1.) for s in (np.arange(-15, 16, 3.) if round(v) % 150 == 0 else (-1.2, 0, 1.2))]
    return P


#           river side of floodlit buildings and bridges: id or line, foot and top above the river, strength, colour; the Danube mirrors them (water.gdshader)
GOLD, WHITE, GREENISH = (1., .66, .30), (1., .88, .70), (.62, 1., .66)
GLOWS = [(3199085, 8, 36, 1.0, GOLD), ((-712, -1100, -690, -1040), 36, 92, .8, GOLD), (6486918, 62, 92, .8, GOLD), (17948384, 52, 74, .5, GOLD), ((-1535, -545, -1500, -520), 70, 122, .5, GOLD), (11772, 8, 30, .45, GOLD), (11847, 8, 34, .5, GOLD), (24038230, 8, 32, .35, GOLD),
         (46769968, 10, 36, .6, GOLD), (25043411, 9, 28, .5, GOLD), (127065014, 8, 30, .5, WHITE), (35779030, 8, 32, .4, WHITE), (1214545019, 8, 24, .35, WHITE), (743811204, 60, 120, .3, WHITE),
         ((-1040, -110, -668, -218), 12, 30, .22, GOLD), ((-155, 1424, 141, 1198), 10, 32, .28, GREENISH)]
def glows():
    from shapely.geometry import Polygon; import blocks
    want = {g[0]: g for g in GLOWS if isinstance(g[0], int)}; out = []; river = np.array([(-820, -2200), (-900, -1000), (-840, -160), (-560, 560), (-20, 1314), (560, 2000), (900, 3000)], float)
    for e in json.loads((blocks.MAP/'b.json').read_text())['elements']:
        if e['id'] not in want: continue
        q = e.get('geometry') or max((m['geometry'] for m in e['members'] if m.get('role') == 'outer' and m.get('geometry')), key=len); p = np.array(Polygon([blocks.proj(a['lat'], a['lon']) for a in q if a]).minimum_rotated_rectangle.exterior.coords)
        c = p[:4].mean(0); near = river[np.argmin(np.hypot(*(river-c).T))]; S = [(p[i], p[i+1]) for i in range(4)]; k = max(np.hypot(*(b-a)) for a, b in S); a, b = min((s for s in S if np.hypot(*(s[1]-s[0])) > k*.6), key=lambda s: np.hypot(*((s[0]+s[1])/2-near)))
        out.append([*map(float, (*a, *b)), *want.pop(e['id'])[1:4], *next(g for g in GLOWS if g[0] == e['id'])[4]])
    assert not [k for k in want], want
    return out+[[*map(float, g[0]), *g[1:4], *g[4]] for g in GLOWS if not isinstance(g[0], int)]


if __name__ == '__main__': import skylight; main(); skylight.main()

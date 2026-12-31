"""When were the houses built? The map dates 3,300 of 347,000; this guesses the period of the other dwellings from their place, size, shape, storeys,
neighbours, roof and distance to the street, after the dated ones (a random forest). Only the front of a house follows from it, see build_data.plain().
Tested on neighbourhoods left out of the learning: 'before 1920 or not' is right for 88 of 100 dated houses, the period (before 1920, 1920-44, later) for 81.
The dated houses are no fair sample: whoever dates houses likes old and remarkable ones, so the share of old houses is rather too high than too low.
Run by build.py and blocks.py (40 s):  python tools/budapest/ages.py [--test]  ->  ../budapest_source/city/ages.json {id: 0 before 1920, 1 1920-44, 2 later}"""
import json, re, sys
from pathlib import Path
import numpy as np, shapely
from shapely.geometry import LineString, Polygon
from shapely.strtree import STRtree
CITY = Path(__file__).resolve().parents[3]/'budapest_source/city'; FILE = CITY/'ages.json'
DWELL = ('apartments', 'house', 'detached', 'yes', 'residential', 'semidetached_house', 'terrace', 'dormitory')


def num(v): m = re.match(r'\s*(\d+\.?\d*)', str(v or '')); return float(m[1]) if m else 0.
def features():
    """(ids, x) of all buildings over 40 m2, their year (0: not mapped), and whether they are dwellings"""
    import blocks
    load = lambda k: json.load(open(CITY/'osm'/f'{k}.json'))['elements']; E, G = [], []
    for e in load('b'):
        g = e.get('geometry')
        if not g or len(g) < 4 or 'building' not in e['tags']: continue
        p = Polygon([blocks.proj(q['lat'], q['lon']) for q in g]); p = p if p.is_valid else p.buffer(0)
        if p.geom_type == 'Polygon' and p.area >= 40: E.append((e['id'], e['tags'])); G.append(p)
    G = np.array(G, object); n = len(G); T = STRtree(G); area, per = shapely.area(G), shapely.length(G); C = shapely.get_coordinates(shapely.centroid(G))
    i, j = T.query(G, predicate='dwithin', distance=.35); i, j = i[i != j], j[i != j]; touch = np.bincount(i, shapely.length(shapely.intersection(shapely.boundary(G[i]), shapely.buffer(G[j], .4, quad_segs=1))), n)/per; nb = np.bincount(i, minlength=n)      # share of the outline built against neighbours
    R = [LineString([blocks.proj(q['lat'], q['lon']) for q in e['geometry']]) for e in load('r') if e['type'] == 'way' and len(e['geometry']) > 1 and e['tags'].get('highway') in ('primary', 'secondary', 'tertiary', 'residential', 'unclassified', 'living_street', 'pedestrian')]
    a, d = STRtree(R).query_nearest(G, max_distance=80, return_distance=True, all_matches=False); street = np.full(n, 80.); street[a[0]] = d
    i, j = T.query(shapely.buffer(shapely.points(C), 80), predicate='intersects'); built = np.bincount(i, area[j], n); count = np.bincount(i, minlength=n); rows = np.bincount(i, touch[j]*area[j], n)/np.maximum(built, 1)      # the surroundings
    roof = json.load(open(CITY/'osm'/'roofs.json')); flat = np.array([roof.get(f'w{i}', (50, 50))[0] for i, _ in E], float); kind = lambda *w: np.array([t['building'] in w for _, t in E], float)
    X = np.column_stack([np.hypot(*C.T), C, np.log(area), per/np.sqrt(area), area/np.maximum(shapely.area(shapely.convex_hull(G)), 1), touch, nb, street, [num(t.get('building:levels')) for _, t in E], built, count, rows, flat, kind('apartments'), kind('house', 'detached'), kind('yes'), kind('semidetached_house', 'terrace')])
    year = np.array([int(m[1]) if (m := re.search(r'(1[6-9]\d\d|20[012]\d)', t.get('start_date', ''))) else 0 for _, t in E]); return np.array([i for i, _ in E]), X, year, np.array([t['building'] in DWELL for _, t in E])


def main(test=False):
    from sklearn.ensemble import RandomForestClassifier
    ids, X, year, dw = features(); I = np.flatnonzero(dw & (year > 0)); y = np.digitize(year[I], (1920, 1945)); hood = np.unique((X[I, 1:3]//600).astype(int), axis=0, return_inverse=True)[1].ravel(); w = 1/np.sqrt(np.bincount(hood)[hood])      # estates with hundreds of dated houses must not decide everything
    forest = lambda: RandomForestClassifier(400, min_samples_leaf=4, max_features=.4, n_jobs=4, random_state=1)
    if test:
        from sklearn.model_selection import GroupKFold
        P = np.zeros((len(I), 3))
        for a, b in GroupKFold(8).split(I, groups=hood): P[b] = forest().fit(X[I[a]], y[a], sample_weight=w[a]).predict_proba(X[I[b]])
        for lo, hi in ((0, 2000), (2000, 4000), (4000, 8000), (8000, 1e5), (0, 1e5)): q = (X[I, 0] >= lo) & (X[I, 0] < hi); print(f'{lo}-{hi:.0f} m: {q.sum()} dated, before 1920 {np.mean(y[q] == 0):.2f}, guessed {np.mean(P[q, 0] > .5):.2f}, right {np.mean((P[q, 0] > .5) == (y[q] == 0)):.3f}, period right {np.mean(P[q].argmax(1) == y[q]):.3f}')
        return
    U = np.flatnonzero(dw & (year == 0)); P = forest().fit(X[I], y, sample_weight=w).predict_proba(X[U]); k = np.where(P[:, 0] > .5, 0, 1+(P[:, 2] >= P[:, 1])); FILE.write_text(json.dumps({str(i): int(c) for i, c in zip(ids[U], k)}, separators=(',', ':')))
    print('ages guessed for %d dwellings after %d dated ones: before 1920 %.0f%%, 1920-44 %.0f%%, later %.0f%%' % (len(U), len(I), *(np.bincount(k, minlength=3)/len(k)*100)))


def fresh():
    if not FILE.exists() or any(p.stat().st_mtime > FILE.stat().st_mtime for p in (Path(__file__), *(CITY/'osm'/f'{n}.json' for n in ('b', 'r', 'roofs')))): main()
_table = None
def table():
    global _table
    if _table is None: _table = {int(k): v for k, v in json.load(open(FILE)).items()}
    return _table


if __name__ == '__main__': test = '--test' in sys.argv; sys.argv = sys.argv[:1]; main(test)

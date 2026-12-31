"""Headroom: every street and track on a bridge or its ramp against what crosses below it. For check.py and check_blocks.py; alone it lists all places:
  python tools/budapest/headroom.py      (a second for the whole city)
Too low is less than 3.7 m over a street or 4.2 m over a track, with .9 m for the deck itself. Gaps under .7 m are junctions."""
import json, sys
from pathlib import Path
import numpy as np, shapely


def segments(D):
    A, B, Y, br, wire, name = [], [], [], [], [], []
    for f in ('roads', 'rails'):
        if not (D/f'{f}.json').exists(): continue
        for r in json.loads((D/f'{f}.json').read_text()):
            q = np.reshape(r['p'], (-1, 2)); y = np.array(r.get('y', []), float)
            if len(q) < 2 or len(y) != len(q): continue
            m = len(q)-1; A.append(q[:-1]); B.append(q[1:]); Y.append(np.column_stack([y[:-1], y[1:]])); br += [bool(r.get('br'))]*m; wire += [f == 'rails' or r['k'] == 'tram']*m; name += [r.get('n') or r['k']]*m
    return (np.concatenate(A), np.concatenate(B), np.concatenate(Y), np.array(br), np.array(wire), name) if A else None
def low(D, road=3.7, rail=4.2, deck=.9):
    """[(gap, what is above, what is below, x, z)], one for each spot"""
    s = segments(Path(D))
    if s is None or not s[3].any(): return []
    A, B, Y, br, wire, name = s; L = shapely.linestrings(np.stack([A, B], 1)); up = np.flatnonzero(br); a, b = shapely.STRtree(L).query(L[up], predicate='crosses'); a = up[a]
    if not len(a): return []
    P = shapely.get_coordinates(shapely.centroid(shapely.intersection(L[a], L[b]))); at = lambda i: Y[i, 0]+(Y[i, 1]-Y[i, 0])*np.clip(np.hypot(*(P-A[i]).T)/np.maximum(np.hypot(*(B[i]-A[i]).T), 1e-6), 0, 1)
    gap = at(a)-at(b); out, seen = [], set()
    for k in np.flatnonzero((gap > .7) & (gap < np.where(wire[b], rail, road)+deck)):
        spot = (round(P[k][0]/12), round(P[k][1]/12))
        if spot not in seen: seen.add(spot); out.append((round(float(gap[k]), 1), name[a[k]], name[b[k]], float(P[k][0]), float(P[k][1])))
    return out


if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).parent)); import blocks; D = blocks.DATA; n = 0
    for d in [D]+sorted(q for q in (D/'blocks').iterdir() if (q/'roads.json').exists() and not q.name.startswith('.')):
        for g, a, b, x, z in low(d): n += 1; print('core' if d == D else d.name, g, 'm', a, 'over', b, round(blocks.LAT0-z/blocks.KZ, 5), round(blocks.LON0+x/blocks.KX, 5))
    print(n, 'places')

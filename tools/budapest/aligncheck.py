"""Do the roads fit themselves? Counts places where kerbs or lane lines step sideways, where the two halves of a splitting road overlap, where roads that meet lie at different
heights, and where a carriageway runs into a house, as drawn.
  python aligncheck.py [core|blocks|all] [--show NAME] [folder with roads.json ...]
A join: exactly two pieces meet. Lane lines are compared only where both pieces have them; a lane that opens or ends is no fault, a line that goes on beside itself is."""
import json, sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, shapely
from shapely.strtree import STRtree
import lanes
DATA = Path(__file__).resolve().parents[2]/'data'
key = lambda p: (round(p[0], 1), round(p[1], 1))


def end(r, e):
    """at end e (0, -1): point, direction out of the piece, right-hand side of that direction, [left, right] edge and the lane lines as metres to the right, seen by who leaves the piece"""
    p = np.reshape(r['p'], (-1, 2)); d = p[-1]-p[-2] if e else p[0]-p[1]; d = d/max(np.hypot(*d), 1e-6); s = 0. if e == 0 else lanes.along(p)[-1]
    h = float(lanes.half_widths(r, [s])[0]); L = lanes.lines_at(r, s) if r.get('mk') else np.zeros(0); sg = 1 if e else -1; L = np.sort(sg*L); mid = sg*lanes.divider_at(r, s) if r.get('mk') and not r['one'] else None
    return p[e], d, np.array([-d[1], d[0]]), h, L[np.abs(L) < h-.4], mid


def look(roads, walls):
    R = [r for r in roads if r['k'] in ('main', 'minor') and len(r['p']) > 3]; at = defaultdict(list); inner = set(); F = defaultdict(list)
    for r in R:
        p = np.reshape(r['p'], (-1, 2)); nd = r.get('nd') or [None, None]
        for e in (0, -1):
            if not (r.get('cut') or [0, 0])[e]: at[key(nd[e] or p[e])].append((r, e))
        inner.update(key(q) for q in p[1:-1])
    n = dict(joins=0, lined=0, splits=0, nodes=0)
    for k, v in at.items():
        if len(v) > 1:
            n['nodes'] += 1; y = [r['y'][e] for r, e in v]
            # streets on the ground are draped over it edge by edge (bake_city.gd): only what stands on a bridge or ramp can leave a step
            if max(y)-min(y) > .02 and any(r['br'] for r, e in v): F['height step'].append((*k, round(max(y)-min(y), 2), v[0][0]['n']))
        if len(v) == 2 and v[0][0] is not v[1][0] and k not in inner:
            a, b = (end(*q) for q in v)
            if a[1] @ b[1] > -.7: continue
            n['joins'] += 1; o = float((b[0]-a[0]) @ a[2]); left, right = abs((o-b[3])+a[3]), abs((o+b[3])-a[3]); why = ' bridge' if v[0][0]['br'] or v[1][0]['br'] else ''
            if max(left, right) > .1: F['kerb step'+why].append((*k, round(max(left, right), 2), v[0][0]['n']))
            if len(a[4]) and len(b[4]) or a[5] is not None and b[5] is not None and v[0][0].get('mk') and v[1][0].get('mk'):
                n['lined'] += 1; A, B = a[4], np.sort(o-b[4]); w = [(q[0]['w']-.5)/(q[0]['lf']+q[0]['lb']) for q in v]
                if len(A) and len(B):
                    few, many = (A, B) if len(A) <= len(B) else (B, A); worst = max(np.abs(many-x).min() for x in few)
                    if worst > .1: F['lane line step'+why].append((*k, round(float(worst), 2), v[0][0]['n']))
                if a[5] is not None and b[5] is not None and (m := abs(a[5]-(o-b[5]))) > .1: F['line between directions jumps'+(why or (' (a lane changes direction)' if v[0][0]['lf']+v[0][0]['lb'] == v[1][0]['lf']+v[1][0]['lb'] and m > 1 else ''))].append((*k, round(float(m), 2), v[0][0]['n']))
        if len(v) == 3:
            one = [q for q in v if q[0]['one']]; two = [q for q in v if not q[0]['one']]
            if len(one) == 2 and len(two) == 1 and all(q[0]['k'] == 'main' for q in v) and one[0][1] != one[1][1] and all(end(*q)[1] @ end(*two[0])[1] < -.4 for q in one):      # two that part, not a road crossed by another
                n['splits'] += 1; (a, i), (b, j) = one; A, B = (lanes.area(q) for q in (a, b)); x = A.intersection(B).area
                if x > 6: F['halves overlap at a split'].append((*k, round(x, 1), two[0][0]['n']))
    if walls is not None:
        T = STRtree(walls)
        for r in R:
            if r['br']: continue
            a = lanes.area(r).buffer(-.1)
            for j in T.query(a, predicate='intersects'):
                x = a.intersection(walls[j]).area
                if x > 1: c = a.intersection(walls[j]).centroid; F['carriageway in a house'].append((c.x, c.y, round(x, 1), r['n']))
    return n, F


def one(d):
    f = d/'buildings.json'; w = np.array([shapely.make_valid(shapely.Polygon(np.reshape(b['r'][0], (-1, 2)))) for b in json.loads(f.read_text()) if len(b['r'][0]) > 6], object) if f.exists() else None
    return look(json.loads((d/'roads.json').read_text()), w)


def main():
    A = sys.argv[1:]; show = A.pop(A.index('--show')+1) if '--show' in A else None; A = [a for a in A if a != '--show']; what = A[0] if A and A[0] in ('core', 'blocks', 'all') else None; dirs = [Path(a) for a in A if a != what]
    if not dirs: dirs = ([DATA] if what in (None, 'core', 'all') else [])+(sorted(p.parent for p in (DATA/'blocks').glob('*/roads.json')) if what in ('blocks', 'all') else [])
    N, F = defaultdict(int), defaultdict(list)
    with ProcessPoolExecutor(min(5, len(dirs))) as ex:
        for n, q in ex.map(one, sorted(dirs, key=lambda d: -(d/'roads.json').stat().st_size)):
            for k, v in n.items(): N[k] += v
            for k, v in q.items(): F[k] += v
    print(dict(N))
    for k, v in sorted(F.items()): s = np.array([q[2] for q in v]); print('%-50s %5d   middle %.2f  worst %.2f' % (k, len(v), np.median(s), s.max()))
    if show:
        for q in sorted(F[show], key=lambda q: -q[2])[:60]: print('%9.1f %9.1f  %6.2f  %s' % q)


if __name__ == '__main__': main()

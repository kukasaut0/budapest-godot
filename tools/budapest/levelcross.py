"""Level crossings that close when a train comes, for traffic.gd: which lines and lanes meet there. Called by citytraffic.py. Mapped (x.json): the places, whether
they have lights or barriers. Guessed: that they close 25 seconds before the train."""
import json
import numpy as np, shapely
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree


def gates(edges, lines, src, proj):
    """[dict(c=[x, z], l=[[line, metres along it]], e=[[edge, metres along it where a car stops]])]"""
    E = [(proj(e['lat'], e['lon']), e['tags']) for e in json.loads((src/'x.json').read_text())['elements'] if e['type'] == 'node' and e['tags'].get('railway') == 'level_crossing']
    E = [p for p, t in E if t.get('crossing:light') == 'yes' or t.get('crossing:barrier') in ('full', 'double_half', 'half', 'yes')]; blob = shapely.get_parts(shapely.union_all([Point(p).buffer(9) for p in E])); flat = lambda p: LineString(np.reshape(p, (-1, 3))[:, [0, 2]]); L, W = [flat(l['p']) for l in lines], [flat(e['p']) for e in edges]; lt, wt = STRtree(L), STRtree(W); out = []
    for b in blob:
        pts = [Point(p) for p in E if b.contains(Point(p))]; m = shapely.multipoints(pts); a = [[int(i), round(float(L[i].project(min(pts, key=L[i].distance))), 1)] for i in lt.query(m, predicate='dwithin', distance=3.5)]; w = []
        if not a: continue
        for i in wt.query(m, predicate='dwithin', distance=4.5):
            s = min(W[i].project(p) for p in pts)-6.2      # the barrier stands about 3.5 m before the track
            if s > 1.5: w.append([int(i), round(float(s), 1)])
            else: w += [[int(k), round(float(max(W[k].length+s, 1.)), 1)] for k in np.flatnonzero([e['b'] == edges[i]['a'] and e['a'] != edges[i]['b'] for e in edges])]      # the lane begins on the track
        c = np.mean([p.coords[0] for p in pts], 0); out.append(dict(c=[round(float(v), 1) for v in c], l=a, e=w))
    print('level crossings', len(out), 'of', len(blob), 'lanes', sum(len(o['e']) for o in out), 'lines', sum(len(o['l']) for o in out)); return out

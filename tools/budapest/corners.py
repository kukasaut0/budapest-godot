"""Rounded corners where streets meet. Called by streets.py. Real: the streets, their widths, the houses. Guessed: the radius, 6 m between streets and 9 m at main roads,
smaller where a house or its pavement (1.6 m) leaves no room; none beside unpaved streets."""
import numpy as np, shapely
from shapely.geometry import Point
from shapely.strtree import STRtree


def rounding(buf, roads, nodes, G, stay):
    """[(piece of carriageway, number of the street)]; buf {number: street as an area}, nodes: where streets meet, stay: ground that must not change"""
    keys = list(buf); B = [buf[i] for i in keys]; T, houses = STRtree(B), STRtree(G); out = []; done = {}; n = [0, 0]; shapely.prepare(stay)
    for c in nodes:
        c = Point(c); k = [keys[j] for j in T.query(c.buffer(14, quad_segs=4), predicate='intersects')]
        if len(k) < 2 or any('so' in roads[i] or roads[i].get('mk') == 2 for i in k): continue
        rim = c.buffer(26, quad_segs=6); u = shapely.union_all([buf[i] for i in k]).intersection(rim); wide = u.buffer(.05, quad_segs=2); shapely.prepare(wide); big = sum(roads[i]['k'] == 'main' for i in k) > 1
        for R in ((9., 6., 4., 2.5) if big else (6., 4., 2.5)):
            f = u.buffer(R, quad_segs=5).buffer(-R, quad_segs=5).difference(u)
            for p in getattr(f, 'geoms', [f]):
                if p.geom_type != 'Polygon' or not .12 < p.area < 1.25*R*R or p.distance(c) > 11 or p.distance(rim.exterior) < 1: continue
                m = p.representative_point(); a, b = int(m.x//20), int(m.y//20)
                if any(p.distance(q) < .4 for x in (-1, 0, 1) for z in (-1, 0, 1) for q in done.get((a+x, b+z), ())): continue
                if p.exterior.intersection(wide).length > .84*p.exterior.length or len(p.interiors): continue      # a gap between two carriageways or an island
                if stay.intersects(p) or len(houses.query(p, predicate='dwithin', distance=1.6)): n[1] += 1; continue
                done.setdefault((a, b), []).append(p); out.append((p, min(k, key=lambda i: buf[i].distance(m)))); n[0] += 1
    print('rounded corners', n[0], 'tries without room', n[1]); return out

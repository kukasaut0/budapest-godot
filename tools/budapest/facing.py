"""Which end of a church is its front -> ../budapest_source/city/osm/church.json {building id: [x, z] pointing out of the front, how it is known}, for monuments.py.
  python facing.py        needs the map extract (mapdata.py); run it again after a new one
In this order: 'entrance' a mapped entrance at one end; 'tower' a mapped tower at one end; 'guess' the end that is wider and nearer to a path, a street and the street of its address.
Tested on 102 churches with a mapped entrance: the guess is right for 91 when each is left out of the fit (the earlier rule: 79). Mapped entrances often have a mapped path, so elsewhere it is probably less."""
import json
from collections import Counter
import numpy as np, osmium, shapely
from shapely.geometry import LineString, Point
import blocks, cityground
FILE = blocks.MAP/'church.json'; ADDRESS, STREET, PATH, WIDTH = -.94, -.4, -1.59, 1.09      # weights, for the logarithm of the distance + 3 m and for the share of the width
BIG = set('trunk primary secondary tertiary residential unclassified pedestrian living_street'.split())


def way(e):      # squares as areas, everything else as lines
    p = [blocks.proj(q['lat'], q['lon']) for q in e['geometry']]; t = e['tags']
    return shapely.make_valid(shapely.Polygon(p)) if len(p) > 3 and p[0] == p[-1] and (t.get('area') == 'yes' or t['highway'] == 'pedestrian') else LineString(p)


def main():
    M = blocks.MAP; read = lambda n: json.loads((M/f'{n}.json').read_text())['elements']; proj = blocks.proj; ent, B = [], [e for e in read('b') if e['type'] != 'node']
    for o in osmium.FileProcessor(str(max(M.parent.glob('*.osm.pbf'))), osmium.osm.NODE).with_filter(osmium.filter.KeyFilter('entrance')): ent.append((proj(o.location.lat, o.location.lon), o.tags['entrance']))
    tow = [g.centroid for e in B if e['tags'].get('building:part') in ('tower', 'steeple', 'bell_tower') or e['tags'].get('tower:type') == 'bell_tower' or e['tags'].get('building') in ('bell_tower', 'campanile') for g in [cityground.area(e)] if not g.is_empty]
    W = [(way(e), e['tags']) for f in 'rw' for e in read(f) if e['type'] == 'way' and len(e['geometry']) > 1 and e['tags'].get('highway')]
    big, small = ([g for g, t in W if (t['highway'] in BIG) == k] for k in (True, False)); named = {}; far = lambda p, g: np.log(p.distance(g)+3)
    for g, t in W: named.setdefault(t.get('name'), []).append(g)
    et, tt, bt, st = (shapely.STRtree(q) for q in ([Point(p) for p, _ in ent], tow, big, small)); out = {}
    for e in B:
        t = e['tags']
        if t.get('building') not in ('church', 'cathedral', 'chapel', 'basilica') and not (t.get('amenity') == 'place_of_worship' and 'building' in t and t.get('religion') == 'christian'): continue
        P = cityground.area(e)
        if P.is_empty: continue
        P = max(shapely.get_parts(P), key=lambda g: g.area); q = np.array(P.minimum_rotated_rectangle.exterior.coords)[:4]; e0, e1 = q[1]-q[0], q[2]-q[1]; a, b = (e0, e1) if np.hypot(*e0) > np.hypot(*e1) else (e1, e0); L, W = np.hypot(*a), np.hypot(*b); a, b = a/L, b/W; c = q.mean(0)
        along = lambda p: float((np.array(p)-c) @ a/(L/2)); E = [(along(ent[i][0]), ent[i][1]) for i in et.query(P, predicate='dwithin', distance=.6)]; E = [u for u, k in E if k == 'main'] or [u for u, k in E if k in ('yes', 'door')]
        T = [u for u in (along((tow[i].x, tow[i].y)) for i in tt.query(P, predicate='dwithin', distance=1.)) if abs(u) > .5]; s, how = 0, 'guess'
        for l, k, least in ((E, 'entrance', .7), (T, 'tower', .5)):
            if not s and l and len({u > 0 for u in l}) == 1 and all(abs(u) > least for u in l): s, how = 1 if l[0] > 0 else -1, k
        if not s:
            v = []; k = t.get('addr:street') or t.get('addr:place'); own = [g for g in named.get(k, []) if k and g.distance(P) < 120]
            for d in (-1, 1): p = Point(c+a*d*(L/2+4)); w = P.intersection(LineString([c+a*d*(L/2-1.2)-b*W, c+a*d*(L/2-1.2)+b*W])).length/W; v.append((ADDRESS*min(far(p, g) for g in own) if own else 0)+STREET*far(p, big[bt.nearest(p)])+PATH*far(p, small[st.nearest(p)])+WIDTH*w)
            s = 1 if v[1] > v[0] else -1
        out[e['id']] = [*(round(float(k), 3) for k in a*s), how]
    FILE.write_text(json.dumps(out)); print(len(out), 'churches', dict(Counter(q[2] for q in out.values())))


if __name__ == '__main__': main()

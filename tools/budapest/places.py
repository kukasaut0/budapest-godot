"""Names to search for in the viewer -> city/places.json: [[name, what it is, x, z, direction in degrees], ...], the better known first.
  python places.py        needs the map files of mapdata.py
Streets are listed once per district, at the middle of their longest piece. No shops: only streets, squares, districts, stations, stops of the metro, bridges, summits, parks, baths, churches, museums, theatres, schools of higher learning, hospitals and sights."""
import json, math
from collections import defaultdict
import osmium, shapely
from shapely.geometry import LineString, Point
import blocks, cityground
KIND = dict(place_of_worship='church', museum='museum', theatre='theatre', hospital='hospital', university='university', townhall='town hall', public_bath='baths', attraction='sight', castle='castle', monument='monument', park='park', stadium='stadium', zoo='zoo', viewpoint='viewpoint', cemetery='cemetery', water_park='baths', cinema='cinema', library='library', marketplace='market')
ORDER = ['district', 'neighbourhood', 'station', 'metro station', 'bridge', 'sight', 'square', 'street', 'summit']


def main():
    read = lambda n: json.loads((blocks.MAP/f'{n}.json').read_text())['elements']; proj = blocks.proj; out = []; seen = set()
    dist = []
    for e in read('districts'):
        n = e['tags'].get('name', ''); g = cityground.area(e)
        if not g.is_empty and 'kerület' in n: dist.append((n.split('.')[0].strip(), g)); shapely.prepare(g)
    def where(x, z):
        p = Point(x, z); return next((n for n, g in dist if g.contains(p)), None)
    def add(name, kind, x, z, turn=0.):
        d = where(x, z)
        if not name or d is None: return
        k = (name, kind if kind in ('street', 'square') else 'place', d)
        if k in seen: return
        seen.add(k); out.append([name, f'{kind}, {d}.' if kind != 'district' else kind, round(x, 1), round(z, 1), round(turn)])
    for n, g in dist: c = g.representative_point(); add(f'{n}. kerület', 'district', c.x, c.y)
    for e in read('p'):
        t = e['tags']; q = proj(e['lat'], e['lon'])
        if t.get('place') in ('suburb', 'neighbourhood', 'quarter', 'island'): add(t.get('name'), 'neighbourhood', *q)
        elif t.get('natural') == 'peak': add(t.get('name'), 'summit', *q)
    for o in osmium.FileProcessor(str(max(blocks.MAP.parent.glob('*.osm.pbf'))), osmium.osm.NODE).with_filter(osmium.filter.KeyFilter('railway')):
        t = o.tags
        if t['railway'] in ('station', 'halt') and 'name' in t: add(t['name'], 'metro station' if t.get('station') == 'subway' else 'station', *proj(o.location.lat, o.location.lon))
    W = defaultdict(list)
    for e in read('r'):
        t = e['tags']
        if e['type'] == 'way' and t.get('name') and t.get('highway'):
            l = LineString([proj(p['lat'], p['lon']) for p in e['geometry']]); m = l.interpolate(.5, normalized=True); W[t['name'], where(m.x, m.y)].append((l, t))
    for (n, d), ls in W.items():
        if d is None: continue
        l, t = max(ls, key=lambda q: q[0].length); a, b, m = l.interpolate(.45, normalized=True), l.interpolate(.55, normalized=True), l.interpolate(.5, normalized=True)
        kind = 'bridge' if n.split()[-1] in ('híd', 'hídja') or n.endswith('híd') else 'square' if n.split()[-1] in ('tér', 'tere', 'körtér') else 'street'
        add(n, kind, m.x, m.y, math.degrees(math.atan2(-(b.x-a.x), -(b.y-a.y))))
    for f in 'bua':
        for e in read(f):
            t = e['tags']; n = t.get('name')
            if not n or t.get('shop'): continue
            k = next((KIND[t[q]] for q in ('tourism', 'historic', 'leisure', 'amenity', 'landuse') if t.get(q) in KIND), None)
            if k is None: continue
            if 'lat' in e: q = proj(e['lat'], e['lon'])
            else:
                g = cityground.area(e)
                if g.is_empty: continue
                q = g.representative_point(); q = (q.x, q.y)
            add(n, k, *q)
    rank = lambda k: ORDER.index(k) if k in ORDER else 4
    out.sort(key=lambda q: (rank(q[1].split(',')[0]), q[0])); (blocks.DATA.parent/'city'/'places.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
    from collections import Counter
    print(len(out), 'places', dict(Counter(q[1].split(',')[0] for q in out)))


if __name__ == '__main__': main()

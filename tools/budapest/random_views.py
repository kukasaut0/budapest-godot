"""20 random places on streets, each in another district, looking along the street at eye height -> data/random_<seed>.json, for the round of task 60.
  python random_views.py <seed>; then  godot --path . -s scripts/budapest/shots.gd -- <label> views=data/random_<seed>.json quick"""
import json, random, sys
import numpy as np, shapely
from shapely.geometry import LineString
import blocks, cityground
WAYS = {'residential': 1., 'living_street': 1., 'pedestrian': 1.5, 'unclassified': .7, 'tertiary': 1.2, 'secondary': 1.2, 'primary': .8}


CARS = ('car', 'hatch', 'van', 'estate', 'taxi', 'truck', 'bus')


def cars():
    """where cars stand, so that no view starts inside one"""
    P = []
    for d in [blocks.DATA, *sorted((blocks.DATA/'blocks').glob('*'))]:
        if not (d/'inst.bin').exists(): continue
        k = json.loads((d/'inst_kinds.json').read_text()); a = np.fromfile(d/'inst.bin', '<f4').reshape(-1, 8); own = [i for i, q in enumerate(k) if q in CARS]; P.append(a[np.isin(a[:, 0].astype(int), own)][:, [1, 3]])
    return shapely.STRtree(shapely.points(np.concatenate(P)))


def main(seed, n=20):
    busy = cars()
    R = random.Random(seed); read = lambda k: json.loads((blocks.MAP/f'{k}.json').read_text())['elements']; L = []; back = lambda x, z: (blocks.LAT0-z/blocks.KZ, blocks.LON0+x/blocks.KX)
    for e in read('r'):
        t = e.get('tags') or {}; g = [blocks.proj(p['lat'], p['lon']) for p in e.get('geometry') or [] if p]
        if t.get('highway') in WAYS and len(g) > 1 and not any(t.get(k, 'no') != 'no' for k in ('tunnel', 'bridge')): L.append((LineString(g), WAYS[t['highway']], t.get('name', '?')))
    D = [(cityground.area(e), e['tags']['name']) for e in read('districts') if 'kerület' in e['tags'].get('name', '')]; tree = shapely.STRtree([l[0] for l in L]); out = []
    for g, name in sorted(R.sample(sorted(D, key=lambda d: d[1]), min(n, len(D))), key=lambda d: d[1]):
        i = [k for k in sorted(tree.query(g, 'contains'))]; s, _, street = L[R.choices(i, [L[k][0].length*L[k][1] for k in i])[0]]
        a = R.uniform(0, s.length); fwd = R.choice((-1, 1)); p = s.interpolate(a); b = a+fwd*25; q = s.interpolate(b) if 0 <= b <= s.length else None
        if q is None: o = s.interpolate(min(max(a-fwd*25, 0), s.length)); q = shapely.Point(2*p.x-o.x, 2*p.y-o.y)
        dx, dz = q.x-p.x, q.y-p.y; d = max((dx*dx+dz*dz)**.5, .1); side = R.choice((-1, 1))*2.2; x, z = p.x-dz/d*side, p.y+dx/d*side; 
        for _ in range(12):      # on along the street until no parked car is in the way
            if not len(busy.query(shapely.Point(x, z), predicate='dwithin', distance=3.2)) and not len(busy.query(shapely.Point(x+dx/d*3, z+dz/d*3), predicate='dwithin', distance=2.4)): break
            x, z = x+dx/d*2.5, z+dz/d*2.5
        at = back(x, z); to = back(x+dx/d*40, z+dz/d*40)
        out.append(dict(name='rnd_%02d' % (len(out)+1), hour=13, **{'from': [round(at[0], 6), round(at[1], 6), 1.7], 'to': [round(to[0], 6), round(to[1], 6), 3.2]}, where=f'{name.split(" ")[-2] if " " in name else name} {street}'))
    f = blocks.DATA/f'random_{seed}.json'; f.write_text(json.dumps(out, ensure_ascii=False, indent=1)); [print(v['name'], v['where'], v['from'][:2]) for v in out]
if __name__ == '__main__': main(int(sys.argv[1]))

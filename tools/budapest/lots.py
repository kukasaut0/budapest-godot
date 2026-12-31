"""Streets drawn by lot, to look for faults where nobody has looked (weekly round, task 60).
  python lots.py <number> <round> <views.json>      e.g. lots.py 24 10 data/round10_views.json; the same round always draws the same places
Two in three from the eye of someone in the street, the rest from 22 m over it or on a path in a park. Only where the city is built."""
import json, math, random, sys
import blocks
n, seed, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; random.seed(seed)
WEIGHT = {'residential': 1., 'tertiary': 1.3, 'secondary': 1.6, 'primary': 1.2, 'living_street': 1., 'pedestrian': 3., 'unclassified': .7, 'service': .25}; PATH = {'footway': 1., 'path': .7, 'cycleway': 1.}
BOX = [*blocks.plan().values(), (blocks.CX0, blocks.CZ0, blocks.CX1, blocks.CZ1)]; inside = lambda p: (lambda x, z: any(b[0]+30 < x < b[2]-30 and b[1]+30 < z < b[3]-30 for b in BOX))(*blocks.proj(p['lat'], p['lon']))
def ways(f, C): return [(C[k]*len(e['geometry'])**.5, e) for e in json.loads((blocks.MAP/f).read_text())['elements'] if (k := e.get('tags', {}).get('highway')) in C and len(e.get('geometry') or ()) > 1 and 'tunnel' not in e['tags'] and e['tags'].get('footway') not in ('sidewalk', 'crossing')]
streets, parks, V = ways('r.json', WEIGHT), ways('w.json', PATH), []
while len(V) < n:
    kind = ('eye', 'eye', 'eye', 'eye', 'roof', 'path')[len(V) % 6]; W = parks if kind == 'path' else streets; e = random.choices([e for _, e in W], [w for w, _ in W])[0]; g = e['geometry']; j = random.randrange(len(g)-1); a, b = g[j], g[j+1]
    if random.random() < .5: a, b = b, a
    if not inside(a): continue
    dx, dy = b['lat']-a['lat'], (b['lon']-a['lon'])*.676; L = math.hypot(dx, dy) or 1e-9; t = random.uniform(-.35, .35); u, v = dx/L, dy/L; u, v = u*math.cos(t)-v*math.sin(t), u*math.sin(t)+v*math.cos(t); far, up, to = (9e-4, 22, 4) if kind == 'roof' else (4e-4, 1.7, 3.2)
    V.append(dict(name=f'r{seed}_{len(V):02}', **{'from': [round(a['lat'], 6), round(a['lon'], 6), up], 'to': [round(a['lat']+u*far, 6), round(a['lon']+v*far/.676, 6), to]}, hour=random.choice([9, 11, 14, 16.5]))); print(V[-1]['name'], kind, e['tags'].get('name', ''), e['tags']['highway'], *V[-1]['from'][:2])
json.dump(V, open(out, 'w'), indent=0)

"""Walks along streets drawn by lot, a picture every 15 m from the pavement (task 219): faults of joints, kerbs and crossings show at walking pace.
  python walks.py <number of walks> <round> <views.json>      the same round always draws the same walks; views w<round>_<walk>_<step>
  python walks.py sheet <views.json> <label> <folder>         one sheet of each walk, five in a row"""
import json, math, random, sys
from collections import defaultdict
from pathlib import Path
import blocks
STEP, N = 15., 20; KIND = {'residential': 1., 'tertiary': 1.3, 'secondary': 1.5, 'primary': 1., 'living_street': 1., 'pedestrian': 2.5, 'unclassified': .6}; WIDE = {'primary': 7.5, 'secondary': 6.5, 'tertiary': 5.5, 'pedestrian': 0.}
def back(x, z): return round(47.4975-math.degrees(z/6378137), 6), round(19.055+math.degrees(x/(6378137*math.cos(math.radians(47.4975)))), 6)
def draw(n, seed, out):
    random.seed(seed); BOX = [*blocks.plan().values(), (blocks.CX0, blocks.CZ0, blocks.CX1, blocks.CZ1)]; inside = lambda x, z: any(b[0]+40 < x < b[2]-40 and b[1]+40 < z < b[3]-40 for b in BOX); at = defaultdict(list); E = []
    for e in json.loads((blocks.MAP/'r.json').read_text())['elements']:
        t = e.get('tags', {})
        if t.get('highway') in KIND and len(e.get('geometry') or ()) > 1 and 'tunnel' not in t and 'bridge' not in t and t.get('area') != 'yes':
            q = [blocks.proj(p['lat'], p['lon']) for p in e['geometry']]; E.append((t, q)); at[tuple(round(v, 1) for v in q[0])].append((t, q)); at[tuple(round(v, 1) for v in q[-1])].append((t, q[::-1]))
    V = []; w = 0
    while w < n:
        t, q = random.choices(E, [KIND[t['highway']]*math.sqrt(len(q)) for t, q in E])[0]; line = [(p, t) for p in q]; used = {id(q)}; long = lambda: sum(math.dist(a[0], b[0]) for a, b in zip(line, line[1:]))
        while long() < STEP*(N+1):      # straight on at the crossings
            a, b = line[-2][0], line[-1][0]; d = math.atan2(b[1]-a[1], b[0]-a[0]); C = [(abs(math.remainder(math.atan2(r[1][1]-r[0][1], r[1][0]-r[0][0])-d, math.tau)), k) for k, (_, r) in enumerate(at[tuple(round(v, 1) for v in b)])]; C = [c for c in C if c[0] < 1.9]
            if not C or len(line) > 400: break
            t2, r = at[tuple(round(v, 1) for v in b)][min(C)[1]]; line += [(p, t2) for p in r[1:]]
        if long() < STEP*(N+1) or not all(inside(*p) for p, _ in line): continue
        side = random.choice((1, -1)); hour = random.choice((9, 11, 14, 16.5)); s = 0.; k = 0; print(f'w{seed}_{w}', line[0][1].get('name', ''), '->', line[-1][1].get('name', ''), *back(*line[0][0])); P = []
        for (a, ta), (b, _) in zip(line, line[1:]):
            L = math.dist(a, b)
            while k < N and s <= L and L > 1e-6: u = ((b[0]-a[0])/L, (b[1]-a[1])/L); off = side*WIDE.get(ta['highway'], 4.4); P.append((a[0]+u[0]*s-u[1]*off, a[1]+u[1]*s+u[0]*off, u)); s += STEP; k += 1
            s -= L
        for k, (x, z, u) in enumerate(P): V.append(dict(name=f'w{seed}_{w}_{k:02}', **{'from': [*back(x, z), 1.7], 'to': [*back(x+u[0]*30+u[1]*side*4, z+u[1]*30-u[0]*side*4), 2.2]}, hour=hour))
        w += 1
    json.dump(V, open(out, 'w'), indent=0)
def sheets(views, label, to):
    from PIL import Image, ImageDraw
    W = defaultdict(list); shots = Path(__file__).resolve().parents[2]/'shots'/label
    for v in json.load(open(views)): W[v['name'].rsplit('_', 1)[0]].append(v['name'])
    for w, K in W.items():
        im = Image.new('RGB', (2000, 225*4)); d = ImageDraw.Draw(im)
        for i, k in enumerate(K):
            if (shots/f'{k}.jpg').exists(): im.paste(Image.open(shots/f'{k}.jpg').resize((400, 225)), (i%5*400, i//5*225)); d.text((i%5*400+5, i//5*225+4), k[-2:], fill=(255, 0, 0))
        im.save(f'{to}/{w}.jpg', quality=86); print(f'{to}/{w}.jpg')
if __name__ == '__main__': sheets(*sys.argv[2:5]) if sys.argv[1] == 'sheet' else draw(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3])

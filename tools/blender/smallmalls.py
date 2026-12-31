"""The smaller shopping centres that have no photographed face to follow: each on its own outline from the
map, with its floors, its colours and its entrance. The two chains (STOP SHOP, Shopland) share one look each. No signs.
blender -b --factory-startup -P tools/blender/smallmalls.py [-- preview_folder]"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *
from museum import inside
import stone

MAP = Path(__file__).resolve().parents[3]/'budapest_source/city/osm/b.json'
DARK, STEEL, ROOF, WHITE = (.15, .17, .19), (.60, .62, .64), (.50, .49, .47), (.82, .82, .80)
# wall, accent, upper windows ('ribbon', 'square', 'panel', 'curtain')
LOOKS = [((.78, .74, .66), (.55, .18, .14), 'square'), ((.74, .75, .76), (.14, .28, .48), 'ribbon'), ((.62, .34, .24), (.80, .76, .66), 'square'),
         ((.80, .79, .76), (.20, .42, .30), 'panel'), ((.55, .58, .62), (.82, .52, .14), 'curtain'), ((.82, .68, .42), (.34, .22, .18), 'ribbon'),
         ((.70, .66, .60), (.16, .17, .20), 'curtain')]
CHAIN = {'STOP SHOP': ((.80, .80, .78), (.62, .12, .14), 'panel'), 'Shopland': ((.72, .74, .76), (.88, .50, .10), 'panel')}
IDS = [24318035, 28753429, 29247680, 32474964, 39170100, 43337633, 43447063, 72844215, 78342617, 89979533, 104883421, 106395190,
       111312985, 121760023, 127554459, 127554465, 144328087, 174148831, 184006477, 186014502, 190437352, 198828340, 218081888,
       220325685, 226513153, 243722552, 249598711, 249619819, 249619821, 293077694, 568741849, 688696199, 716895339, 737076573,
       1086876708, 1113536209, 1527305538, 2577573, 3748563, 4453882]


def simplify(p, tol):
    """Douglas-Peucker on an open line"""
    if len(p) < 3: return p
    a, b = np.array(p[0]), np.array(p[-1]); d = b-a; L = np.linalg.norm(d)
    far = [np.linalg.norm(np.array(q)-a) if L < 1e-6 else abs(d[0]*(q[1]-a[1])-d[1]*(q[0]-a[0]))/L for q in p[1:-1]]
    i = int(np.argmax(far))+1
    if far[i-1] <= tol: return [p[0], p[-1]]
    return simplify(p[:i+1], tol)[:-1]+simplify(p[i:], tol)


def bays(L, w):
    n = max(int(round(L/w)), 1); return [(L*i/n, L*(i+1)/n) for i in range(n)]


def build(e):
    g = e.get('geometry') or max((m['geometry'] for m in e['members'] if m['role'] == 'outer' and 'geometry' in m), key=len)
    ring = [((q['lon']-19.055)*75206, (47.4975-q['lat'])*111320) for q in g]
    if ring[0] == ring[-1]: ring = ring[:-1]
    k = max(range(len(ring)), key=lambda i: math.dist(ring[i], ring[0]))
    ring = simplify(ring[:k+1], 1.5)[:-1]+simplify(ring[k:]+ring[:1], 1.5)[:-1]
    tags = e.get('tags', {}); name = tags.get('name', '')
    wall, acc, style = next((v for c, v in CHAIN.items() if c.lower() in name.lower()), LOOKS[e['id'] % len(LOOKS)])
    area = abs(sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(ring, ring[1:]+ring[:1])))/2
    levels = int(float(tags.get('building:levels', 0) or 0)) or (2 if area > 2500 else 1)
    H = max(4.6+(levels-1)*3.8+1.6, 7.5 if area > 5000 else 6.2)
    edges = [(ring[i], ring[(i+1) % len(ring)]) for i in range(len(ring))]
    longest = max(math.dist(a, b) for a, b in edges)
    door_done = False
    for a, b in edges:
        f = F(a, b, ring); L = f.L
        if L < .3: continue
        rect(f, 0, L, 0, H, wall)
        slab(f, 0, L, 0, .5, 0, .08, DARK)
        slab(f, 0, L, H-.15, H+.45, -.3, .2, STEEL)
        if L < 6: continue
        front = L > longest*.45
        if front:
            rect(f, .5, L-.5, .5, 3.7, GLASS, .05)
            for u, _ in bays(L-1, 2.4): slab(f, .5+u, .57+u, .5, 3.7, .05, .12, STEEL)
            for u, _ in bays(L, 7.2): slab(f, u, u+.45, 0, 4.0, 0, .35, wall)
            slab(f, 0, L, 3.9, 4.5, 0, 1.5 if style != 'curtain' else .6, acc)
        else:
            for u0, u1 in bays(L, 14.0):
                m = (u0+u1)/2
                if u1-u0 > 5: rect(f, m-1.6, m+1.6, .5, 3.6, DARK, .04); slab(f, m-1.9, m+1.9, 3.7, 3.95, 0, .5, STEEL)
        for level in range(1, levels):
            y = 4.6+(level-1)*3.8
            if style == 'ribbon':
                rect(f, .8, L-.8, y+.9, y+2.7, GLASS, .05)
                for u, _ in bays(L-1.6, 1.8): slab(f, .8+u, .86+u, y+.9, y+2.7, .05, .11, STEEL)
            elif style == 'curtain':
                rect(f, .6, L-.6, y+.2, y+3.6, GLASS, .05)
                slab(f, .6, L-.6, y+1.1, y+1.18, .05, .1, STEEL)
                for u, _ in bays(L-1.2, 1.4): slab(f, .6+u, .66+u, y+.2, y+3.6, .05, .11, STEEL)
            elif style == 'square':
                for u0, u1 in bays(L, 3.6):
                    m = (u0+u1)/2
                    rect(f, m-.8, m+.8, y+.9, y+2.8, GLASS, .05); slab(f, m-.95, m+.95, y+.72, y+.9, 0, .14, acc)
            else:
                for u0, u1 in bays(L, 9.0): slab(f, u0+.3, u1-.3, y+.4, y+3.2, 0, .14, jit(wall, .09))
        if style == 'panel' or levels == 1:
            for u, _ in bays(L, 3.0): slab(f, u, u+.05, 4.5, H-.2, 0, .03, STEEL)
            slab(f, 0, L, H-1.3, H-.7, 0, .1, acc)
        if L == longest and not door_done:
            door_done = True
            w = min(max(L*.22, 7.0), 16.0, L-.5); m = L/2
            slab(f, m-w/2, m+w/2, 0, H+1.8, -2.0, .7, acc)
            rect(f, m-w/2+.8, m+w/2-.8, .1, H+.6, GLASS, .73)
            for u, _ in bays(w-1.6, 1.5): slab(f, m-w/2+.8+u, m-w/2+.86+u, .1, H+.6, .73, .8, STEEL)
            for y in (3.4, H-1.4): slab(f, m-w/2+.8, m+w/2-.8, y, y+.12, .73, .82, STEEL)
            slab(f, m-w/2-.8, m+w/2+.8, 3.6, 4.0, .7, 3.2, WHITE)
            for u in (m-w/2, m+w/2): slab(f, u-.15, u+.15, 0, 3.6, 2.7, 3.0, STEEL)
    roof([ring], H, ROOF)
    xs, zs = [p[0] for p in ring], [p[1] for p in ring]
    a, b = max(edges, key=lambda s: math.dist(*s)); d = (b[0]-a[0], b[1]-a[1])
    for x in np.arange(min(xs)+9, max(xs)-6, 17):
        for z in np.arange(min(zs)+9, max(zs)-6, 17):
            x1, z1 = x+random.uniform(-3, 3), z+random.uniform(-3, 3)
            if random.random() < .45 or not all(inside(ring, (x1+dx, z1+dz)) for dx in (-5, 5) for dz in (-5, 5)): continue
            if random.random() < .25: box((x1, z1), d, H, H+.8, 7, 3, DARK, GLASS)
            else: box((x1, z1), d, H, H+random.uniform(.9, 2.0), random.uniform(2.5, 6), random.uniform(2, 4), jit(STEEL, .08))
    cx, cz = sum(xs)/len(xs), sum(zs)/len(zs); r = max(max(xs)-min(xs), max(zs)-min(zs))
    # seen from the street side of the entrance
    mx, mz = (a[0]+b[0])/2, (a[1]+b[1])/2; o = F(a, b, ring).o
    return (cx, cz), [((mx+o[0]*r*.8+d[0]*.3, mz+o[1]*r*.8+d[1]*.3, r*.35), (cx, cz, 4))]


found = {e['id']: e for e in json.load(open(MAP))['elements'] if e['id'] in IDS and e['type'] in ('way', 'relation') and e.get('tags')}
for i in IDS:
    stone.V.clear(); stone.C.clear()
    centre, views = build(found[i])
    print('AT', i, round(centre[0]), round(centre[1]), found[i]['type'])
    save(f'mall_{i}', views, centre)

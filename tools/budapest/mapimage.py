"""The city drawn as a map, for the small map in the corner and the large one (key Tab) -> data/map.png (4 m a pixel, north up) and city/map.json;
make_map.gd makes city/map.res of it.
  python mapimage.py        needs the map files of mapdata.py; 1 minute"""
import json, math
import numpy as np, shapely
from PIL import Image, ImageDraw
from shapely.geometry import LineString, box
import blocks, cityground
M = 4.; X0, Z0, X1, Z1 = -10200., -13300., 21496., 16892.; K = 2; T = 1024      # drawn twice as fine, in squares of 1024 pixels
OUT = blocks.ROOT/'city'; read = lambda n: json.loads((blocks.MAP/f'{n}.json').read_text())['elements']
LAND = (238, 234, 226); WATER = (150, 187, 214); PARK = (196, 217, 172); WOOD = (168, 198, 148); GRAVE = (190, 206, 184); WORKS = (222, 214, 208); PITCH = (178, 212, 176); HOUSE = (203, 192, 180); BIG = (184, 166, 150)
ROAD = {'motorway': (22, (232, 146, 100)), 'trunk': (18, (238, 170, 112)), 'primary': (16, (246, 204, 120)), 'secondary': (13, (250, 226, 150)), 'tertiary': (10.5, (255, 246, 205)), 'residential': (8, (255, 255, 255)), 'living_street': (7, (255, 255, 255)), 'unclassified': (8, (255, 255, 255)), 'pedestrian': (7, (244, 236, 246))}


def shape(e):
    try: return cityground.area(e)
    except Exception: return shapely.Polygon()
def main():
    A = []      # (layer, shape, colour)
    for e in read('u')+read('a'):
        t = e.get('tags') or {}
        if e['type'] == 'node' or t.get('natural') in ('tree_row', 'tree_group') or t.get('waterway'): continue
        c = None
        if t.get('natural') == 'water' or t.get('landuse') in ('basin', 'reservoir'): c = (5, WATER)
        elif t.get('natural') in ('wood', 'scrub') or t.get('landuse') == 'forest': c = (2, WOOD)
        elif t.get('landuse') == 'cemetery': c = (2, GRAVE)
        elif t.get('leisure') in ('park', 'garden', 'golf_course') or t.get('landuse') in ('meadow', 'recreation_ground', 'village_green', 'allotments', 'orchard', 'vineyard') or t.get('natural') in ('grassland', 'heath'): c = (1, PARK)
        elif t.get('leisure') in ('pitch', 'track', 'stadium'): c = (3, PITCH)
        elif t.get('leisure') == 'swimming_pool': c = (5, WATER)
        elif t.get('landuse') in ('industrial', 'railway', 'commercial', 'retail', 'military'): c = (0, WORKS)
        if c: g = shape(e); A += [(c[0], g, c[1])] if not g.is_empty else []
    for e in read('b'):
        if e['type'] == 'way' and len(e.get('geometry') or []) < 4: continue
        g = shape(e); A += [(6, g, BIG if g.area > 1500 else HOUSE)] if g.area > 25 else []
    L = []
    for e in read('r')+read('l'):
        t = e.get('tags') or {}; g = [blocks.proj(p['lat'], p['lon']) for p in e.get('geometry') or [] if p]
        if len(g) < 2 or t.get('tunnel') in ('yes', 'building_passage') and 'railway' in t: continue
        h = t.get('highway', '').replace('_link', ''); r = t.get('railway')
        if h in ROAD: w, c = ROAD[h]; L.append((list(ROAD)[::-1].index(h)+10, LineString(g), w, c))
        elif r in ('rail', 'light_rail'): L.append((8, LineString(g), 4.5, (120, 116, 124)))
        elif r == 'tram': L.append((30, LineString(g), 3., (196, 120, 96)))
    A.sort(key=lambda a: a[0]); L.sort(key=lambda a: a[0]); ta, tl = shapely.STRtree([a[1] for a in A]), shapely.STRtree([l[1] for l in L]); D = [cityground.area(e) for e in read('districts') if 'kerület' in e['tags'].get('name', '')]
    shore = Image.open(blocks.DATA/'shore.png').convert('L'); hz = json.loads((blocks.DATA/'horizon.json').read_text())['shore']; W, H = int((X1-X0)/M), int((Z1-Z0)/M); im = Image.new('RGB', (W, H), LAND)
    for px in range(0, W, T):
        for py in range(0, H, T):
            w, h = min(T, W-px), min(T, H-py); x, z = X0+px*M, Z0+py*M; b = box(x-30, z-30, x+w*M+30, z+h*M+30); q = Image.new('RGB', (w*K, h*K), LAND); d = ImageDraw.Draw(q); p = lambda c: [((a-x)/M*K, (o-z)/M*K) for a, o in c]
            def fill(g, c):
                for s in shapely.get_parts(g):
                    if s.geom_type == 'Polygon': d.polygon(p(s.exterior.coords), fill=c)
            hit = np.sort(ta.query(b)); [fill(A[i][1], A[i][2]) for i in hit if A[i][0] < 5]
            s = shore.transform((w*K, h*K), Image.AFFINE, (M/K/hz[2]*shore.width, 0, (x-hz[0])/hz[2]*shore.width, 0, M/K/hz[3]*shore.height, (z-hz[1])/hz[3]*shore.height), Image.BILINEAR); q.paste(WATER, mask=s.point(lambda v: 255 if v < 128 else 0)); [fill(A[i][1], A[i][2]) for i in hit if A[i][0] >= 5]
            near = np.sort(tl.query(b))
            for rim in (1, 0):
                for i in near:
                    _, g, wd, c = L[i]; k = max(int(round(wd/M*K)), 1)
                    if rim and wd > 6: d.line(p(g.coords), fill=tuple(int(v*.80) for v in c), width=k+2, joint='curve')
                    elif not rim: d.line(p(g.coords), fill=c, width=k, joint='curve')
            for g in D:
                if g.intersects(b):
                    for r in shapely.get_parts(g): d.line(p(r.exterior.coords), fill=(150, 110, 150), width=2)
            im.paste(q.resize((w, h), Image.LANCZOS), (px, py))
    im.save(blocks.DATA/'map.png'); (OUT/'map.json').write_text(json.dumps(dict(x0=X0, z0=Z0, m=M, w=W, h=H))); print('map', W, H, f"{(blocks.DATA/'map.png').stat().st_size/1e6:.1f} MB")
if __name__ == '__main__': main()

"""What covers the ground between houses and streets, from the map's land use (u.json). Used by build_data.py for the blocks outside the core.
under(): base picture: gardens where houses are low, fields, meadows, industry, rail yards ...     over(): pitches, car parks, pools, runways
trees(): what grows there: few trees on open land, none on airfields, garden trees among low houses, mapped rows of trees
Mapped: outlines and kinds, surfaces where given. Guessed: colours of fields and yards, and that unmapped ground is garden among low houses and lawn among tall blocks that stand far apart."""
import functools, json, math
import numpy as np, shapely, airplan, fields
from PIL import Image, ImageDraw, ImageChops
from scipy.ndimage import gaussian_filter, zoom, distance_transform_edt
from shapely.geometry import LineString, Point, Polygon
from region import BLOCK, seed
ON = bool(BLOCK and BLOCK.get('landuse')); PAVED = (126, 121, 112)
FIELD = [(112, 132, 66), (124, 138, 74), (178, 160, 108), (164, 146, 98), (128, 104, 78), (140, 114, 86), (150, 148, 90)]
BASE = {'amenity': dict(school=(120, 124, 92), kindergarten='garden', hospital=(110, 126, 82), university=(112, 126, 84)), 'landuse': dict(farmland=None, meadow=(122, 138, 80), grass=(106, 132, 72), orchard=(104, 124, 66), vineyard=(116, 122, 70), allotments='garden', farmyard=(132, 122, 98), cemetery=(100, 124, 72), recreation_ground=(106, 132, 72), village_green=(106, 132, 72), plant_nursery=(104, 122, 68), flowerbed=(106, 90, 68),
                        industrial=(122, 117, 108), commercial=(125, 121, 113), retail=(124, 120, 112), construction=(150, 132, 104), brownfield=(128, 122, 92), landfill=(134, 120, 92), quarry=(172, 160, 134), railway=(106, 98, 88), depot=(120, 116, 108), greenfield=(118, 130, 80), residential='houses', military=(112, 126, 80)),
        'natural': dict(grassland=(120, 138, 78), heath=(118, 128, 78), scrub=(92, 114, 60), shrubbery=(90, 112, 58), wetland=(94, 114, 66), sand=(204, 186, 142), beach=(204, 186, 142), bare_rock=(170, 164, 150), scree=(164, 158, 144), mud=(120, 104, 82)),
        'leisure': dict(golf_course=(102, 136, 68), dog_park=(118, 124, 78), sports_centre=(112, 126, 80), horse_riding=(150, 132, 100)), 'aeroway': dict(aerodrome=(116, 136, 76))}
TOP = dict(clay=(176, 104, 70), tartan=(164, 78, 58), rubber=(150, 84, 66), asphalt=(98, 98, 98), concrete=(148, 145, 138), paving_stones=(140, 135, 126), sand=(206, 188, 144), artificial_turf=(74, 122, 58), grass=(98, 136, 62), gravel=(146, 138, 124), fine_gravel=(158, 148, 130), compacted=(150, 138, 118), ground=(136, 118, 92), dirt=(136, 118, 92))
OPEN = {('landuse', k) for k in ('farmland', 'meadow', 'industrial', 'commercial', 'retail', 'construction', 'brownfield', 'landfill', 'quarry', 'railway', 'farmyard', 'greenfield', 'vineyard')} | {('natural', k) for k in ('grassland', 'heath', 'sand', 'beach', 'bare_rock')}


WORK = {'industrial', 'warehouse', 'hangar', 'barn', 'stable', 'farm_auxiliary', 'cowshed', 'sty', 'depot', 'manufacture'}
# works from before the Second World War, still with brick halls: latitude, longitude, radius in m (centres from mapped names; which hall is brick is a guess)
OLD = [(47.4245, 19.0615, 900), (47.4938, 19.1145, 450), (47.4890, 19.1020, 600), (47.4915, 19.1426, 450), (47.4795, 19.1350, 500), (47.5771, 19.0850, 300), (47.5488, 19.1044, 350), (47.4894, 19.1566, 200), (47.3871, 19.1214, 250)]
STOREY = 4.3, 5.3      # RH_FH of the industrial families in rhythm_table.gdshaderinc
BRICKS = ['#a98a66', '#9a6a4e', '#8f5443', '#b39a74', '#a07a58']
SHEET = [(.66, .68, .69), (.80, .80, .78), (.60, .62, .64), (.74, .71, .64), (.84, .84, .82), (.43, .45, .47), (.72, .67, .57)]      # silver, white, greys, plaster: as on 20 photographs of halls and markets in the city
@functools.lru_cache(None)
def old_works():
    import blocks; return [(*blocks.proj(la, lo), r) for la, lo, r in OLD]
class Works:
    """halls and workshops: tagged ones, and untyped buildings on industrial, railway or farm ground (where storeys are mapped on industrial land, 71 % have one or two)"""
    def __init__(s, g):
        E = [e for e in json.load(open(g['SRC']/'u.json'))['elements'] if e['type'] != 'node' and e['tags'].get('landuse') in ('industrial', 'railway', 'farmyard')]; P = [g['rel_poly'](e) if e['type'] == 'relation' else g['way_poly'](e) for e in E]; s.tree = shapely.STRtree([shapely.make_valid(p) for p in P if p is not None and not p.is_empty])
    def __call__(s, g, t, bt, lv):
        return bt in WORK or bt == 'yes' and not t.get('name', '').strip() and (lv or 0) <= 3 and len(s.tree.query(g.centroid, predicate='within')) > 0
    def look(s, g, t, i):
        """wall height, roof shape and height, colour, wall material; all guessed from the size"""
        a = g.area; w = 2*shapely.maximum_inscribed_circle(g, .5).length; h = 3.2 if a < 90 else 4.4 if a < 300 else 6.2 if a < 1200 else 8.4 if a < 6000 else 10.; k = (i*7919 >> 3) % 10; c = g.centroid; old = any(math.hypot(c.x-x, c.y-z) < r for x, z, r in old_works()); gable = w < 26 and not g.interiors and a > 60 and k < 7
        brick = a < 5000 and (k in (2, 5) or old and a > 90 and k not in (0, 4, 8)); high = h*(.92+.02*k)
        if brick: high = min((f*n for f in STOREY for n in (1, 2)), key=lambda v: abs(v-high))-.02      # whole storeys of the front's grid, or slits of windows show under the eaves
        return high, 'gabled' if gable else 'flat', w*.5*(.22 if a > 300 else .4) if gable else 0, SHEET[i*31 % len(SHEET)], 'brick' if brick else ''


class Land:
    def __init__(s, g, source=None):
        s.g = g; s.x0, s.z0, s.x1, s.z1, s.M = g['x0'], g['z0'], g['x1'], g['z1'], g['MPP']; s.size = (int((s.x1-s.x0)/s.M), int((s.z1-s.z0)/s.M)); s.E = []; s.rows = []; s.lanes = []; s.heads = {}; s.rng = np.random.default_rng(seed(77))
        for e in json.load(open(source or g['SRC']/'u.json'))['elements']:
            t = e['tags']
            if e['type'] == 'node' or source and 'geometry' not in e and 'members' not in e: continue
            if t.get('natural') == 'tree_row': s.rows.append(LineString(g['ln'](e['geometry']))); continue
            if t.get('aeroway') in ('runway', 'taxiway') and e['type'] == 'way' and e['geometry'][0] != e['geometry'][-1]: s.lanes.append((t, LineString(g['ln'](e['geometry'])))); continue
            p = g['rel_poly'](e) if e['type'] == 'relation' else g['way_poly'](e)
            if t.get('landuse') in fields.KINDS and p is not None and p.area > 60: s.heads[e['id']] = fields.heading(p), p.area      # of the whole field, so that two blocks agree
            if p is not None and not p.is_empty: p = shapely.make_valid(p).intersection(g['WORLD']); s.E.append((p, t, e['id'])) if p.area > 4 else None
        s.E += [(p.intersection(g['WORLD']), t, i) for p, t, i in airplan.EXTRA if p.intersects(g['WORLD'])]; s.E.sort(key=lambda q: -q[0].area); s.field = shapely.union_all([p for p, t, _ in s.E if t.get('aeroway') == 'aerodrome']); s.bare = shapely.union_all([p for p, t, _ in s.E if any((k, t.get(k)) in OPEN for k in ('landuse', 'natural'))]+[s.field]); shapely.prepare(s.bare); shapely.prepare(s.field)
        # low houses: mean storeys of what is built around, on a 10 m grid
        n = (int((s.z1-s.z0)/10)+1, int((s.x1-s.x0)/10)+1); a, f = np.zeros(n), np.zeros(n)
        for b in g['rec']:
            if b['part'] or b['t'] in ('garage', 'shed', 'garages'): continue
            q = np.reshape(b['r'][0], (-1, 2)).mean(0); i, j = int((q[1]-s.z0)/10), int((q[0]-s.x0)/10)
            if 0 <= i < n[0] and 0 <= j < n[1]: a[i, j] += b['a']; f[i, j] += b['a']*max(b['f'], 1)
        A, F = gaussian_filter(a, 4), gaussian_filter(f, 4); s.built = A > .8; s.airy = s.built & (A < 34); s.low = s.built & (F/np.maximum(A, 1e-6) < 2.6) & (A < 48)      # A: m2 of houses per 100 m2
        # on the hills of Buda villas and small blocks of flats of three or four storeys stand in gardens too
        X, Z = s.x0+(np.arange(n[1])+.5)*10, s.z0+(np.arange(n[0])+.5)*10
        if X[0] < -900:
            for j, i in zip(*np.nonzero(s.built & ~s.low & (A < 36) & (F/np.maximum(A, 1e-6) < 4.6) & (X < -900))): s.low[j, i] = g['ground'](X[i], Z[j]) > 30
        s.low |= s.built & (A < 30) & (F/np.maximum(A, 1e-6) < 3.6)      # so do they on flat ground where they stand apart
        s.estate = s.built & ~s.low & (F/np.maximum(A, 1e-6) >= 3.6) & (A < 27)      # tall blocks far apart stand in lawns
    def is_low(s, p, m=None): m = s.low if m is None else m; p = np.atleast_2d(p); i = np.clip(((p[:, 1]-s.z0)/10).astype(int), 0, s.low.shape[0]-1); j = np.clip(((p[:, 0]-s.x0)/10).astype(int), 0, s.low.shape[1]-1); return m[i, j]
    def outer(s, inner, keep):
        """the core uses this class only away from the inner city: 1 where it does, on the 10 m grid; keep(x, z): places that stay as they are"""
        h, w = s.low.shape; x, z = s.x0+(np.arange(w)+.5)*10, s.z0+(np.arange(h)+.5)*10; m = np.hypot(*np.meshgrid(x, z)) > inner
        for j, i in zip(*np.nonzero(m)): m[j, i] = not keep(x[i], z[j])
        s.zone = m; return m
    def pix(s, r): return [((x-s.x0)/s.M, (z-s.z0)/s.M) for x, z in r.coords]
    def mask(s, geom):
        im = Image.new('L', s.size, 0); s.put(im, geom, 255, 0); return im
    def put(s, im, geom, c, hole=None):
        d = ImageDraw.Draw(im)
        for p in s.g['polys'](geom):
            if hole is None and p.interiors: im.paste(c, mask=s.mask(p)); continue
            d.polygon(s.pix(p.exterior), fill=c); [d.polygon(s.pix(h), fill=hole) for h in p.interiors]
    def grid(s, m): return Image.fromarray((m*255).astype(np.uint8)).resize(s.size, Image.BILINEAR).point(lambda v: 255 if v > 127 else 0)
    def garden(s):
        """lawns, beds, yards and drives in patches about as large as in reality"""
        w, h = s.size; r = lambda k: np.asarray(Image.fromarray(s.rng.random((h//k+2, w//k+2)).astype(np.float32)).resize((w, h), Image.BICUBIC)); a = r(max(round(7/s.M), 2))*.6+r(max(round(3/s.M), 1))*.4; q = np.quantile(a[::7, ::7], (.05, .52, .74, .93))
        c = np.empty((h, w, 4), np.uint8); c[...] = (106, 128, 70, 255); c[a > q[1]] = (116, 130, 80, 255); c[a > q[2]] = (96, 116, 62, 255); c[a > q[3]] = (134, 124, 102, 255); c[a < q[0]] = (128, 116, 88, 255); return Image.fromarray(c)
    def plots(s, far):
        """open ground so many metres from every house: in the yards and gaps of built-up places grass and not pavement"""
        im = Image.new('L', s.size, 0); s.put(im, shapely.multipolygons([p for q in s.g['G'] for p in s.g['polys'](q)]), 255, 0); return Image.fromarray(((distance_transform_edt(np.asarray(im) == 0)*s.M > far)*255).astype(np.uint8))
    def under(s, im):
        im.paste((114, 126, 80, 255), (0, 0, *im.size)); gd = s.garden(); plot = gd.point(lambda v: 255 if v == 255 else int(v*.87)); im.paste((*PAVED, 255), mask=s.grid(s.built)); im.paste(gd, mask=ImageChops.lighter(ImageChops.multiply(s.grid(s.built), s.plots(14)), ImageChops.multiply(s.grid(s.airy), s.plots(6)))); im.paste(gd, mask=s.grid(s.low)); im.paste((104, 130, 70, 255), mask=s.grid(s.estate))
        for p, t, i in s.E:
            for k, d in BASE.items():
                if t.get(k) not in d: continue
                c = d[t[k]]
                if k == 'landuse' and t[k] in fields.KINDS and i in s.heads: fields.paint(s, im, p, t, i); continue
                if c == 'houses': continue      # decided by the houses themselves
                if c == 'garden': im.paste(gd if t[k] != 'allotments' else plot, mask=s.mask(p)); continue
                s.put(im, p, (*(c or FIELD[i*7919 % len(FIELD)]), 243 if t.get('wetland') == 'reedbed' else 239 if t.get('natural') in ('scrub', 'shrubbery') else 255))
        works = Image.new('L', s.size, 0)      # factory grounds: paved round the halls and drives (smallways.py paints these on top), wild grass and bare earth farther out
        for p, t, i in s.E:
            if t.get('landuse') in ('industrial', 'commercial', 'retail', 'depot') and p.area > 3000: s.put(works, p, 255)
        for p, t, i in s.E:
            if t.get('landuse') not in ('industrial', 'commercial', 'retail', 'depot') and any(k in t for k in ('landuse', 'natural', 'leisure', 'amenity')) and p.area < 2e6 and any(t.get(k) in d for k, d in BASE.items()): s.put(works, p, 0)
        w, h = s.size; r = np.asarray(Image.fromarray(s.rng.random((h//9+2, w//9+2)).astype(np.float32)).resize((w, h), Image.BICUBIC)); im.paste(gd, mask=ImageChops.multiply(ImageChops.multiply(works, s.plots(20)), Image.fromarray(((r > .28)*255).astype(np.uint8))))
        return im
    def over(s, im):
        for p, t, i in sorted(s.E, key=lambda q: q[1].get('amenity') != 'parking'):
            sf = TOP.get(t.get('surface')); l = t.get('leisure'); c = None
            if l == 'pitch': c = sf or (TOP['clay'] if t.get('sport') == 'tennis' else TOP['sand'] if 'equestrian' in t.get('sport', '') or 'volleyball' in t.get('sport', '') else TOP['asphalt'] if 'basketball' in t.get('sport', '') or p.area < 1100 else TOP['grass'])
            elif l == 'track': c = sf or TOP['tartan']; p = p if p.geom_type != 'Polygon' or p.interiors else p.difference(p.buffer(-8))
            elif l == 'playground': c = sf or (170, 150, 118)
            elif l == 'swimming_pool': c = (86, 168, 190)
            elif t.get('amenity') == 'parking' and t.get('parking') not in ('underground', 'multi-storey', 'rooftop'): c = sf or (112, 111, 109)
            elif t.get('aeroway') in ('apron', 'runway', 'taxiway', 'helipad'): c = sf or (142, 140, 134)
            if c: s.put(im, p, (*c, 255))
        for t, l in sorted(s.lanes, key=lambda q: q[0]['aeroway'] == 'runway'):
            grass = t.get('surface') == 'grass'; w = s.g['num'](t.get('width')) or (30 if t['aeroway'] == 'runway' else 18); s.put(im, l.buffer(w/2, cap_style='flat').intersection(s.g['WORLD']), (*((110, 142, 72) if grass else (128, 126, 122) if t['aeroway'] == 'runway' else (134, 131, 125)), 255))
            if t['aeroway'] == 'runway' and not grass and l.length > 900:      # white centre line and threshold bars
                d = ImageDraw.Draw(im); P = lambda q: ((q.x-s.x0)/s.M, (q.y-s.z0)/s.M)
                for v in np.arange(120, l.length-120, 50): d.line([P(l.interpolate(v)), P(l.interpolate(v+30))], fill=(222, 222, 218, 255), width=1)
                for e in () if airplan.FIELD.intersects(l) else (l.length*0+10, l.length-40):      # Liszt Ferenc Airport has real ones (airport.py)
                    for o in np.linspace(-w*.4, w*.4, 8): q = l.parallel_offset(abs(o), 'left' if o < 0 else 'right') if abs(o) > .1 else l; d.line([P(q.interpolate(min(e, q.length))), P(q.interpolate(min(e+30, q.length)))], fill=(222, 222, 218, 255), width=1)
        return im
    def trees(s):
        """(points, smallest size, largest size) to be tried by scatter() of build_data.py"""
        W, H = s.x1-s.x0, s.z1-s.z0; n = int(W*H/190); p = np.column_stack([s.x0+s.rng.random(n)*W, s.z0+s.rng.random(n)*H]); q = shapely.points(p); yard = p[s.is_low(p) & ~shapely.contains(s.bare, q)]; out = [(yard, .45, .95)]; lawn = p[s.is_low(p, s.estate) & ~shapely.contains(s.bare, q)]; out.append((lawn[s.rng.random(len(lawn)) < .45], .7, 1.2))
        for g_, t, _ in s.E:      # orchards in rows, scrub, a few trees on open land
            k = t.get('landuse') or t.get('natural'); d = {'scrub': 130, 'shrubbery': 200, 'heath': 900, 'meadow': 2600, 'grassland': 3000, 'cemetery': 170, 'grass': 700, 'wetland': 700, 'orchard': 60, 'recreation_ground': 600, 'brownfield': 1200, 'allotments': 170}.get(k)
            if not d: continue
            if k == 'orchard' and _ in s.heads: out.append((fields.rows(s, g_, _), .35, .7)); continue
            a, b, c, e = g_.bounds; m = int((c-a)*(e-b)/d)
            if m: u = np.column_stack([s.rng.uniform(a, c, m), s.rng.uniform(b, e, m)]); ok = shapely.contains_xy(g_, u) & ~shapely.contains_xy(s.field, u); out.append((u[ok], .35, .7) if k in ('scrub', 'shrubbery', 'orchard', 'heath') else (u[ok], .7, 1.2))
        r = [np.array([l.interpolate(v).coords[0] for v in np.arange(0, l.length, 7.5)]) for l in s.rows if l.length > 5]; out += [(np.concatenate(r), .75, 1.1)] if r else []; return out

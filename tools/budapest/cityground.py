"""Ground heights for the whole city on the core's 12.5 m grid -> data/city_height.npz (h: metres above the Danube, x0, z0) for blocks.py.
  python cityground.py            needs data/height.bin (core), ../budapest_source/city/osm (mapdata.py) and city/dem/Copernicus_*.tif
Copernicus GLO-30 is a surface model: it holds roofs and tree tops. Mapped houses and woods are taken off it; what still stands out of flat
ground is replaced by a smooth surface through the open ground around it, while slopes keep the measured relief. Inside the core its own
heights are kept, and the difference at its edge fades out over EASE metres. Rivers get the quay level of the core, lakes are level.
altitude_check.json and the summits on the map are used only for the test at the end, except where the core already uses them."""
import json, math, time
from pathlib import Path
import numpy as np, shapely
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as blur, map_coordinates
from shapely.ops import polygonize, unary_union
import banks, blocks, crags, grading, summits
CITY = blocks.MAP.parent; DATA = blocks.DATA; proj = blocks.proj; WATER, QUAY, C, EASE, LOWEST = 97.0, 5.5, 12.5, 600., 1.5
HOUSE, SLOPE_HOUSE, TREES = 1.1, .4, 3.      # share of the house volume and metres of wood in the surface model, chosen on 18 street levels, 4 runway ends and 125 summits
SMOOTH, STEEP = 8, (.035, .04)      # cells; from this slope, or this height range within 200 m (a level hilltop), the measured relief is believed
STOREYS = dict(house=1.6, detached=1.6, semidetached_house=1.6, terrace=2, garage=.7, garages=.7, shed=.7, roof=1, carport=.7, hut=.7, service=1, industrial=2, warehouse=2.2, retail=1.5, greenhouse=1, apartments=4.5)
Image.MAX_IMAGE_PIXELS = None


def num(v):
    try: return float(str(v).split()[0].split(';')[0].replace(',', '.'))
    except (ValueError, IndexError): return None
def elements(n): return json.loads((blocks.MAP/f'{n}.json').read_text())['elements']
def surface(gx, gz):
    lon, lat = blocks.LON0+gx/blocks.KX, blocks.LAT0-gz/blocks.KZ; lo, hi, bot, top = lon.min()-.02, lon.max()+.02, lat.min()-.02, lat.max()+.02; parts = []
    for f in sorted((CITY/'dem').glob('Copernicus_*.tif')):
        im = Image.open(f); st = im.tag_v2[33550][0]; x, y = im.tag_v2[33922][3:5]; a, b = max(round((lo-x)/st), 0), min(round((hi-x)/st), im.width); r0, r1 = round((y-top)/st), round((y-bot)/st)
        if b > a: parts.append((x+(a+.5)*st, np.asarray(im.crop((a, r0, b, r1))).astype(float))); lat0 = y-(r0+.5)*st
    parts.sort(key=lambda p: p[0]); return map_coordinates(np.hstack([p[1] for p in parts]), [(lat0-lat)/st, (lon-parts[0][0])/st], order=3, mode='nearest')
def rings(e):
    if 'geometry' in e: return [([proj(p['lat'], p['lon']) for p in e['geometry']], False)]
    out = []
    for hole in (False, True):
        l = [shapely.LineString([proj(p['lat'], p['lon']) for p in m['geometry']]) for m in e['members'] if (m['role'] == 'inner') == hole and len(m['geometry']) > 1]
        out += [(list(p.exterior.coords), hole) for p in polygonize(unary_union(l))] if l else []
    return out
def area(e):
    p = [(shapely.make_valid(shapely.Polygon(r)), hole) for r, hole in rings(e) if len(r) > 3 and r[0] == r[-1]]; return unary_union([g for g, hole in p if not hole]).difference(unary_union([g for g, hole in p if hole]))
def cover(E, x0, z0, nx, nz, value=lambda t: 1., sub=4):
    """mean value of the areas in each cell (0 outside them)"""
    im = Image.new('F', (nx*sub, nz*sub)); d = ImageDraw.Draw(im)
    for e in E:
        for r, hole in rings(e):
            if len(r) > 3: d.polygon([((x-x0)/C*sub+sub/2, (z-z0)/C*sub+sub/2) for x, z in r], fill=0. if hole else float(value(e['tags'])))
    return np.asarray(im).reshape(nz, sub, nx, sub).mean((1, 3)).astype(float)
def through(h, w):
    """a smooth surface through h where the weight w is large, drawn on where it is small: from coarse to fine"""
    base = np.full_like(h, np.average(h, weights=w))
    for s in (16, 8, 4, 2): base = base+blur((h-base)*w, s)/(blur(w, s)+.02)
    return base
def at(x0, z0, h, lat, lon):
    x, z = proj(lat, lon); u, v = (x-x0)/C, (z-z0)/C; return float(map_coordinates(h, [[v], [u]], order=1)[0]) if 0 <= u < h.shape[1]-1 and 0 <= v < h.shape[0]-1 else None


def main():
    t0 = time.time(); m = json.loads((DATA/'meta.json').read_text()); H = np.fromfile(DATA/'height.bin', np.float32).reshape(m['nz'], m['nx']).astype(float); say = lambda t: print(f'{time.time()-t0:4.0f} s  {t}', flush=True)
    b = np.array(list(blocks.plan().values())); M = blocks.PAD+200; i0, j0 = math.floor((b[:, 0].min()-M-m['x0'])/C/4)*4, math.floor((b[:, 1].min()-M-m['z0'])/C/4)*4
    nx, nz = math.ceil((b[:, 2].max()+M-m['x0'])/C)-i0, math.ceil((b[:, 3].max()+M-m['z0'])/C)-j0; x0, z0 = m['x0']+i0*C, m['z0']+j0*C; gx, gz = np.meshgrid(x0+np.arange(nx)*C, z0+np.arange(nz)*C); D = surface(gx, gz); say(f'surface {nx} x {nz}')
    A = [e for e in elements('a') if e['type'] != 'node']; W = [e for e in A if e['tags'].get('natural') == 'water']; box = (x0, z0, nx, nz)
    vol = blur(cover([e for e in elements('b') if 'building' in e['tags'] and e['tags'].get('location') != 'underground'], *box, lambda t: num(t.get('height')) or 3.3*(num(t.get('building:levels')) or STOREYS.get(t['building'], 3))), 2.2)
    wood = cover([e for e in A if e['tags'].get('natural') == 'wood' or e['tags'].get('landuse') == 'forest'], *box); wet = blur(cover(W, *box), 1); say('houses, woods, water')
    # flat ground: through the open places; steep ground: the measured relief
    bare = D-HOUSE*vol-TREES*blur(wood, 1.2); w = np.exp(-vol/8)*(1-.98*np.clip(wet, 0, 1))*(1-.6*wood)+1e-4; low = np.minimum(bare, blur(bare, 3)+1.5)
    for k in range(3): flat = through(low, w); w = np.maximum(w*np.exp(-np.clip(low-flat, 0, None)/1.2), 1e-5)
    built = np.clip(blur(vol, 6)/1.2, 0, 1); flat = blur(flat, 2)*(1-built)+blur(flat, SMOOTH)*built      # between houses the street level varies slowly; what is left there is roofs
    wide = blur(flat, 10); slope = np.maximum(blur(np.hypot(*np.gradient(wide, C)), 4), np.sqrt(np.maximum(blur(wide**2, 16)-blur(wide, 16)**2, 0))/(16*C)); k = np.clip((slope-STEEP[0])/STEEP[1], 0, 1); h = (flat*(1-k)+blur(D-SLOPE_HOUSE*vol-TREES*blur(wood, 1.2), 1.5)*k)-WATER; plain = h.copy(); say('ground')
    for q in json.loads(Path(__file__).with_name('altitude.json').read_text())['lifts']: x, z = proj(q['lat'], q['lon']); h = h+q['add']*summits.bump(np.hypot(gx-x, gz-z)/q['radius'])      # summits at the core's edge, as in elevation.py
    # the core as it is, its edge eased outwards
    a, b = -j0, -i0; jj, ii = np.clip(np.arange(nz)-a, 0, m['nz']-1), np.clip(np.arange(nx)-b, 0, m['nx']-1); diff = H-h[a:a+m['nz'], b:b+m['nx']]; dz, dx = np.abs(np.arange(nz)-a-jj)*C, np.abs(np.arange(nx)-b-ii)*C; far = np.hypot(dx[None], dz[:, None]); s = np.clip(1-far/EASE, 0, 1); h = h+(diff[jj][:, ii]*np.exp(-far/40)+blur(diff, 6)[jj][:, ii]*(1-np.exp(-far/40)))*s*s*(3-2*s)
    # summits the surface model shows too low (summits.py), outside the core
    up = [q for q in summits.lifts(h, x0, z0, C, WATER) if not (m['x0']-q[3] < q[0] < m['x0']+m['nx']*C+q[3] and m['z0']-q[3] < q[1] < m['z0']+m['nz']*C+q[3])]
    for x, z, v, r, name, _ in up: h = h+v*summits.bump(np.hypot(gx-x, gz-z)/r)
    say(f'{len(up)} summits lifted: '+', '.join(f'{q[4]} {q[2]:.0f} m' for q in up[:8]))
    # rivers and lakes
    P = shapely.points(gx, gz); river = unary_union([area(e) for e in W if e['tags'].get('water') in ('river', 'harbour')]).buffer(0); parts = [q for q in shapely.get_parts(river)]; shapely.prepare(river); near = blur(cover([e for e in W if e['tags'].get('water') in ('river', 'harbour')], *box), 8) > 1e-4
    off = np.full(h.shape, 1e3); off[near] = shapely.distance(river, P[near]); k = np.clip((off-14)/66, 0, 1); k = k*k*(3-2*k); h = np.maximum(QUAY+(h-QUAY)*k, LOWEST); n = 0; keep = off < 14.1
    for e in W:
        if e['tags'].get('water') in ('river', 'harbour'): continue
        for p in shapely.get_parts(area(e)):
            if p.area < 1500: continue
            q = p.buffer(C*1.5); l, t, r, u = q.bounds; js, is_ = slice(max(int((t-z0)/C), 0), max(int((u-z0)/C)+2, 0)), slice(max(int((l-x0)/C), 0), max(int((r-x0)/C)+2, 0)); inside = shapely.contains(q, P[js, is_])
            if inside.any(): v = h[js, is_]; v[inside] = np.percentile(v[inside], 10); keep[js, is_] |= inside; n += 1
    houses = [area(e) for e in elements('b') if 'building' in e['tags'] and e['type'] != 'node']; rise = banks.rise(gx, gz, C, [p for p in houses if not p.is_empty], river)*np.clip(far/80-.3, 0, 1); h = h+rise
    h[a:a+m['nz'], b:b+m['nx']] = H; keep |= rise > .1
    for e in elements('p'):      # summits with a mapped height
        if e['tags'].get('natural') == 'peak' and num(e['tags'].get('ele')): x, z = proj(e['lat'], e['lon']); keep |= np.hypot(gx-x, gz-z) < 1.6*C
    keep[a:a+m['nz'], b:b+m['nx']] = True; h = grading.level(h, x0, z0, keep, say=say); h = crags.squeeze(h, x0, z0, keep); assert np.isfinite(h).all(); np.savez_compressed(DATA/'city_height.npz', h=h.astype(np.float32), x0=x0, z0=z0); say(f'{n} lakes levelled, heights {h.min():.1f} to {h.max():.1f} m, {(DATA/"city_height.npz").stat().st_size/1e6:.0f} MB')
    test(x0, z0, h, plain, a, b, m)


def test(x0, z0, h, plain, a, b, m):
    known = [(p['name'], p['lat'], p['lon'], p['asl'], 'runway') for p in json.loads((blocks.TOOLS/'altitude_check.json').read_text())['points']]+[(p['name'], p['lat'], p['lon'], p['asl'], 'street') for p in json.loads((blocks.TOOLS/'altitude.json').read_text())['streets']]
    known += [(e['tags'].get('name', 'survey point'), e['lat'], e['lon'], num(e['tags']['ele']), 'summit') for e in elements('p') if 'ele' in e['tags'] and num(e['tags']['ele']) and (e['tags'].get('natural') == 'peak' or e['tags'].get('man_made') == 'survey_point')]; R = {}
    for n, la, lo, z, kind in known:
        x, y = proj(la, lo); inner = blocks.CX0 < x < blocks.CX1 and blocks.CZ0 < y < blocks.CZ1; v = at(x0, z0, plain if kind == 'street' else h, la, lo)
        if v is not None and (kind == 'street' or not inner): R.setdefault(kind, []).append((v+WATER-z, n))
    for kind, r in R.items(): e = np.array([q[0] for q in r]); print(f'  {kind:7} {len(r):4} known heights: middle {np.median(e):+.1f} m, typical miss {np.median(abs(e)):.1f}, nine in ten within {np.percentile(abs(e), 90):.1f}; worst', [f'{n} {d:+.0f}' for d, n in sorted(r, key=lambda q: -abs(q[0]))[:6]])
    g = np.hypot(*np.gradient(h, C)); print('  slope of flat districts, middle / one place in a hundred:', ', '.join('%s %.1f / %.0f %%' % (n, *np.percentile(g[int((proj(la+.006, 0)[1]-z0)/C):int((proj(la-.006, 0)[1]-z0)/C), int((proj(0, lo-.01)[0]-x0)/C):int((proj(0, lo+.01)[0]-x0)/C)], [50, 99])*100) for n, la, lo in (('Terézváros (core)', 47.506, 19.07), ('Zugló', 47.512, 19.112), ('Kispest', 47.452, 19.145), ('Újpalota', 47.551, 19.135), ('Békásmegyer', 47.599, 19.052), ('Angyalföld', 47.542, 19.072), ('Csepel', 47.425, 19.07))))
    e = np.concatenate([h[a-1, b:b+m['nx']]-h[a, b:b+m['nx']], h[a+m['nz'], b:b+m['nx']]-h[a+m['nz']-1, b:b+m['nx']], h[a:a+m['nz'], b-1]-h[a:a+m['nz'], b], h[a:a+m['nz'], b+m['nx']]-h[a:a+m['nz'], b+m['nx']-1]]); print(f'  step at the edge of the core: 99 in 100 under {np.percentile(abs(e), 99):.1f} m per {C} m, worst {abs(e).max():.1f}')


if __name__ == '__main__': main()

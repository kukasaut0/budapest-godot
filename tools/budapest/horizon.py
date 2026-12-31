"""usage: horizon.py <osm_dir> <out_dir>   (after cityground.py; needs terrarium z11 tiles in <osm_dir>/dem11/<x>_<y>.png)
Low-detail land around the city, about 25 km in every direction. The city is the core and all blocks of blocks.py, whether built or not.
horizon.bin   heights: grid A (100 m, its lines run along the edges of the blocks), then grid B (240 m)
horizon_mask.bin   1 for the cells of A that a block or the core covers     horizon_skirt.bin   a strip that closes the edge of the city
shore.png     land 255, Danube 0, 10 m a pixel, whole city     horizon.png and out*: outskirts.py"""
import json, math, sys
from pathlib import Path
import numpy as np, shapely
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
import blocks, cityground, outskirts
SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2]); LAT0, LON0, R, WATER = 47.4975, 19.0550, 6378137.0, 97.0; t = {}
for f in (SRC/'dem11').glob('*.png'):
    a = np.asarray(Image.open(f).convert('RGB')).astype(float); t[tuple(map(int, f.stem.split('_')))] = a[..., 0]*256+a[..., 1]+a[..., 2]/256-32768
tx, ty = min(k[0] for k in t), min(k[1] for k in t); dem = np.zeros(((max(k[1] for k in t)-ty+1)*256, (max(k[0] for k in t)-tx+1)*256))
for (a, b), v in t.items(): dem[(b-ty)*256:(b-ty+1)*256, (a-tx)*256:(a-tx+1)*256] = v
def at(x, z, src=dem):
    lon = LON0+np.degrees(x/(R*math.cos(math.radians(LAT0)))); lat = LAT0+np.degrees(-z/R)
    px = np.clip(((lon+180)/360*2**11-tx)*256-.5, 0, dem.shape[1]-1.01); py = np.clip(((1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*2**11-ty)*256-.5, 0, dem.shape[0]-1.01)
    i, j = px.astype(int), py.astype(int); u, v = px-i, py-j; return (src[j, i]*(1-u)+src[j, i+1]*u)*(1-v)+(src[j+1, i]*(1-u)+src[j+1, i+1]*u)*v
def land(gx, gz): return np.maximum(at(gx, gz)-WATER, 4.5)
def on(X, Z, h, x, z):      # height on a mesh of triangles
    i = np.clip(np.searchsorted(X, x, 'right')-1, 0, len(X)-2); j = np.clip(np.searchsorted(Z, z, 'right')-1, 0, len(Z)-2); u = (x-X[i])/(X[i+1]-X[i]); v = (z-Z[j])/(Z[j+1]-Z[j]); a, b, c, d = h[j, i], h[j, i+1], h[j+1, i], h[j+1, i+1]
    return np.where(u+v <= 1, a+(b-a)*u+(c-a)*v, d+(c-d)*(1-u)+(b-d)*(1-v))
city = np.load(OUT/'city_height.npz'); H = city['h'].astype(float); HX, HZ = float(city['x0'])+np.arange(H.shape[1])*12.5, float(city['z0'])+np.arange(H.shape[0])*12.5
rects = [(blocks.CX0, blocks.CZ0, blocks.CX1, blocks.CZ1), *blocks.plan().values()]; area = shapely.union_all([shapely.box(*r) for r in rects]).buffer(.01).buffer(-.01); shapely.prepare(area)

# grid A: lines along all block edges, 100 m apart; round it PAD, where the measured city ground eases into the wide elevation data
PAD = np.array([100, 200, 300, 400, 520, 660, 820, 1000, 1200.])
def lines(k):
    c = sorted({r[k] for r in rects} | {r[k+2] for r in rects}); c = [v for i, v in enumerate(c) if i == 0 or v-c[i-1] > 1]; s = [np.linspace(a, b, round((b-a)/100)+1)[:-1] for a, b in zip(c, c[1:])]; return np.concatenate([c[0]-PAD[::-1], *s, [c[-1]], c[-1]+PAD])
xs, zs = lines(0), lines(1); n = len(PAD); gx, gz = np.meshgrid(xs, zs); near = on(HX, HZ, H, np.clip(gx, HX[0], HX[-1]), np.clip(gz, HZ[0], HZ[-1]))
out = np.maximum(np.maximum(xs[n]-gx, gx-xs[-n-1]), np.maximum(np.maximum(zs[n]-gz, gz-zs[-n-1]), 0)); k = np.clip((out-100)/900, 0, 1); k = k*k*(3-2*k); A = near*(1-k)+land(gx, gz)*k
mx, mz = np.meshgrid((xs[1:]+xs[:-1])/2, (zs[1:]+zs[:-1])/2); mask = shapely.contains_xy(area, mx, mz); mask.astype(np.uint8).tofile(OUT/'horizon_mask.bin')
# grid B: a little lower where it runs under A
S = 240.0; bx = np.arange(-25200, 25201, S); gx, gz = np.meshgrid(bx, bx); B = land(gx, gz); inner = np.maximum(np.maximum(xs[0]-gx, gx-xs[-1]), np.maximum(zs[0]-gz, gz-zs[-1])); B = np.where(inner < 0, B-14, B)
np.concatenate([A.ravel(), B.ravel()]).astype(np.float32).tofile(OUT/'horizon.bin')
strip = []
for ring in [r for p in shapely.get_parts(area) for r in (p.exterior, *p.interiors)]:
    q = shapely.get_coordinates(shapely.segmentize(ring, 12.5)); y = on(HX, HZ, H, q[:, 0], q[:, 1]); strip.append(np.column_stack([q[:-1, 0], y[:-1], q[:-1, 1], q[1:, 0], y[1:], q[1:, 1]]))
np.concatenate(strip).astype(np.float32).tofile(OUT/'horizon_skirt.bin')

# the Danube's outline for the water and for the land that is cut away over it
PX = 10.; r = [xs[n]-400, zs[n]-400]; W_, H_ = int((xs[-n-1]+400-r[0])/PX), int((zs[-n-1]+400-r[1])/PX); im = Image.new('L', (W_*2, H_*2), 255); d = ImageDraw.Draw(im); P = lambda ring: [((x-r[0])/PX*2, (z-r[1])/PX*2) for x, z in ring.coords]
for p in shapely.get_parts(shapely.union_all([cityground.area(e) for e in cityground.elements('a') if e['type'] != 'node' and e['tags'].get('natural') == 'water' and e['tags'].get('water') in ('river', 'harbour')])):
    if p.geom_type != 'Polygon': continue
    d.polygon(P(p.exterior), fill=0); [d.polygon(P(h), fill=255) for h in p.interiors]
im.resize((W_, H_), Image.BOX).save(OUT/'shore.png'); B_ = [*blocks.proj(47.625, 18.905), *blocks.proj(47.335, 19.355)]      # the box of mapdata.py: real houses are known inside it
json.dump(dict(xs=xs.round(2).tolist(), zs=zs.round(2).tolist(), bx=[float(bx[0]), S, len(bx)], hole=[xs[0]+300, zs[0]+300, xs[-1]-300, zs[-1]-300], shore=[r[0], r[1], W_*PX, H_*PX], known=[B_[0], B_[1], B_[2]-B_[0], B_[3]-B_[1]]), open(OUT/'horizon.json', 'w'))
def surface(x, z): return np.where((x > xs[0]) & (x < xs[-1]) & (z > zs[0]) & (z < zs[-1]), on(xs, zs, A, x, z), on(bx, bx, B, x, z))
a = outskirts.cover(SRC, OUT, at); outskirts.buildings(OUT, area, surface, a); print('horizon', A.shape, B.shape, 'cut out %.0f%% of A' % (mask.mean()*100), 'max %.0f m' % B.max())

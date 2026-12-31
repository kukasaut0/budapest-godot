"""Fields, orchards, vineyards and allotments in the ground picture. Called by landuse.under(); rows() gives the trees of orchards their places in landuse.trees().
Mapped: the outlines, for a few the crop. Measured from space: what grew where in 2026 (crops.py, crops.npz). Guessed: that the rows follow the longest side, the tracks of the tractors 24 m apart;
where the satellite's map does not reach, also into which strips a large field is divided and what grows on each.
Everything is reckoned from places in the world, so two blocks that share a field paint the same."""
import functools, math
from pathlib import Path
import numpy as np, shapely
from PIL import Image
#       colour, contrast of the tractor tracks, share
CROPS = dict(wheat=((186, 168, 120), .90, 20), stubble=((180, 162, 118), .94, 12), maize=((90, 112, 62), .92, 18), sunflower=((134, 136, 76), .92, 11), alfalfa=((102, 126, 72), .95, 11), ploughed=((122, 104, 84), .97, 9), harrowed=((146, 124, 96), .97, 7), barley=((180, 165, 118), .92, 5), fallow=((130, 136, 84), 1., 7))
ALPHA = dict(wheat=253, barley=251, maize=249, sunflower=247, stubble=245, ploughed=241, harrowed=241)      # nature.gd and terrain.gdshader read from the picture's alpha what stands there; reeds 243 (landuse.py)
KINDS = ('farmland', 'orchard', 'vineyard', 'allotments'); NAMES = list(CROPS); SHARE = np.cumsum([CROPS[k][2] for k in NAMES])/100.
TAGS = {'corn': 'maize', 'maize': 'maize', 'wheat': 'wheat', 'sunflower': 'sunflower', 'grass': 'alfalfa', 'barley': 'barley'}

SEEN = Path(__file__).resolve().parents[3]/'budapest_source'/'city'/'osm'/'crops.npz'; ORDER = ('fallow', 'wheat', 'barley', 'sunflower', 'maize', 'alfalfa', 'ploughed')      # KINDS in crops.py
@functools.lru_cache(None)
def seen():
    if not SEEN.exists(): return None
    q = np.load(SEEN); return np.concatenate([q['p'], q['light'][None]]).astype(np.float32), float(q['x0']), float(q['z0']), float(q['step'])
def grown(x, z):
    """what the satellite saw growing at these places: number of the crop in NAMES (-1 unknown), and how clearly it beats the next one (0 on the border of two fields); brightness of the place"""
    g = seen()
    if g is None: return np.full(x.shape, -1), np.ones(x.shape), np.ones(x.shape)
    P, x0, z0, s = g; u, v = (x-x0)/s, (z-z0)/s; i, j = np.floor(v).astype(int).clip(0, P.shape[1]-2), np.floor(u).astype(int).clip(0, P.shape[2]-2); a, b = (v-i).clip(0, 1), (u-j).clip(0, 1)
    q = P[:, i, j]*(1-a)*(1-b)+P[:, i, j+1]*(1-a)*b+P[:, i+1, j]*a*(1-b)+P[:, i+1, j+1]*a*b; light = q[-1]/100.; q = q[:-1]; o = np.sort(q, 0); n = np.array([NAMES.index(k) for k in ORDER])[q.argmax(0)]; return np.where(o[-1] > 60, n, -1), (o[-1]-o[-2])/255., np.where(light < .1, 1., np.where(n == NAMES.index('fallow'), 1+(light-1)*.25, light))      # grass has its own seasons


def hashed(a, b, n):
    """[0, 1) for whole numbers a, b"""
    v = (np.asarray(a, np.int64)*73856093 ^ np.asarray(b, np.int64)*19349663 ^ int(n) % 65536*834927) & 0xffffffff; v = (v ^ v >> 13)*1274126177 & 0xffffffff; v = ((v ^ v >> 16) & 0x7fffffff)*2654435761 & 0xffffffff; return (v >> 8)/16777216.


def noise(x, z, s, n):
    x, z = x/s, z/s; i, j = np.floor(x), np.floor(z); u, v = x-i, z-j; u, v = u*u*(3-2*u), v*v*(3-2*v); i, j = i.astype(np.int64), j.astype(np.int64)
    return (hashed(i, j, n)*(1-u)+hashed(i+1, j, n)*u)*(1-v)+(hashed(i, j+1, n)*(1-u)+hashed(i+1, j+1, n)*u)*v


def heading(p):
    """direction of the longest side"""
    p = max(shapely.get_parts(p), key=lambda q: q.area); c = np.asarray(shapely.simplify(p, 3).exterior.coords); e = np.diff(c, axis=0); k = int(np.argmax(np.hypot(*e.T))); d = e[k]/max(np.hypot(*e[k]), 1e-6); return d if d[0] > 0 else -d


def window(land, im, p):
    """pixels of the picture inside p: slices, mask, world coordinates of their middles"""
    M = land.M; a, b, c, e = p.bounds; i0, i1 = max(int((a-land.x0)/M), 0), min(int((c-land.x0)/M)+2, im.size[0]); j0, j1 = max(int((b-land.z0)/M), 0), min(int((e-land.z0)/M)+2, im.size[1])
    if i1 <= i0 or j1 <= j0: return None
    x, z = np.meshgrid(land.x0+(np.arange(i0, i1)+.5)*M, land.z0+(np.arange(j0, j1)+.5)*M); return (i0, j0, i1, j1), shapely.contains_xy(p, x, z), x, z


def strips(v, wide, i):
    """number of the strip and distance to its nearer side; strips of 0.6 to 1.4 times this width"""
    k = np.floor(v/wide).astype(np.int64); lo = (k+.4*hashed(k, i, 3)-.2)*wide; k = np.where(v < lo, k-1, k); lo = (k+.4*hashed(k, i, 3)-.2)*wide; hi = (k+1+.4*hashed(k+1, i, 3)-.2)*wide
    k = np.where(v >= hi, k+1, k); lo = (k+.4*hashed(k, i, 3)-.2)*wide; hi = (k+1+.4*hashed(k+1, i, 3)-.2)*wide; return k, np.minimum(v-lo, hi-v)


def paint(land, im, p, t, i):
    w = window(land, im, p); alpha = None
    if w is None: return
    box, m, x, z = w
    if not m.any(): return
    d, area = land.heads[i]; u, v = x*d[0]+z*d[1], z*d[0]-x*d[1]; kind = t.get('landuse'); M = land.M; n0 = abs(i) % 100003
    if kind == 'farmland':
        wide = 1e6 if area < 40000 else 45.+75.*hashed(n0, 1, 1) if area < 400000 else 80.+130.*hashed(n0, 1, 1); long_ = 1e6 if area < 150000 else 420.+300.*hashed(n0, 2, 1)
        a, ea = strips(v, wide, n0); b, eb = strips(u+37.*(a % 5), long_, n0+1); r = hashed(a*31+b, n0, 5); k = np.searchsorted(SHARE, r, side='right').clip(0, len(NAMES)-1)
        n, clear, light = grown(x, z); k = np.where(n >= 0, n, k); edge = np.where(n >= 0, clear*30., np.minimum(ea, eb))      # over 20 to 40 m the certainty rises from 0 to 1
        if t.get('crop') in TAGS: k[:] = NAMES.index(TAGS[t['crop']])
        c = np.array([CROPS[q][0] for q in NAMES], float)[k]; tr = np.array([CROPS[q][1] for q in NAMES])[k]
        side = np.abs((v+12*r) % 24.-12.); track = np.where(side < M*.75, tr, 1.); track = np.where(eb < 14, 1., track)      # turning ground at the ends
        c = c*(track*np.where(eb < 14, .96, 1.)*light*(.94+.12*noise(x, z, 55., 11))*(.95+.10*noise(u, v*5., 60., 12))*(.965+.07*hashed(np.floor(v/3).astype(np.int64), n0, 9)))[..., None]
        c = np.where((edge < 1.6)[..., None], np.array((108, 122, 70.))*(.85+.3*noise(x, z, 9., 13))[..., None], c)      # weeds along the boundary
        alpha = np.where(edge < 1.6, 255., np.array([ALPHA.get(q, 255.) for q in NAMES])[k])
    elif kind == 'vineyard':
        c = np.where((v % 3. < 1.5)[..., None], (92., 112., 56.), (142., 132., 98.))*(.9+.2*noise(x, z, 20., 11))[..., None]
    elif kind == 'orchard':
        c = np.where((v % 7.5 < 2.2)[..., None], (126., 122., 84.), (106., 128., 68.))*(.88+.24*noise(x, z, 18., 11))[..., None]
    else:      # allotments: plots of about 11 by 26 m with beds, lawns, bare earth and a path between every second row
        a, ea = strips(u, 11., n0); b = np.floor(v/27.).astype(np.int64); eb = v-b*27.; r = hashed(a, b, n0); g = np.array([(104, 128, 68), (96, 118, 60), (118, 130, 80), (134, 118, 90), (112, 122, 72)], float)[(r*4.99).astype(int)]; bed = hashed(np.floor(u/3.5).astype(np.int64), np.floor(v/7.).astype(np.int64), n0+4)
        c = np.where((bed > .72)[..., None], (124., 104., 80.), np.where((bed < .16)[..., None], (84., 108., 52.), g))*(.88+.24*noise(x, z, 6., 11))[..., None]; c = np.where(((ea < .9) | (b % 2 == 0) & (eb < 2.6))[..., None], np.where((b % 2 == 0) & (eb < 2.6), 1., .82)[..., None]*np.array((140., 132., 104.)), c)
    q = np.asarray(im.crop(box)).copy(); q[m] = np.concatenate([np.clip(c[m], 0, 255), np.full((int(m.sum()), 1), 255.) if alpha is None else alpha[m][:, None]], 1).astype(np.uint8); im.paste(Image.fromarray(q), box[:2])


def vines(land, clear):
    """rows of vines, 3 m apart as they are painted; clear: where none may stand"""
    out = []
    for p, t, i in land.E:
        if t.get('landuse') != 'vineyard' or i not in land.heads: continue
        d = np.asarray(land.heads[i][0]); q = p.intersection(land.g['WORLD']).buffer(-1.5)
        if q.is_empty: continue
        q = q.difference(clear); c = shapely.get_coordinates(q)
        if not len(c): continue
        u, v = c @ d, c[:, 1]*d[0]-c[:, 0]*d[1]; n = np.array((-d[1], d[0]))
        L = [shapely.LineString([d*(u.min()-1)+n*w, d*(u.max()+1)+n*w]) for w in np.arange(math.floor(v.min()/3), v.max()/3+1)*3+.75]
        out += [l for l in shapely.get_parts(shapely.intersection(np.array(L, object), q)) if l.geom_type == 'LineString' and l.length > 4]
    return out


def rows(land, p, i, along=8., across=7.5):
    """places of the trees of an orchard"""
    d, _ = land.heads[i]; c = np.asarray(p.envelope.exterior.coords); u, v = c @ d, c[:, 1]*d[0]-c[:, 0]*d[1]; U, V = np.meshgrid(np.arange(math.floor(u.min()/along), u.max()/along)*along, (np.arange(math.floor(v.min()/across), v.max()/across)+.15)*across)
    P = np.column_stack([(U*d[0]-V*d[1]).ravel(), (U*d[1]+V*d[0]).ravel()]); P = P[shapely.contains_xy(p, P)]; k = np.round(P*2).astype(np.int64); ok = hashed(k[:, 0], k[:, 1], 21) > .12; P, k = P[ok], k[ok]; return P+np.column_stack([hashed(k[:, 0], k[:, 1], 22), hashed(k[:, 0], k[:, 1], 23)])*.8-.4

"""What grew in the fields in 2026, read from the course of the year that the satellite Sentinel-2 saw -> ../budapest_source/city/osm/crops.npz, used by fields.py.
  python crops.py      reads ../budapest_source/city/sentinel/year/2026-*/B02.npz B03.npz B04.npz B08.npz (20 m, satellite.py)
Contains the brightness of each place too (hollows, sand, thin spots). Cereals are green in April and dry by the end of June, sunflowers green only from June and dry in August, maize green until September, lucerne green all summer; bare soil never. The rest is fallow or meadow.
Contains modified Copernicus Sentinel data 2026."""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy import ndimage
import satellite
ROOT = Path(__file__).resolve().parents[2]; CITY = ROOT.parent/'budapest_source'/'city'; KINDS = ('fallow', 'wheat', 'barley', 'sunflower', 'maize', 'alfalfa', 'ploughed'); STEP = 20.
def grid(x, z):
    """world coordinates -> UTM zone 34, for whole arrays"""
    la, lo = np.radians(47.4975-np.degrees(z/6378137.)), np.radians(19.055+np.degrees(x/(6378137.*math.cos(math.radians(47.4975)))))-math.radians(21); f = 1/298.257223563; n = f/(2-f); r = 2*math.sqrt(n)/(1+n)
    s = np.sinh(np.arctanh(np.sin(la))-r*np.arctanh(r*np.sin(la))); X, Y = np.arctan2(s, np.cos(lo)), np.arctanh(np.sin(lo)/np.hypot(1, s)); A = 6378137./(1+n)*(1+n*n/4+n**4/64); c = (n/2-2*n*n/3+5*n**3/16, 13*n*n/48-3*n**3/5, 61*n**3/240)
    return 500000+.9996*A*(Y+sum(q*np.cos(2*(i+1)*X)*np.sinh(2*(i+1)*Y) for i, q in enumerate(c))), .9996*A*(X+sum(q*np.sin(2*(i+1)*X)*np.cosh(2*(i+1)*Y) for i, q in enumerate(c)))
def series():
    D = sorted(p for p in (CITY/'sentinel'/'year').glob('2026-*') if (p/'B08.npz').exists()); f = lambda p: np.load(p)['a'].astype('f4')*1e-4-.1; N, R = (np.stack([f(d/f'{b}.npz') for d in D]) for b in ('B08', 'B04')); q = np.load(D[0]/'B04.npz')
    return [d.name[5:] for d in D], np.where(R < -.099, np.nan, np.clip((N-R)/np.maximum(N+R, .03), -.2, 1)), float(q['x0']), float(q['y1']), D
# mean course of the year (how green, NDVI) of twelve groups into which the fields fell by themselves, and what each must be
DAYS = ('03-07', '04-08', '05-03', '05-26', '06-25', '07-29', '08-14', '09-28', '10-28', '11-14')
COURSE = [(1, .50, .72, .67, .59, .25, .18, .17, .16, .21, .31), (1, .66, .86, .81, .71, .25, .17, .16, .13, .22, .34), (1, .33, .53, .61, .59, .21, .16, .16, .08, .19, .31), (1, .30, .33, .38, .53, .40, .26, .23, .21, .24, .29),
    (3, .23, .24, .20, .27, .56, .41, .29, .21, .20, .25), (4, .29, .26, .24, .34, .65, .62, .50, .33, .25, .29), (5, .47, .67, .74, .77, .79, .64, .62, .64, .58, .56), (5, .29, .26, .29, .49, .48, .60, .67, .70, .64, .60),
    (6, .23, .24, .22, .27, .29, .24, .22, .19, .20, .23), (0, .47, .54, .40, .37, .31, .25, .23, .23, .28, .42), (0, .40, .55, .53, .58, .45, .32, .29, .19, .36, .45), (0, .58, .72, .61, .49, .36, .27, .24, .21, .39, .57)]
def kinds(day, V, w, june):
    """number of the kind (KINDS) for each point inside the fields w: the nearest course, but neighbours decide together; june: brightness on 25 June, when barley was cut and wheat was not"""
    V = np.stack([V[day.index(d)] for d in DAYS]); cost = np.stack([np.nanmean((V-np.array(c[1:], 'f4')[:, None, None])**2, 0)*len(DAYS) for c in COURSE]); cost = np.stack([cost[[i for i, c in enumerate(COURSE) if c[0] == k]].min(0) if any(c[0] == k for c in COURSE) else np.full(V.shape[1:], 9.) for k in range(len(KINDS))])
    near = np.array([[.7, 1, .7], [1, 0, 1], [.7, 1, .7]]); k = cost.argmin(0)
    for _ in range(12):
        same = np.stack([ndimage.convolve(((k == i) & w).astype('f4'), near, mode='constant') for i in range(len(KINDS))]); k = (cost-.045*same).argmin(0)
    bright = ndimage.median_filter(june, 9); return np.where((k == 1) & (bright > .115), 2, k).astype(np.uint8)
def main():
    day, V, x0, y1, D = series(); field = np.load(CITY/'sentinel'/'masks.npz')['field']; w = ndimage.binary_erosion(field)
    f = lambda p: np.load(p)['a'].astype('f4')*1e-4-.1; T = satellite.bands(); print('ha and colour (red green blue, thousandths) on', ' '.join(day))
    C = [np.stack([f(d/f'{b}.npz') for b in ('B04', 'B03', 'B02')], -1) for d in D]; C = [np.where((c[..., :1] < -.099), np.nan, np.clip(c, .002, 1)@T.T) for c in C]      # nothing where the satellite's strip ends
    k = kinds(day, V, field, C[day.index('06-25')][..., 1])
    for i, n in enumerate(KINDS): m = w & (k == i); print(f'{n:10s}{m.sum()*.04:6.0f}  '+'  '.join('%3d %3d %3d' % tuple(np.nanmedian(c[m], 0)*1000) for c in C) if m.any() else n)
    # wet hollows, sandy ridges, thin places: brightness against the mean of the crop, over the days from late June to September
    L = np.zeros(k.shape, 'f4'); late = [C[day.index(d)][..., 1] for d in ('06-25', '07-29', '08-14', '09-28')]
    for i in range(len(KINDS)):
        m = w & (k == i)
        if m.any(): L[k == i] = np.nan_to_num(np.nanmean([np.log(np.maximum(c[k == i], .01)/np.nanmedian(c[m])) for c in late if np.isfinite(c[m]).any()], 0))
    q = ndimage.gaussian_filter(w.astype('f4'), .7); L = np.exp((ndimage.gaussian_filter(L*w, .7)/np.maximum(q, .05)).clip(-.35, .35)); P = np.stack([ndimage.gaussian_filter((k == i).astype('f4'), .5) for i in range(len(KINDS))])
    m = json.loads((ROOT/'data'/'city_box.json').read_text()) if (ROOT/'data'/'city_box.json').exists() else dict(x0=-17500., z0=-13000., x1=22500., z1=17500.)
    X, Z = np.arange(m['x0'], m['x1'], STEP), np.arange(m['z0'], m['z1'], STEP); gx, gz = np.meshgrid(X, Z); e, n = grid(gx, gz); at = [(y1-n)/20-.5, (e-x0)/20-.5]; known = (at[0] > 0) & (at[0] < k.shape[0]-1) & (at[1] > 0) & (at[1] < k.shape[1]-1)
    Q = np.stack([ndimage.map_coordinates(p, at, order=1) for p in P])*known; near = ndimage.binary_dilation(ndimage.map_coordinates(np.load(CITY/'sentinel'/'masks.npz')['field'].astype('f4'), at, order=1) > .3, iterations=3); light = np.where(near, ndimage.map_coordinates(L, at, order=1, cval=1.), 1.); np.savez_compressed(CITY/'osm'/'crops.npz', p=(np.clip(Q, 0, 1)*255*near).astype(np.uint8), light=(light*100).round().astype(np.uint8), x0=m['x0'], z0=m['z0'], step=STEP)
    print('fields map', Q.shape, (CITY/'osm'/'crops.npz').stat().st_size//1024, 'KB'); return k
if __name__ == '__main__': main()

"""How much of the sky the houses hide from the ground of streets, courts and squares: python tools/budapest/skylight.py  (after the core and the blocks)
Worked out from the outlines and heights of all buildings: at a point every 2.5 m, in 16 directions, how high the houses rise up to 70 m away. The ground counts as level.
city/sky/<x>_<z>.png: one square kilometre, 400 x 400, grey = how high the houses round it rise (metres x 5), alpha = share of the sky they hide,
times 0.72, for light walls give some of it back (estimate).
city/sky/far.png: the whole city every 12.5 m; city/sky/info.json: where it lies. nature.gd lays the crowns of the trees over it, under_crowns() and street_wall() in night.gdshaderinc read it."""
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT/'city'/'sky'
KM, C = 1000, 2.5; N = int(KM/C); FAR = 5; M = 30      # M: cells beyond the edge, 75 m
WAY = [(np.sin(a), np.cos(a)) for a in np.arange(16)*np.pi/8]; REACH = (2.5, 5., 7.5, 10., 13., 17., 22., 28., 36., 46., 58., 70.)
SQUARES = {}; BACK = .72


def houses():
    """{square: [(height, rings)]}, every house also in the squares it lies near"""
    out = {}
    for f in [ROOT/'data'/'buildings.json', *sorted((ROOT/'data'/'blocks').glob('*/buildings.json'))]:
        for b in json.loads(f.read_text()):
            if b['h'] < 2.2 or not b['r'] or len(b['r'][0]) < 6: continue
            a = np.array(b['r'][0], float).reshape(-1, 2); (x0, z0), (x1, z1) = a.min(0)-M*C, a.max(0)+M*C; q = (b['h']+(b.get('rh') or 0)*.5, b['r'])
            for i in range(int(x0//KM), int(x1//KM)+1):
                for j in range(int(z0//KM), int(z1//KM)+1): out.setdefault((i, j), []).append(q)
    return out
def square(k):
    n = N+2*M; ox, oz = k[0]*KM-M*C, k[1]*KM-M*C; im = Image.new('F', (n, n)); d = ImageDraw.Draw(im); px = lambda r: [((x-ox)/C-.5, (z-oz)/C-.5) for x, z in zip(r[::2], r[1::2])]
    for h, R in sorted(SQUARES[k], key=lambda q: (len(q[1]) < 2, q[0])):      # houses with courts first, for others may stand in the courts
        d.polygon(px(R[0]), fill=h)
        for r in R[1:]:
            if len(r) > 5: d.polygon(px(r), fill=0)
    H = np.asarray(im); i = slice(M, M+N); see = np.zeros((N, N), np.float32); top = see.copy(); free = H[i, i] <= 0
    for sx, sz in WAY:
        t, h = np.zeros((N, N), np.float32), np.zeros((N, N), np.float32)
        for r in REACH:
            a, b = round(sz*r/C), round(sx*r/C); q = H[M+a:M+a+N, M+b:M+b+N]; u = q/r; m = u > t; t[m] = u[m]; h[m] = q[m]
        s = t*t/(1+t*t); see += s; top += h*s
    top = np.where(see > .01, top/np.maximum(see, .01), 0); see /= len(WAY)
    for _ in range(3):      # under the walls the values of the street beside them go on, so that nothing brighter shines through at their foot
        w = np.zeros((N, N), np.float32); a, b = w.copy(), w.copy()
        for y, x in ((0, 1), (0, -1), (1, 0), (-1, 0)): f = np.roll(free, (y, x), (0, 1)); w += f; a += f*np.roll(see, (y, x), (0, 1)); b += f*np.roll(top, (y, x), (0, 1))
        m = ~free & (w > 0); see[m] = a[m]/w[m]; top[m] = b[m]/w[m]; free = free | m
    see[~free] = 0; p = np.dstack([np.clip(top*5, 0, 255), np.clip(see*BACK*255, 0, 255)]).astype(np.uint8); Image.fromarray(p, 'LA').save(OUT/f'{k[0]}_{k[1]}.png', compress_level=6)
    q = p.reshape(N//FAR, FAR, N//FAR, FAR, 2).astype(float); m = free.reshape(N//FAR, FAR, N//FAR, FAR); w = np.maximum(m.sum((1, 3)), 1)
    return k, np.dstack([(q[..., c]*m).sum((1, 3))/w for c in (0, 1)]).astype(np.uint8), float(see[H[i, i] <= 0].mean())
def main():
    """does nothing if no building and no rule has changed since the last time"""
    import hashlib, multiprocessing
    F = [ROOT/'data'/'buildings.json', *sorted((ROOT/'data'/'blocks').glob('*/buildings.json'))]; key = hashlib.md5(repr([(str(f.relative_to(ROOT)), f.stat().st_size, f.stat().st_mtime_ns) for f in F]).encode()+Path(__file__).read_bytes()).hexdigest(); info = OUT/'info.json'
    if info.exists() and json.loads(info.read_text()).get('key') == key: print('sky light: up to date'); return
    t0 = time.time(); OUT.mkdir(parents=True, exist_ok=True); SQUARES.update(houses()); t1 = time.time()
    with ProcessPoolExecutor(6, mp_context=multiprocessing.get_context('fork')) as ex: got = list(ex.map(square, sorted(SQUARES), chunksize=4))
    for p in OUT.glob('*_*.png'):
        if tuple(int(v) for v in p.stem.split('_')) not in SQUARES: p.unlink()
    K = np.array([k for k, *_ in got]); lo, hi = K.min(0), K.max(0)+1; n = N//FAR; far = np.zeros((*((hi-lo)[::-1]*n), 2), np.uint8)
    for (x, z), p, _ in got: a, b = (z-lo[1])*n, (x-lo[0])*n; far[a:a+n, b:b+n] = p
    Image.fromarray(far, 'LA').save(OUT/'far.png'); (OUT/'info.json').write_text(json.dumps(dict(rect=[int(v) for v in (*(lo*KM), *((hi-lo)*KM))], km=KM, cell=C, key=key)))
    s = np.array([v for *_, v in got]); print(f'sky light: {len(got)} squares, open ground sees {100-100*np.median(s):.0f} % of the sky, in the densest {100-100*s.max():.0f} %; {t1-t0:.0f}+{time.time()-t1:.0f} s, {sum(p.stat().st_size for p in OUT.glob("*.png"))/1e6:.0f} MB, far {far.shape[1]} x {far.shape[0]}')
if __name__ == '__main__': main()

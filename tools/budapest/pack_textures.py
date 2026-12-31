"""Turn the downloaded CC0 sets into the packed maps the shaders use. usage: pack_textures.py <sets_dir> <data/tex>
Facade layers are neutral masters (mean 0.72 linear) so each building's paint colour can tint them."""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
lin = lambda a: np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)
srgb = lambda a: np.where(a <= .0031308, a*12.92, 1.055*np.clip(a, 0, None)**(1/2.4)-.055)
def m(n, k, size, dflt=None):
    p = src/n/f'{n}_{k}.jpg'
    if not p.exists(): return np.full((size, size, 3), dflt, np.float32)
    return np.asarray(Image.open(p).convert('RGB').resize((size, size), Image.LANCZOS), np.float32)/255
def save(a, name): Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8)).save(out/name)
# order fixed by building_facade.gdshader; (set, saturation kept, contrast)
FACADE = [('Plaster001', .15, 1.5), ('PaintedPlaster017', .1, 1.5), ('Bricks105', .35, .9), ('CorrugatedSteel005', .1, .8), ('CorrugatedSteel007A', .1, .8), ('Metal032', 0, 1),
          ('Plaster003', .1, 1), ('CorrugatedSteel007A', .1, .7), ('Concrete034', .1, 1), ('Tiles040', .1, .7), ('Terrazzo005', .1, .3)]
def facade(i):
    n, sat, con = FACADE[i]; N = 1024
    a = lin(m(n, 'Color', N)); g = a.mean(2, keepdims=True); a = g+(a-g)*sat
    nm = m(n, 'NormalGL', N); r = m(n, 'Roughness', N, .8)[..., 0]; ao = m(n, 'AmbientOcclusion', N, 1)[..., 0]; me = m(n, 'Metalness', N, 0)[..., 0]*.4
    if i == 3: me = me*0
    a = np.clip(1+(a/a.mean()-1)*con, .05, 1.38)
    if i == 8:   # cut-stone courses: 4 rows, alternate joints
        y, x = np.mgrid[0:N, 0:N]/N; row = np.floor(y*4); fy = np.minimum(y*4 % 1, 1-y*4 % 1)/4; u = (x*2+.5*(row % 2)) % 1; fx = np.minimum(u, 1-u)/2
        j = 1-np.clip((np.minimum(fx, fy)-.004)/.006, 0, 1); block = np.sin(np.floor(x*2+.5*(row % 2)) % 2*37+row*91)*.05
        a = a*(1+block-.45*j)[..., None]; ao = ao*(1-.6*j)
        gy, gx = np.gradient(-j*6); nm = np.stack([nm[..., 0]-gx*.5, nm[..., 1]+gy*.5, nm[..., 2]], 2)
    a = np.clip(a*.72/a.mean(), 0, 1); save(srgb(a), f'f{i:02}_a.png'); save(nm, f'f{i:02}_n.png'); save(np.stack([ao, r, me], 2), f'f{i:02}_o.png'); return FACADE[i]
# surface sets: albedo relative to its mean (stored /2.5, linear->srgb), alpha = roughness
SURF = dict(rooftile='RoofingTiles014A', roofslate='RoofingTiles013A', asphalt='Asphalt025C', asphalt2='Asphalt033', slab='PavingStones128', sett='PavingStones150', cobble='PavingStones070', grass='Grass004', forest='ScatteredLeaves008', soil='Ground037', plaster='Concrete034', bark='Bark012')
def surf(k):
    n = SURF[k]; N = 512 if k in ('plaster', 'bark') else 1024
    a = lin(m(n, 'Color', N)); a = a/a.mean((0, 1)); r = m(n, 'Roughness', N, .85)[..., :1]
    save(np.concatenate([srgb(np.clip(a/2.5, 0, 1)), r], 2), f's_{k}_a.png'); save(m(n, 'NormalGL', N), f's_{k}_n.png'); return k, n
rng = np.random.default_rng(3)
def cloud(s):   # tileable 1/f noise
    f = np.hypot(np.fft.fftfreq(512)[:, None], np.fft.fftfreq(512)[None]); f[0, 0] = 1
    a = np.fft.ifft2(np.fft.fft2(s)*f**-1.25).real; return np.clip(.5+(a-a.mean())/a.std()*.17, 0, 1)
save(np.stack([cloud(rng.standard_normal((512, 512))) for _ in range(3)], 2), 'grime.png')
def leaf(i):    # leaf-cluster card: many single leaves (or needle twigs) composited onto one transparent square
    k, cols, rows, n, z = [('LeafSet024', 3, 3, 150, .17), ('LeafSet023', 2, 3, 130, .17), ('LeafSet022', 3, 2, 140, .17), ('LeafSet019', 1, 3, 26, .75)][i]; N = 512; r = np.random.default_rng(i)
    c = m(k, 'Color', 1024); o = m(k, 'Opacity', 1024, 1)[..., :1]; A = Image.fromarray((np.concatenate([c, o], 2)*255).astype(np.uint8)); im = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    for j in range(n):
        a, b = r.integers(cols), r.integers(rows); W, H = 1024//cols, 1024//rows; q = A.crop((a*W, b*H, (a+1)*W, (b+1)*H)); s = z*N*r.uniform(.7, 1.15)/max(W, H); q = q.resize((max(int(W*s), 1), max(int(H*s), 1)), Image.LANCZOS)
        sh = .45+.55*j/n; e = np.asarray(q).copy().astype(float); e[..., :3] *= sh; q = Image.fromarray(e.astype(np.uint8)).rotate(r.uniform(0, 360), expand=True, resample=Image.BICUBIC)
        t = r.uniform(0, 6.283); d = r.uniform(0, 1)**.6*N*(.5-z*.42); im.alpha_composite(q, (int(np.clip(N/2+d*np.cos(t)-q.width/2, 0, N-q.width)), int(np.clip(N/2+d*np.sin(t)-q.height/2, 0, N-q.height))))
    e = np.asarray(im).astype(float)/255; mean = (e[..., :3]*e[..., 3:]).sum((0, 1))/e[..., 3].sum(); e[..., :3] = e[..., :3]*e[..., 3:]+mean*(1-e[..., 3:]); save(e, f'leaf{i}.png'); return k
with ThreadPoolExecutor(5) as ex:
    print(list(ex.map(facade, range(11)))); print(list(ex.map(surf, SURF))); print(list(ex.map(leaf, range(4))))

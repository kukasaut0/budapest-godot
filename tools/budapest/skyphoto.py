"""Clouds out of real HDR photographs of the sky (Poly Haven, CC0), for cloud_photo.gdshader, which lights them anew by the sun of the game.
  skyphoto.py <file.hdr> <name>   -> data/sky/<name>.png (red: how opaque the cloud is, green: how bright it is among its neighbours) and <name>.json
Picture: x = direction from the photographed sun, clockwise; y = height above the horizon, more rows near the horizon (as in cloud_paint.gdshader).
A pixel is (1 - a) sky + a cloud. Cloud is white, so blue minus red comes from the sky alone: a = 1 - (B - k R) / (the same of a clear sky there)."""
import json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image

W, H = 6144, 1024


def read_hdr(path):
    """the upper half of a Radiance picture"""
    b = Path(path).read_bytes(); i = b.index(b'\n\n')+2; j = b.index(b'\n', i); s = b[i:j].split(); h, w = int(s[1]), int(s[3]); assert s[0] == b'-Y' and s[2] == b'+X' and 0 < w <= 16384 and h*2 == w
    p = j+1; out = np.empty((h//2, 4, w), np.uint8)
    for y in range(h//2):
        assert b[p] == 2 and b[p+1] == 2; p += 4
        for c in range(4):
            x = 0; row = out[y, c]
            while x < w:
                n = b[p]
                if n > 128: row[x:x+n-128] = b[p+1]; x += n-128; p += 2
                else: row[x:x+n] = np.frombuffer(b, np.uint8, n, p+1); x += n; p += n+1
    m = out.transpose(0, 2, 1); e = np.ldexp(np.float32(1), m[..., 3].astype(np.int32)-136); return m[..., :3].astype(np.float32)*e[..., None]


def main(src, name):
    im = read_hdr(src); h, w = im.shape[:2]; lum = im.mean(2)
    y, x = np.unravel_index(np.argmax(nd.uniform_filter(np.minimum(lum, np.percentile(lum, 99.99)), 15, mode=('nearest', 'wrap'))), lum.shape); sun = (1-(y+.5)/h)*np.pi/2
    # into the layout of the game, the sun at x = 0
    q = (np.arange(H)+.5)/H; ty = (1-q*q)*h-.5; tx = ((np.arange(W)+.5)/W*w+x-.5) % w; g = np.meshgrid(ty, tx, indexing='ij')
    im = np.stack([nd.map_coordinates(im[..., c], g, order=1, mode='grid-wrap') for c in range(3)], 2); R, G, B = im[..., 0], im[..., 1], im[..., 2]; lum = im.mean(2)
    az = (np.arange(W)+.5)/W*2*np.pi; el = q*q*np.pi/2; A, L = np.meshgrid(az, el); cs = np.sin(L)*np.sin(sun)+np.cos(L)*np.cos(sun)*np.cos(A)
    ratio = B/np.maximum(R, 1e-6); k = float(np.percentile(ratio[(L > .2) & (cs < .95)], 1.5)); D = np.maximum(B-k*R, 1e-5)
    # clear sky: the upper envelope of ln D as a smooth function of height and angle to the sun
    st = (slice(None, None, 8), slice(None, None, 16)); s, c = np.sin(L), cs
    def basis(s, c): r = np.sqrt(s); return np.stack([np.ones_like(s), r, s, s*s, c, c*c, c**4, np.maximum(c, 0)**16, s*c, r*c, s*c*c], -1)
    ok = (cs[st] < .985) & (L[st] > .035); X = basis(s[st], c[st])[ok]; Y = np.log(D[st])[ok]; wt = np.ones(len(Y)); reg = np.eye(X.shape[1])*len(Y)*1e-5
    for _ in range(40): cf = np.linalg.solve((X*wt[:, None]).T @ X+reg, (X*wt[:, None]).T @ Y); wt = np.where(Y > X @ cf, .96, .04)
    clear = np.exp(basis(s, c) @ cf); a = 1-D/clear
    # grey undersides scatter some blue: there the ratio of the colours tells more than their difference
    lr = np.log(np.maximum(ratio, 1e-3)/k); Y = lr[st][ok]; wt = np.ones(len(Y))
    for _ in range(40): cf = np.linalg.solve((X*wt[:, None]).T @ X+reg, (X*wt[:, None]).T @ Y); wt = np.where(Y > X @ cf, .93, .07)
    a = np.maximum(a, 1-lr/np.maximum(basis(s, c) @ cf, .15))
    wide = np.clip(1/np.maximum(np.cos(L[:, :1]), .02)*2, 1, 60)      # towards the zenith one point of the photograph fills a whole row
    for y_ in range(H):
        if wide[y_, 0] > 3: a[y_] = nd.gaussian_filter1d(a[y_], wide[y_, 0]*.5, mode='wrap'); lum[y_] = nd.gaussian_filter1d(lum[y_], wide[y_, 0]*.5, mode='wrap')
    a = np.clip((a-.16)/.62, 0, 1); a = a*a*(3-2*a)
    # brightness of the cloud itself, against the brightest cloud around it at the same angle to the sun
    glow = np.maximum(cs, 0)**60; body = lum*(a > .5); small = np.pad(body[::8, ::16], ((0, 0), (40, 40)), 'wrap'); top = nd.gaussian_filter(nd.percentile_filter(small, 88, size=(31, 45), mode='nearest'), (8, 12), mode='nearest')[:, 40:-40]; top = np.maximum(top, np.percentile(body[body > 0], 35))
    top = nd.zoom(top, (8, 16), order=1)[:H, :W]; g_ = np.clip(lum/np.maximum(top, 1e-6), 0, 1.25)/1.25; g_ = g_*(1-glow)+.8*glow
    pic = np.stack([a, g_, np.zeros_like(a)], 2); d = Path(__file__).resolve().parents[2]/'data/sky'; d.mkdir(exist_ok=True)
    Image.fromarray((pic*255+.5).astype(np.uint8)).save(d/f'{name}.png'); (d/f'{name}.json').write_text(json.dumps({'sun': float(sun), 'cover': float((a*np.cos(L)*L.max()).mean())}))
    print(f'{name}: sun {np.degrees(sun):.1f} degrees high, white {k:.2f}, cloud {100*float((a[L > .15]).mean()):.0f} %')
    v = np.concatenate([np.clip(im/np.percentile(lum, 97), 0, 1)**(1/2.2), np.repeat(a[..., None], 3, 2), np.repeat((g_*a)[..., None], 3, 2)])[::-1]
    Image.fromarray((np.concatenate([v[2*H:], v[H:2*H], v[:H]])*255).astype(np.uint8)).resize((1536, 768)).save(d/f'{name}_look.jpg')


if __name__ == '__main__': main(*sys.argv[1:3])

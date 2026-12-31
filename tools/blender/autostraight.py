"""Turns a slanted photo of a house so that one wall is seen straight on, with true proportions, without being told anything:
  python -I tools/blender/autostraight.py photo.jpg out.jpg [--side left|right|all] [--crop x0,y0,x1,y1] [--metres M --between x0,x1 | --tall M --rows y0,y1]
It finds the lines of the wall (sills, cornices; window jambs), the two points they run to, and from these how the camera stood. With a corner in the picture the wall with more lines wins;
--side or --crop (fractions of the photo, 0..1) picks the other. Scale: run once, read in out.jpg the pixels between which a known length lies, run again with it: then lines are drawn every metre."""
import argparse
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--side', default='all'); ap.add_argument('--crop'); ap.add_argument('--metres', type=float); ap.add_argument('--between'); ap.add_argument('--tall', type=float); ap.add_argument('--rows'); a = ap.parse_args()
im = Image.open(a.src).convert('RGB'); k0 = 1100/max(im.size); sm = im.resize((round(im.width*k0), round(im.height*k0)), Image.LANCZOS); g = nd.gaussian_filter(np.asarray(sm.convert('L'), float), 1.); H, W = g.shape
x0, y0, x1, y1 = map(float, a.crop.split(',')) if a.crop else {'left': (0, 0, .5, 1), 'right': (.5, 0, 1, 1), 'all': (0, 0, 1, 1)}[a.side]; x0, x1, y0, y1 = x0*W, x1*W, y0*H, y1*H
gx, gy = nd.sobel(g, 1), nd.sobel(g, 0); n = 9; xx, yy, xy = (nd.uniform_filter(q, n) for q in (gx*gx, gy*gy, gx*gy)); mag = xx+yy; coh = np.hypot(xx-yy, 2*xy)/(mag+1e-9); th = .5*np.arctan2(2*xy, xx-yy)      # direction across the line
pt = np.hypot(gx, gy); on = (coh > .93) & (pt > np.percentile(pt, 86)); on[:8] = on[-8:] = False; on[:, :8] = on[:, -8:] = False
yy_, xx_ = np.nonzero(on); inside = (xx_ >= x0) & (xx_ < x1) & (yy_ >= y0) & (yy_ < y1); yy_, xx_ = yy_[inside], xx_[inside]; rng = np.random.default_rng(3)
pick = rng.permutation(len(xx_))[:9000]; yy_, xx_ = yy_[pick], xx_[pick]; c = np.array((W/2, H/2)); f0 = 1.0*max(W, H)
p = (np.column_stack([xx_, yy_])-c)/f0; t = th[yy_, xx_]; N = np.column_stack([np.cos(t), np.sin(t)]); l = np.column_stack([N, -(N*p).sum(1)]); d = np.column_stack([-N[:, 1], N[:, 0]])
steep = abs(d[:, 1]) > .8; flat = ~steep & (abs(d[:, 0]) > .55)


def vanish(m, ok, runs=3000):
    """the point to which most of these lines run, by trial of pairs and then least squares"""
    i = np.flatnonzero(m); best = (0, None)
    def err(v): q = v[:2]-p[i]*v[2]; q = q/np.maximum(np.linalg.norm(q, axis=1), 1e-9)[:, None]; return abs((q*N[i]).sum(1))      # sine of the angle to the line
    for _ in range(runs):
        u, w = rng.choice(i, 2, replace=False); v = np.cross(l[u], l[w]); s = np.linalg.norm(v)
        if s < 1e-6 or not ok(v/s): continue
        r = np.exp(-(err(v/s)/.02)**2).sum()
        if r > best[0]: best = (r, v/s)
    v = best[1]
    for _ in range(12):
        g_ = np.exp(-(err(v)/.02)**2); M = (l[i]*g_[:, None]).T@l[i]; q = np.linalg.eigh(M)[1][:, 0]; v = q if ok(q) else v
    return v, best[0]/max(len(i), 1)
up = lambda v: abs(v[1]) > 1.2*abs(v[2]) and abs(v[1]) > 1.5*abs(v[0]); side = lambda v: abs(v[0]) > .45*abs(v[2]) and abs(v[0]) > 1.2*abs(v[1])
V, sv = vanish(steep, up); U, su = vanish(flat, side); V = V if V[1] > 0 else -V; U = U if U[0] > 0 else -U
q = -(U[0]*V[0]+U[1]*V[1])/(U[2]*V[2]) if abs(U[2]*V[2]) > 2e-3 else 1.; f = float(np.clip(np.sqrt(q), .6, 2.2)) if q > 0 else 1.      # the two directions stand at right angles: that gives the lens
r1 = np.array((U[0], U[1], U[2]*f)); r1 /= np.linalg.norm(r1); r2 = np.array((V[0], V[1], V[2]*f)); r2 -= r1*(r1@r2); r2 /= np.linalg.norm(r2); R = np.column_stack([r1, r2, np.cross(r1, r2)])      # wall -> camera
if R[2, 2] < 0: R[:, 2] *= -1
K = np.array(((f*f0, 0, c[0]), (0, f*f0, c[1]), (0, 0, 1))); inv = R.T@np.linalg.inv(K); C = np.array([(x, y, 1.) for x in np.linspace(x0, x1, 9) for y in np.linspace(y0, y1, 9)])@inv.T; C = C[C[:, 2] > .16]; q = C[:, :2]/C[:, 2:]
lo, hi = np.percentile(q, 1, 0), np.percentile(q, 99, 0); s = min(1500/(hi[0]-lo[0]), 1000/(hi[1]-lo[1])); size = tuple(np.maximum(((hi-lo)*s).round().astype(int), 50))
G = np.diag((1/k0, 1/k0, 1))@K@R@np.array(((1/s, 0, lo[0]), (0, 1/s, lo[1]), (0, 0, 1))); G /= G[2, 2]; out = im.transform(size, Image.PERSPECTIVE, G.ravel()[:8], Image.BICUBIC)
m = None
if a.metres: b = [float(v) for v in a.between.split(',')]; m = abs(b[1]-b[0])/a.metres; base = min(b)
if a.tall: b = [float(v) for v in a.rows.split(',')]; m = abs(b[1]-b[0])/a.tall; base = 0
D = ImageDraw.Draw(out); w, h = size; foot = max(float(v) for v in a.rows.split(',')) if a.rows else h
for i in range(int(-base/m) if m else 0, int((w-(base if m else 0))/(m or 100))+1): x = (base if m else 0)+i*(m or 100); big = i % 5 == 0; D.line([(x, 0), (x, h if big else 8)], fill='yellow'); big and D.text((x+3, 2), str(i if m else i*100), fill='yellow')
for i in range(int(foot/(m or 100))+1): y = foot-i*(m or 100) if m else i*100; big = i % 5 == 0; D.line([(0, y), (w if big else 8, y)], fill='yellow'); big and D.text((3, y+1), str(i if m else i*100), fill='yellow')
out.save(a.out); print(f'{a.out}: {w}x{h}, turned {np.degrees(np.arctan2(abs(R[2,0]), abs(R[0,0]))):.0f} degrees, looking up {np.degrees(np.arcsin(np.clip(abs(R[2,1]),0,1))):.0f}, lens {f*36:.0f} mm, lines agreeing: level {su:.2f}, upright {sv:.2f}')

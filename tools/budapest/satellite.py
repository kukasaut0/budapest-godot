"""Compares the colours of the city from above with what the satellite Sentinel-2 measured (20 June 2025, 11:57; 10 m points, share of the light that comes back).
  python satellite.py <folder with B02.npz B03.npz B04.npz> <label of above.gd> [sheet.jpg]
Contains modified Copernicus Sentinel data 2025. The three bands are narrow; the spectrum between them is filled in (bands) and red, green and blue of a screen worked out from that."""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
ROOT = Path(__file__).resolve().parents[2]; lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); srgb = lambda c: np.where(c <= .0031308, c*12.92, 1.055*np.clip(c, 1e-9, None)**(1/2.4)-.055)
def bands():
    """3 x 3: linear red, green, blue of a screen from the bands 665, 560, 490 nm"""
    w = np.arange(400, 701, 2.); g = lambda m, a, b: np.exp(-.5*((w-m)/np.where(w < m, a, b))**2)      # the eye: Wyman, Sloan and Shirley 2013
    X = 1.056*g(599.8, 37.9, 31)+.362*g(442, 16, 26.7)-.065*g(501.1, 20.4, 26.2); Y = .821*g(568.8, 46.9, 40.5)+.286*g(530.9, 16.3, 31.1); Z = 1.217*g(437, 11.8, 36)+.681*g(459, 26, 13.8)
    L = w**-5/(np.exp(1.4388e7/(w*6504))-1); M = np.array([[3.2406, -1.5372, -.4986], [-.9689, 1.8758, .0415], [.0557, -.204, 1.057]])@np.stack([X, Y, Z])*L
    # The spectrum: a straight line from 490 to 665 nm, as soil, stone, tiles and dry grass have it (below 490 it falls half as steeply, as the band at 443 nm shows), and on it the green peak
    # of leaves, as high as the band at 560 nm stands above that line. PEAK is the shape of the peak in a typical leaf: highest at 550 nm, steep on both sides, a shoulder at 600 to 640.
    PEAK = np.interp(w, [400, 450, 470, 490, 500, 510, 520, 530, 540, 550, 560, 570, 580, 590, 600, 610, 620, 630, 640, 650, 660, 670, 680, 690, 700], [-.09, -.09, -.07, 0, .05, .27, .62, .93, 1.10, 1.14, 1.03, .78, .58, .48, .43, .35, .30, .26, .19, .09, 0, -.05, 0, .3, 1.1])
    line = lambda b2, b4: np.where(w < 490, b2+(b4-b2)*(w-490)/175*.5, b2+(b4-b2)*(w-490)/175); P = np.stack([line(b2, b4)+(b3-(b2+(b4-b2)*.4))*PEAK for b2, b3, b4 in ((0, 0, 1), (0, 1, 0), (1, 0, 0))])
    T = M@P.T; return T/(M.sum(1))[:, None]
def utm(lat, lon, z=34):
    a, f = 6378137., 1/298.257223563; e = f*(2-f); n = f/(2-f); la, lo = math.radians(lat), math.radians(lon-(z*6-183)); s = math.sinh(math.atanh(math.sin(la))-2*math.sqrt(n)/(1+n)*math.atanh(2*math.sqrt(n)/(1+n)*math.sin(la)))
    x, y = math.atan2(s, math.cos(lo)), math.atanh(math.sin(lo)/math.hypot(1, s)); A = a/(1+n)*(1+n*n/4+n**4/64); c = (n/2-2*n*n/3+5*n**3/16, 13*n*n/48-3*n**3/5, 61*n**3/240)
    return 500000+.9996*A*(y+sum(q*math.cos(2*(i+1)*x)*math.sinh(2*(i+1)*y) for i, q in enumerate(c))), .9996*A*(x+sum(q*math.sin(2*(i+1)*x)*math.cosh(2*(i+1)*y) for i, q in enumerate(c)))
def satellite(d):
    o = []
    for b in ('B04', 'B03', 'B02'): q = np.load(Path(d)/f'{b}.npz'); o.append(q['a'].astype('f4')*1e-4-.1)
    return np.clip(np.stack(o, -1)@bands().T, 0, 1.2), float(q['x0']), float(q['y1'])
def pairs(d, label):
    """for each place: name, game, satellite: both as shares of light thrown back, on the points of the game's picture brought to 10 m"""
    sat, x0, y1 = satellite(d); J = json.loads((ROOT/'shots'/label/'above.json').read_text())
    for k, q in J.items():
        i = lin(np.asarray(Image.open(ROOT/'shots'/label/f'above_{k}.png').convert('RGB')).astype('f4')/255)/np.array(q['card'])*.3; h, w = i.shape[:2]; m = 2*q['up']*math.tan(math.radians(q['fov']/2))/h; s = 10/m
        i = ndimage.gaussian_filter(i, (s*.45, s*.45, 0)); H, W = int(h/s)-1, int(w/s)-1; lat0, lon0 = 47.4975, 19.055; gy, gx = np.mgrid[0:H, 0:W]; px, py = (gx-(W-1)/2)*10, (gy-(H-1)/2)*10
        g = np.stack([ndimage.map_coordinates(i[..., c], [h/2+py/m, w/2+px/m], order=1) for c in range(3)], -1); c = lambda x, z: utm(lat0-math.degrees(z/6378137), lon0+math.degrees(x/(6378137*math.cos(math.radians(lat0)))))
        o, e, n = np.array(c(q['x'], q['z'])), np.array(c(q['x']+500, q['z'])), np.array(c(q['x'], q['z']+500)); e, n = (e-o)/500, (n-o)/500; E, N = o[0]+px*e[0]+py*n[0], o[1]+px*e[1]+py*n[1]
        best = None      # the two may lie some metres apart
        G = g.sum(-1); G = (G-G.mean())/G.std()
        for dy in (-10, 0, 10):
            for dx in (-10, 0, 10):
                r = np.stack([ndimage.map_coordinates(sat[..., c], [(y1-N-dy)/10-.5, (E+dx-x0)/10-.5], order=1) for c in range(3)], -1); R = r.sum(-1); v = float((G*(R-R.mean())/R.std()).mean())
                if best is None or v > best[0]: best = (v, dx, dy, r)
        yield k, q, g, best[3], best[:3]
def main(d, label, sheet=None):
    rows = []; f = lambda c: f'{c[0]:.3f} {c[1]:.3f} {c[2]:.3f}'
    for k, q, g, r, fit in pairs(d, label):
        a, b = g.mean((0, 1)), r.mean((0, 1)); print(f'{k:12s} game {f(a)}   satellite {f(b)}   game / satellite {a[0]/b[0]:.2f} {a[1]/b[1]:.2f} {a[2]/b[2]:.2f}   alike {fit[0]:.2f} moved {fit[1:]}')
        rows.append(np.hstack([(np.clip(srgb(np.clip(v*2.2, 0, 1)), 0, 1)*255).astype('u1') for v in (g, r)]))
    if sheet: h = min(r.shape[0] for r in rows); w = min(r.shape[1] for r in rows); rows = [r[:h, :w] for r in rows]; n = -(-len(rows)//2); rows += [rows[0]*0]*(2*n-len(rows)); Image.fromarray(np.vstack([np.hstack(rows[2*i:2*i+2]) for i in range(n)])).resize((w*4, h*n*2)).save(sheet, quality=92)
if __name__ == '__main__': main(*sys.argv[1:])

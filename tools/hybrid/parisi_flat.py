"""The Parisi Udvar from two photographs, straightened facet by facet (each by four points on its own wall): the corner front with its
gateway and two many-sided bays (s from its middle, unrolled round the bays as tools/blender/parisi.py lays it out) from the balcony-level
photograph, from 5 m up, above the shop signs; and one stretch of a long side for both long sides."""
import numpy as np
from PIL import Image
import atlas
D = atlas.photos('parisi'); S = 80; HB, HF = 13.7, 25.9


def homography(pts):
    """(s, h) on the wall -> photograph pixel"""
    A, b = [], []
    for (s, h), (x, y) in pts:
        A += [[s, h, 1, 0, 0, 0, -s*x, -h*x], [0, 0, 0, s, h, 1, -s*y, -h*y]]; b += [x, y]
    return np.append(np.linalg.solve(np.array(A, float), np.array(b, float)), 1).reshape(3, 3)


def warp(a, M, s0, s1, h0, h1):
    w, h = int(round((s1-s0)*S)), int(round((h1-h0)*S)); s, H = np.meshgrid(s0+(np.arange(w)+.5)/S, h1-(np.arange(h)+.5)/S)
    q = M@np.stack([s.ravel(), H.ravel(), np.ones(s.size)]); x, y = q[0]/q[2], q[1]/q[2]
    x, y = np.clip(x, 0, a.shape[1]-1.001), np.clip(y, 0, a.shape[0]-1.001); i, j = x.astype(int), y.astype(int); fx, fy = (x-i)[:, None], (y-j)[:, None]
    out = (a[j, i]*(1-fx)*(1-fy)+a[j, i+1]*fx*(1-fy)+a[j+1, i]*(1-fx)*fy+a[j+1, i+1]*fx*fy)
    return out.reshape(h, w, 3).astype(np.uint8)


def unsky(a):
    c = a.astype(int); a[(c[..., 2] > c[..., 0]+25) & (c.sum(2) > 380)] = (150, 112, 92); return a


# the corner front: pixels read on a view cut out of front.jpg (x, y -> full size); per facet: s0, s1 on the wall, then the frieze and balcony points
im = np.array(Image.open(D/'front.jpg').convert('RGB'), float); F = lambda x, y: ((x/1.5+150)*im.shape[1]/1050, y/1.5*im.shape[1]/1050)
quadrant = lambda s0, s1, f0, f1, b0, b1: homography([((s0, HF), F(*f0)), ((s1, HF), F(*f1)), ((s1, HB), F(*b1)), ((s0, HB), F(*b0))])
CENTRE = quadrant(-2.65, 2.65, (345, 698), (612, 690), (345, 1207), (612, 1192))
FACETS = dict(                                    # name: (width, homography over 0..width)
    al=quadrant(0, 2.25, (150, 690), (268, 700), (148, 1215), (262, 1218)), bl=quadrant(0, 1.91, (92, 715), (150, 690), (72, 1232), (148, 1215)),
    ar=quadrant(0, 2.25, (695, 668), (828, 635), (700, 1185), (850, 1165)), br=quadrant(0, 1.91, (828, 635), (938, 690), (850, 1165), (945, 1195)))
WIDTH = dict(cl=1.25, bl=1.91, al=2.25, rl=.74, c=8.4, rr=.74, ar=2.25, br=1.91, cr=1.25)
AT, x = {}, -sum(WIDTH.values())/2
for n, w in WIDTH.items(): AT[n] = (x, x+w); x += w
H0, H1 = 5.0, 40.0
parts = {n: warp(im, FACETS[n], 0, WIDTH[n], H0, H1) for n in FACETS}
parts['c'] = warp(im, CENTRE, -4.2, 4.2, H0, H1)
# what no facet of the photograph shows squarely repeats its neighbour
parts['cl'] = parts['bl'][:, :int(round(1.25*S))][:, ::-1]; parts['cr'] = parts['br'][:, -int(round(1.25*S)):][:, ::-1]
parts['rl'] = parts['al'][:, :int(round(.74*S))][:, ::-1]; parts['rr'] = parts['ar'][:, :int(round(.74*S))][:, ::-1]
W = int(round(sum(WIDTH.values())*S)); sheet = np.zeros((int((H1-H0)*S), W, 3), np.uint8)
for n, (s0, s1) in AT.items():
    i = int(round((s0-AT['cl'][0])*S)); p = parts[n][:, :W-i]; sheet[:, i:i+p.shape[1]] = p
top = int(round((H1-28.5)*S)); sheet[:top] = unsky(sheet[:top])
Image.fromarray(sheet).save(D/'front_flat.png')

# a long side: two upright lines of window frames and two level lines of the wall
im = np.array(Image.open(D/'side.jpg').convert('RGB'), float); G = lambda x, y: np.array(((x/1.5+560)*im.shape[1]/1400, y/1.5*im.shape[1]/1400))
def cross(a, b, c, d): t = np.linalg.solve(np.column_stack([b-a, c-d]), c-a)[0]; return a+(b-a)*t
top = G(200, 368), G(1050, 150); foot = G(115, 950), G(1115, 798); left = G(178, 765), G(215, 505); right = G(917, 345), G(1055, 612)
SW, HL = 9.6, 11.9                                # metres between the two upright lines; height of the lower line
M = homography([((0, HF), cross(*top, *left)), ((SW, HF), cross(*top, *right)), ((SW, HL), cross(*foot, *right)), ((0, HL), cross(*foot, *left))])
SIDE = (-1.45, 9.0)
Image.fromarray(warp(im, M, *SIDE, 5.0, 29.0)).save(D/'side_flat.png')

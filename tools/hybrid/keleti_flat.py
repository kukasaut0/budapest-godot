"""Straightens two photographs of Keleti station into drawings in metres: the front (u to the right from its middle, h up from the pavement) and the south wing. The front's camera was
solved from its paired parts and the mapped ends of the wings, the wing's from the five windows measured on the front. The square lay higher where the first one stood: GROUND is
the pavement's height in each camera's own measure."""
from pathlib import Path
import numpy as np
from PIL import Image

D = Path(__file__).resolve().parents[3]/'budapest_source/photos/keleti'; GROUND = dict(front=-2.0, wing=1.2)
CAMS = {'front': [5.09618, 88.69839, 1.6, -0.05991, 0.12711, -0.02384, 2.98372], 'wing': [34.78782, 25.38298, 1.68221, 0.03952, 0.29385, -0.00419, 2.95608]}


def cam(p, q, size):
    q = np.array(q, float)-p[:3]; c, s = np.cos(p[3]), np.sin(p[3]); x, d = q[:, 0]*c+q[:, 1]*s, -q[:, 1]*c+q[:, 0]*s
    c, s = np.cos(p[4]), np.sin(p[4]); y, d = q[:, 2]*c-d*s, d*c+q[:, 2]*s; f = p[6]*1000; x, y = f*x/d, -f*y/d; c, s = np.cos(p[5]), np.sin(p[5]); return np.stack((size[0]/2+x*c-y*s, size[1]/2+x*s+y*c), 1)


def plane(photo, name, e, u0, u1, h0, h1, k):
    im = Image.open(D/f'{photo}.jpg').convert('RGB'); s = (int((u1-u0)*k), int((h1-h0)*k)); dst = cam(CAMS[photo], [(u, e, h+GROUND[photo]) for u, h in ((u0, h0), (u1, h0), (u1, h1), (u0, h1))], im.size); A = []
    for (x, y), (u, v) in zip([(0, s[1]), s, (s[0], 0), (0, 0)], dst): A += [[x, y, 1, 0, 0, 0, -u*x, -u*y, -u], [0, 0, 0, x, y, 1, -v*x, -v*y, -v]]
    B = np.linalg.svd(np.array(A))[2][-1]; im.transform(s, Image.PERSPECTIVE, tuple((B/B[8])[:8]), Image.BICUBIC).save(D/f'{name}_flat.png')


plane('front', 'front', 0, -23, 13, 2, 38, 40); plane('front', 'glass', -2.2, -11, 11, 16, 30, 40); plane('wing', 'wing', -3.8, 22, 49, 0, 18, 70)

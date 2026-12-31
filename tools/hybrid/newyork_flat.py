"""Straightens photographs of the New York Palace's boulevard front into drawings in metres (u to the right from the clock, h up from the pavement). The cameras of two photographs were solved
together from 60 window corners and the mapped length of the front (4.7 px mean error); each plane e is a part that stands e metres before the wings' wall."""
from pathlib import Path
import numpy as np
from PIL import Image

D = Path(__file__).resolve().parents[3]/'budapest_source/photos/newyork'; PAVEMENT = .8
CAMS = {'front': [1.76485, 31.03643, 1.71081, -0.06468, 0.53125, 0.00414, 2.95107], 'right': [-29.65416, 35.81024, 1.48918, 0.58763, 0.28609, -0.01703, 2.98242]}


def cam(p, q, size):
    q = np.array(q, float)-p[:3]; c, s = np.cos(p[3]), np.sin(p[3]); x, d = q[:, 0]*c+q[:, 1]*s, -q[:, 1]*c+q[:, 0]*s
    c, s = np.cos(p[4]), np.sin(p[4]); y, d = q[:, 2]*c-d*s, d*c+q[:, 2]*s; f = p[6]*1000; x, y = f*x/d, -f*y/d; c, s = np.cos(p[5]), np.sin(p[5]); return np.stack((size[0]/2+x*c-y*s, size[1]/2+x*s+y*c), 1)


def plane(photo, name, e, u0, u1, h0, h1, k=50):
    im = Image.open(D/f'{photo}.jpg').convert('RGB'); s = (int((u1-u0)*k), int((h1-h0)*k)); dst = cam(CAMS[photo], [(u, e, h+PAVEMENT) for u, h in ((u0, h0), (u1, h0), (u1, h1), (u0, h1))], im.size); A = []
    for (x, y), (u, v) in zip([(0, s[1]), s, (s[0], 0), (0, 0)], dst): A += [[x, y, 1, 0, 0, 0, -u*x, -u*y, -u], [0, 0, 0, x, y, 1, -v*x, -v*y, -v]]
    B = np.linalg.svd(np.array(A))[2][-1]; im.transform(s, Image.PERSPECTIVE, tuple((B/B[8])[:8]), Image.BICUBIC).save(D/f'{name}_flat.png')


plane('front', 'front', .3, -20, 20, 8, 36); plane('front', 'narrow', 1.0, 6, 13, 8, 30); plane('right', 'mezz', .3, -19, -11, 7, 13); plane('right', 'low', 1.2, -13, -5, 0, 9)

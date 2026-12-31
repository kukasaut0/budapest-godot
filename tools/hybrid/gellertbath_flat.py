"""Straightens two photographs of the Gellért Hotel and Baths into drawings in metres: the river front (u to the right from its middle, h from the pavement), its south wing 4.2 m
behind, and the baths' gate on the hill road. Both cameras were solved from paired parts; the gate's scale is the mapped width of its front (21.7 m), checked on a photograph from
the bridge."""
from pathlib import Path
import numpy as np
from PIL import Image

D = Path(__file__).resolve().parents[3]/'budapest_source/photos/gellertbath'; GROUND = dict(front=0, baths=0)
CAMS = {'front': [25.43292, 34.80449, 1.7, -0.62979, 0.29434, 0.06318, 3.31706], 'baths': [-37.52626, 26.03892, 1.7, 0.93942, 0.34063, -0.05799, 4.19403]}


def cam(p, q, size):
    q = np.array(q, float)-p[:3]; c, s = np.cos(p[3]), np.sin(p[3]); x, d = q[:, 0]*c+q[:, 1]*s, -q[:, 1]*c+q[:, 0]*s
    c, s = np.cos(p[4]), np.sin(p[4]); y, d = q[:, 2]*c-d*s, d*c+q[:, 2]*s; f = p[6]*1000; x, y = f*x/d, -f*y/d; c, s = np.cos(p[5]), np.sin(p[5]); return np.stack((size[0]/2+x*c-y*s, size[1]/2+x*s+y*c), 1)


def plane(photo, name, e, u0, u1, h0, h1, k):
    im = Image.open(D/f'{photo}.jpg').convert('RGB'); s = (int((u1-u0)*k), int((h1-h0)*k)); dst = cam(CAMS[photo], [(u, e, h+GROUND[photo]) for u, h in ((u0, h0), (u1, h0), (u1, h1), (u0, h1))], im.size); A = []
    for (x, y), (u, v) in zip([(0, s[1]), s, (s[0], 0), (0, 0)], dst): A += [[x, y, 1, 0, 0, 0, -u*x, -u*y, -u], [0, 0, 0, x, y, 1, -v*x, -v*y, -v]]
    B = np.linalg.svd(np.array(A))[2][-1]; im.transform(s, Image.PERSPECTIVE, tuple((B/B[8])[:8]), Image.BICUBIC).save(D/f'{name}_flat.png')


plane('front', 'mid', -.3, -12, 12, 2, 30, 45); plane('front', 'wing', -4.2, -42, -10, 2, 28, 40); plane('baths', 'gate', 0, -14, 14, 0, 38, 45); plane('baths', 'portal', .93, -9, 9, 0, 14, 45)

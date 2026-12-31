"""Straightens the photograph of the National Museum's portico into a drawing in metres (u to the right from the middle, h up from the foot of the stairs). Camera solved from the
eight evenly spaced columns, the mapped width and the lens (5 mm on a 6.17 mm sensor): eye (u, e out of the front, h), turn, tilt, roll, focal length / 1000 px."""
from pathlib import Path
import numpy as np
from PIL import Image

D = Path(__file__).resolve().parents[3]/'budapest_source/photos/natmuseum'; CAM = [10.91614, 35.28708, 2.3, -0.2404, 0.23799, -0.00251, 3.73905]


def cam(p, q, size):
    q = np.array(q, float)-p[:3]; c, s = np.cos(p[3]), np.sin(p[3]); x, d = q[:, 0]*c+q[:, 1]*s, -q[:, 1]*c+q[:, 0]*s
    c, s = np.cos(p[4]), np.sin(p[4]); y, d = q[:, 2]*c-d*s, d*c+q[:, 2]*s; f = p[6]*1000; x, y = f*x/d, -f*y/d; c, s = np.cos(p[5]), np.sin(p[5]); return np.stack((size[0]/2+x*c-y*s, size[1]/2+x*s+y*c), 1)


def plane(photo, name, e, u0, u1, h0, h1, k=50):
    im = Image.open(D/f'{photo}.jpg').convert('RGB'); s = (int((u1-u0)*k), int((h1-h0)*k)); dst = cam(CAM, [(u0, e, h0), (u1, e, h0), (u1, e, h1), (u0, e, h1)], im.size); A = []
    for (x, y), (u, v) in zip([(0, s[1]), s, (s[0], 0), (0, 0)], dst): A += [[x, y, 1, 0, 0, 0, -u*x, -u*y, -u], [0, 0, 0, x, y, 1, -v*x, -v*y, -v]]
    B = np.linalg.svd(np.array(A))[2][-1]; im.transform(s, Image.PERSPECTIVE, tuple((B/B[8])[:8]), Image.BICUBIC).save(D/f'{name}_flat.png')


plane('front2', 'front', -.2, -19, 19, 18, 26.5, 60)

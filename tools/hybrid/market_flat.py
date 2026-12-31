"""Straightens two photographs of the Great Market Hall into flat drawings in metres. Both cameras were solved from the mapped front (57.2 m between its corners),
the focal length written in the first picture (47 mm) and points seen in both. Each camera: eye (u to the right, e out of the front, h), turn, tilt, roll, focal length / 1000 px."""
from pathlib import Path
import numpy as np
from PIL import Image

D = Path(__file__).resolve().parents[3]/'budapest_source/photos/market'; K = 60
CAM = {'front': [22.77614, 70.13504, 1.6787, -0.20406, 0.16656, -0.00206, 7.60643], 'corner': [66.94422, 37.57936, 1.19599, -0.76906, 0.20691, -0.00976, 4.83427]}


def hom(src, dst):
    A = []
    for (x, y), (u, v) in zip(src, dst): A += [[x, y, 1, 0, 0, 0, -u*x, -u*y, -u], [0, 0, 0, x, y, 1, -v*x, -v*y, -v]]
    B = np.linalg.svd(np.array(A, float))[2][-1].reshape(3, 3); return tuple((B/B[2, 2]).ravel()[:8])


def cam(p, q, size):
    q = np.array(q, float)-p[:3]; c, s = np.cos(p[3]), np.sin(p[3]); x, d = q[:, 0]*c+q[:, 1]*s, -q[:, 1]*c+q[:, 0]*s
    c, s = np.cos(p[4]), np.sin(p[4]); y, d = q[:, 2]*c-d*s, d*c+q[:, 2]*s; c, s = np.cos(p[5]), np.sin(p[5]); f = p[6]*1000
    return np.stack((size[0]/2+f*(x*c+y*s)/d, size[1]/2-f*(y*c-x*s)/d), 1)


def flat(photo, name, corners, w, h, k=K):      # corners in space: lower left, lower right, upper right, upper left
    im = Image.open(D/f'{photo}.jpg').convert('RGB'); s = (int(w*k), int(h*k))
    im.transform(s, Image.PERSPECTIVE, hom([(0, s[1]), s, (s[0], 0), (0, 0)], cam(CAM[photo], corners, im.size)), Image.BICUBIC).save(D/f'{name}_flat.png')


def facing(photo, name, e, u0, u1, h0, h1): flat(photo, name, [(u0, e, h0), (u1, e, h0), (u1, e, h1), (u0, e, h1)], u1-u0, h1-h0)
def side(photo, name, u, e0, e1, h0, h1): flat(photo, name, [(u, e0, h0), (u, e1, h0), (u, e1, h1), (u, e0, h1)], e0-e1, h1-h0)


facing('front', 'gable', 1.3, -12, 12, 0, 28); facing('front', 'wing', .15, 9.5, 23, 0, 11); facing('front', 'tower', .7, 21.5, 29.5, 0, 15)
side('corner', 'towerside', 28.45, .7, -8.9, 0, 15); flat('corner', 'bay', [(28.45, -9.8, 0), (28.45, -36.7, 0), (28.45, -36.7, 19.5), (28.45, -9.8, 19.5)], 23.3, 19.5)      # far bays look stretched by a seventh: one bay is 23.3 m
flat('front', 'roof', [(10.5, .8, 10.1), (22, .8, 10.1), (22, -4.6, 15.45), (10.5, -4.6, 15.45)], 11.5, 7.6, 100)
Image.open(D/'roof_flat.png').crop((610, 100, 878, 342)).save(D/'tile_flat.png')      # 4 x 1 repeats of the pattern

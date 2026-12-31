"""Straightens photographs of the Széchenyi baths into flat drawings in metres. The cameras were solved from mapped corners and the focal lengths written in the pictures.
Each camera: eye (a to the right along the front, e out of it, h), turn, tilt, roll, focal length / 1000 px. Two drawings are laid out from four corners by hand."""
from pathlib import Path
import numpy as np
from PIL import Image

D = Path(__file__).resolve().parents[3]/'budapest_source/photos/szechenyi'
CAM = {'front': [-1.44183, 28.76316, 1.28189, 0.02397, 0.37375, -0.00487, 2.78887], 'left': [-47.86556, 38.19503, 2.54096, 0.65435, 0.19976, 0.00067, 3.111], 'a25': [-152.21169, -38.94742, -1.50408, 1.27656, 0.16262, -0.00067, 2.917], 'court': [43.93656, -118.90528, 0.64195, 2.6577, 0.05865, -5e-05, 2.912], 'terrace': [-66.33286, -10.86118, 7.41849, 0.50983, -0.01014, -0.00068, 4.288]}


def hom(src, dst):
    A = []
    for (x, y), (u, v) in zip(src, dst): A += [[x, y, 1, 0, 0, 0, -u*x, -u*y, -u], [0, 0, 0, x, y, 1, -v*x, -v*y, -v]]
    B = np.linalg.svd(np.array(A, float))[2][-1]; return tuple((B/B[8])[:8])


def cam(p, q, size):
    q = np.array(q, float)-p[:3]; c, s = np.cos(p[3]), np.sin(p[3]); x, d = q[:, 0]*c+q[:, 1]*s, -q[:, 1]*c+q[:, 0]*s
    c, s = np.cos(p[4]), np.sin(p[4]); y, d = q[:, 2]*c-d*s, d*c+q[:, 2]*s; f = p[6]*1000; x, y = f*x/d, -f*y/d; c, s = np.cos(p[5]), np.sin(p[5])
    return np.stack((size[0]/2+x*c-y*s, size[1]/2+x*s+y*c), 1)


def flat(photo, name, px, w, h, k=50):      # px: the four corners on the photograph from the lower left round
    s = (int(w*k), int(h*k)); Image.open(D/f'{photo}.jpg').convert('RGB').transform(s, Image.PERSPECTIVE, hom([(0, s[1]), s, (s[0], 0), (0, 0)], px), Image.BICUBIC).save(D/f'{name}_flat.png')


def plane(photo, name, a, b, h0, h1, k=50):
    size = Image.open(D/f'{photo}.jpg').size; flat(photo, name, cam(CAM[photo], [(*a, h0), (*b, h0), (*b, h1), (*a, h1)], size), np.hypot(*np.subtract(b, a)), h1-h0, k)


plane('front', 'door', (-7, -3.6), (7, -3.6), .5, 12.5); plane('front', 'ped', (-8, .2), (8, .2), 11, 16.5); plane('front', 'strip', (6, -3.8), (11, -3.8), .5, 13)
plane('left', 'wing', (-31, -5.1), (-10, -5.1), 0, 11); plane('left', 'pav', (-47, 2), (-35, 2), 0, 11); plane('left', 'annex', (-36, .4), (-31, .4), 0, 8); plane('left', 'lun', (-47, -.8), (-34, -.8), 9, 17)
plane('a25', 'west', (-87.1, -66), (-87.1, -33), 0, 17, 40); plane('terrace', 'ring', (-45, -115.4), (-20, -119.2), 0, 12.5)
plane('court', 'cpav', (70, -62.3), (51, -62.3), 0, 13); plane('court', 'clun', (70, -61), (54, -61), 10, 21)
flat('a12', 'drum', [(1884, 1520), (2868, 1520), (2868, 585), (1884, 585)], 7, 6.65); flat('rot', 'rot', [(3437, 1905), (3795, 1888), (3795, 1360), (3437, 1388)], 4.5, 6.6)

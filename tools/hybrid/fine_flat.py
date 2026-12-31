"""Straightens the photographs of the Museum of Fine Arts: the band with the name and the figures of the gable (portico.jpg, camera solved from the eight
columns), and four courses of the rough stone of the ground floor (street.jpg) as a tile."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.optimize import least_squares

D = Path(__file__).resolve().parents[3]/'budapest_source/photos/fine'; K = 100
W, H = 4000, 3000


def hom(src, dst):
    A = []
    for (x, y), (u, v) in zip(src, dst): A += [[x, y, 1, 0, 0, 0, -u*x, -u*y, -u], [0, 0, 0, x, y, 1, -v*x, -v*y, -v]]
    B = np.linalg.svd(np.array(A, float))[2][-1].reshape(3, 3); return tuple((B/B[2, 2]).ravel()[:8])


def cam(p, q):      # eye, turn, tilt, roll, focal length; q = (u to the right, e out, h)
    q = np.array(q, float)-p[:3]; c, s = np.cos(p[3]), np.sin(p[3]); x, d = q[:, 0]*c+q[:, 1]*s, -q[:, 1]*c+q[:, 0]*s
    c, s = np.cos(p[4]), np.sin(p[4]); y, d = q[:, 2]*c-d*s, d*c+q[:, 2]*s; c, s = np.cos(p[5]), np.sin(p[5]); f = p[6]*1000
    return np.stack((W/2+f*(x*c+y*s)/d, H/2-f*(y*c-x*s)/d), 1)


u = (np.arange(8)-3.5)*4.075
Q3 = [(x, -1.4, 17.63) for x in u]+[(x, -1.4, 3.43) for x in u[:7]]+[(0, .3, 25.27)]
PX = np.array([(1172, 1291), (1407, 1244), (1650, 1196), (1937, 1146), (2231, 1097), (2547, 1046), (2893, 987), (3253, 928), (1108, 2312), (1368, 2308), (1644, 2308), (1956, 2302), (2276, 2295), (2632, 2285), (3008, 2272), (2040, 556)], float)
best = min((least_squares(lambda p: (cam(p, Q3)-PX).ravel(), [a, 40, 1.7, t, .15, 0, 3.2], x_scale=[10, 10, 1, .2, .1, .05, .5], loss='soft_l1', f_scale=8) for a in (-15, 15) for t in (-.3, .3)), key=lambda r: r.cost)
P = best.x
if __name__ == '__main__': print('camera', P.round(3), 'errors', np.abs(cam(P, Q3)-PX).max(1).round(0))
im = Image.open(D/'portico.jpg').convert('RGB')
for name, e, h0, h1 in (('band', -.7, 17.4, 20.6), ('gable', -1.0, 20.6, 25.4)):
    q = [(-15.4, h0), (15.4, h0), (15.4, h1), (-15.4, h1)]
    im.transform((int(30.8*K), int((h1-h0)*K)), Image.PERSPECTIVE, hom([((a+15.4)*K, (h1-h)*K) for a, h in q], cam(P, [(a, e, h) for a, h in q])), Image.BICUBIC).save(D/f'{name}_flat.png')
z = lambda x, y: (3500+x/1.8, 1300+y/1.8)
Image.open(D/'street.jpg').convert('RGB').transform((300, 232), Image.PERSPECTIVE, hom([(0, 0), (300, 0), (300, 232), (0, 232)], [z(127, 411), z(530, 333), z(608, 576), z(194, 641)]), Image.BICUBIC).save(D/'rustic_flat.png')

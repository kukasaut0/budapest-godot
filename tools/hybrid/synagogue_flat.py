"""Straightens the photographs of the Great Synagogue into flat drawings in metres and clears what stood in front: a tree, lamps, a poster.
The round window gave the scale upwards, the mapped width of the front (23.7 m) the scale across."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps
D = str(Path(__file__).resolve().parents[3]/'budapest_source/photos/synagogue')+'/'


def hom(src,dst):
    A=[]
    for (x,y),(u,v) in zip(src,dst): A += [[x,y,1,0,0,0,-u*x,-u*y,-u],[0,0,0,x,y,1,-v*x,-v*y,-v]]
    return np.linalg.svd(np.array(A,float))[2][-1].reshape(3,3)
def flat(f,H,u0,u1,h0,h1,k,name):
    """H: pixel -> metres"""
    im=ImageOps.exif_transpose(Image.open(D+f)).convert('RGB'); W,Q=int((u1-u0)*k),int((h1-h0)*k); B=np.linalg.inv(H)@np.array([[1/k,0,u0],[0,-1/k,h1],[0,0,1]]); B/=B[2,2]
    o=im.transform((W,Q),Image.PERSPECTIVE,tuple(B.ravel()[:8]),Image.BICUBIC); o.save(D+name); return o


FRONT = np.array([[0.008706468, 6.2189e-05, -8.821517413], [-0.0, -0.008112897, 22.71611079], [-0.0, 6.4677e-05, 1.0]])
K = 90
im = flat('front.jpg', FRONT, -6.5, 6.5, 0, 22.6, K, 'front_flat.png'); a = np.array(im); Y = lambda h: int(round((22.6-h)*K)); X = lambda u: int(round((u+6.5)*K))
a[Y(4.98):Y(3.1), X(2.3):X(3.9)] = a[Y(4.98+2.08):Y(3.1+2.08), X(2.3):X(3.9)]      # the lamps, two stripes further down
a[Y(3.3):Y(1.22), X(1.9):] = a[Y(3.3+2.08):Y(1.22+2.08), X(1.9):]      # the poster
r = a[Y(9.6):Y(1.22), X(1.88):X(6.3)][:, ::-1]; a[Y(9.6):Y(1.22), X(-1.93)-r.shape[1]:X(-1.93)] = r      # the tree: the right half, mirrored
Image.fromarray(a).save(D+'front_flat.png')
G = lambda x, y: (100+x/.912/.62, 250+y/.912/.62)
t = np.array(flat('west.jpg', hom([G(162, 612), G(386, 626), G(338, 1180), G(72, 1180)], [(-2.8, 23.6), (2.8, 23.6), (2.8, 9.6), (-2.8, 9.6)]), -2.8, 2.8, 9.6, 23.8, K, 'tower_flat.png'))
brick = lambda b: np.median(b.reshape(-1, 3), 0); g = brick(t[int(5.9*K):int(6.9*K), int(.3*K):int(1.2*K)])/brick(a[Y(16.3):Y(15.5), X(4.2):X(5.6)]); a = np.clip(a*g, 0, 255).astype(np.uint8); Image.fromarray(a).save(D+'front_flat.png'); print('front to the towers\' light', g.round(2))
w = t.shape[1]; q = int(1.0*K); t[int(11.6*K):, w-q:] = t[int(11.6*K):, :q][:, ::-1]; t[:, :10] = t[:, 10:20][:, ::-1]; Image.fromarray(t).save(D+'tower_flat.png')      # leaves and sky at the edges
flat('west.jpg', hom([G(284, 262), G(355, 262), G(337, 582), G(259, 582)], [(-1.1, 35), (1.1, 35), (1.1, 24.8), (-1.1, 24.8)]), -1.2, 1.2, 24.6, 35.4, K, 'oct_flat.png')

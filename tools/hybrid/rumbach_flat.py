"""The straightened drawings of the Rumbach Street synagogue's front, from one photograph taken from across the narrow street.
The camera (solved on 45 marked corners, 7 px off on average) is kept here: places are s along the front, h up, z towards the street, in metres."""
import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation
import atlas

P = atlas.photos('rumbach')
ROT, EYE, F, K = Rotation.from_rotvec((.471941, -.013676, -.010312)).as_matrix(), np.array((19.392514, 1.699532, 14.833448)), np.exp(7.290422), -.031053
SRC = np.asarray(Image.open(P/'front.jpg').convert('RGB'), float); H, W = SRC.shape[:2]


def rect(s0, s1, h0, h1, z, ppm):
    S, Y = np.meshgrid(s0+(np.arange(int(round((s1-s0)*ppm)))+.5)/ppm, h1-(np.arange(int(round((h1-h0)*ppm)))+.5)/ppm)
    q = (np.stack((S, Y, np.full_like(S, z)), -1)-EYE)@ROT; u, v = q[..., 0]/-q[..., 2], q[..., 1]/-q[..., 2]; m = 1+K*(u*u+v*v)
    x, y = np.clip(W/2+F*u*m-.5, 0, W-1.001), np.clip(H/2-F*v*m-.5, 0, H-1.001); i, j = x.astype(int), y.astype(int); a, b = (x-i)[..., None], (y-j)[..., None]
    return (SRC[j, i]*(1-a)+SRC[j, i+1]*a)*(1-b)+(SRC[j+1, i]*(1-a)+SRC[j+1, i+1]*a)*b


def save(a, name): Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(P/name)


def ends(a, ppm):
    """the neighbours show in the outermost metre: the wall beside it mirrored over it"""
    n, m = int(1.3*ppm), int(37.7*ppm); a[:, :n] = a[:, n:2*n][:, ::-1]; w = a.shape[1]-m; a[:, m:] = a[:, m-w:m][:, ::-1]


def front(ppm=64, top=23.0):
    a = rect(0, 39, 0, top, 0, ppm); X = lambda s: int(round(s*ppm)); Y = lambda h: int(round((top-h)*ppm))
    # the hanging lamp: the same place one bay to the right
    a[Y(11.0):Y(9.35), X(16.05):X(17.3)] = a[Y(11.0):Y(9.35), X(19.15):X(20.4)]
    # its wire: each pixel of it from a little to the side
    x0, y0, x1, y1 = X(13.05), Y(23.0), X(18.1), Y(6.3)
    for y in range(y0, y1):
        x = int(x0+(x1-x0)*(y-y0)/(y1-y0))
        if X(16.0) < x < X(17.4) and Y(11.0) < y < Y(9.3): continue
        a[y, x-5:x+6] = a[y, x+9:x+20]
    # cars and heads before the foot: the doors and piers above them drawn once more
    foot = Y(1.45); a[foot:] = a[2*foot-len(a):foot]; a[Y(.55):] *= .72
    ends(a, ppm)
    return a


save(front(), 'front_flat.png')
a = rect(0, 39, 7, 23, .4, 64); ends(a, 64); save(a, 'proud_flat.png')      # cornices and the string course, which stand forward
for n, s in (('towerl', 12.45), ('towerr', 26.55)):      # the buttresses' faces
    a = rect(s-1.05, s+1.05, 0, 22.6, 1.05, 64); foot = int(round((22.6-1.6)*64)); a[foot:] = a[2*foot-len(a):foot]; save(a, f'{n}_flat.png')
save(rect(18, 21, 21.8, 24.4, .4, 128), 'tablet_flat.png')

"""The two street fronts and the cut corner of the House of Terror as flat drawings, from one photograph taken across the corner:
each face is mapped by four points (corner cornices at G and T, far end found so that the window columns stand upright), and what
stands in front (signs, flags, a tree, a banner) is covered with a clean bay. u: Andrássy s from the sharp corner, Csengery e."""
import numpy as np
from PIL import Image
import atlas

D = atlas.photos('terror'); im = Image.open(D/'corner.jpg').convert('RGB'); P = 48; T, G, H1 = 20.6, 6.5, 21.4


def face(u0, u1, pts):
    """pts: photo pixels of (u0, T), (u1, T), (u0, G), (u1, G)"""
    A, b = [], []
    for (u, h), (x, y) in zip([(u0, T), (u1, T), (u0, G), (u1, G)], pts):
        A += [[u, h, 1, 0, 0, 0, -u*x, -h*x], [0, 0, 0, u, h, 1, -u*y, -h*y]]; b += [x, y]
    M = np.append(np.linalg.solve(np.array(A, float), np.array(b, float)), 1).reshape(3, 3)
    Q = M@np.array([[1/P, 0, u0], [0, -1/P, H1], [0, 0, 1]]); Q /= Q[2, 2]
    return im.transform((int((u1-u0)*P), int(H1*P)), Image.PERSPECTIVE, tuple(Q.ravel()[:8]), Image.BICUBIC)


def cover(a, u0, x0, x1, h0, h1, to_u, to_h=None, flip=False):
    """the piece x0..x1, h0..h1 laid at to_u (and height to_h)"""
    X = lambda u: int(round((u-u0)*P)); Y = lambda h: int(round((H1-h)*P))
    piece = a.crop((X(x0), Y(h1), X(x0)+int(round((x1-x0)*P)), Y(h0)))
    a.paste(piece.transpose(Image.FLIP_LEFT_RIGHT) if flip else piece, (X(to_u), Y(h1 if to_h is None else to_h+h1-h0)))


andr = face(2.7, 23.3, [(2159, 266), (3180, 963), (2159, 1757), (3336, 1757+.157*(3336-2159))])
# the flags and the right bays: the two clean middle bays again; the far end (tree, door booth): the near end mirrored
for to, fro, w in ((11.05, 6.15, 2.5), (13.5, 8.6, 2.5), (16.0, 6.15, 2.95)):
    cover(andr, 2.7, fro, fro+w, 7.0, 16.3, to)
cover(andr, 2.7, 6.2, 8.7, 3.0, 6.0, 3.7)      # the lamp post and the street's name plates
cover(andr, 2.7, 6.2, 8.7, 3.0, 6.0, 13.55)      # a plaque
cover(andr, 2.7, 6.2, 9.15, 3.0, 6.0, 16.0)      # the booth
m = andr.crop((0, 0, int(3.5*P), andr.height)).transpose(Image.FLIP_LEFT_RIGHT); andr.paste(m, (int((18.95-2.7)*P), 0))
m = andr.crop((0, 0, int(.85*P), andr.height)).transpose(Image.FLIP_LEFT_RIGHT); andr.paste(m, (andr.width-m.width, 0))
andr.save(D/'andr_flat.png')

csen = face(-30.5, -2.7, [(625, 1061), (1767, 268), (505, 1757+.1596*(1750-505)), (1750, 1757)])
for to in (-25.05, -22.45, -19.85, -17.25, -14.65, -12.05): cover(csen, -30.5, -9.45, -6.85, 3.0, 16.3, to)
cover(csen, -30.5, -9.45, -6.85, 3.0, 6.0, -5.9)      # the one-way sign
cover(csen, -30.5, -6.75, -5.25, 4.75, 5.55, -6.75, 3.9)      # the street's name plate
cover(csen, -30.5, -29.6, -29.1, 0, H1, -30.5)      # the black side wall at the far end
csen.save(D/'csen_flat.png')

cham = face(0, 3.82, [(1767, 268), (2159, 266), (1750, 1757), (2159, 1757)])
# the banner: a window of the Csengery front in its place
bay = lambda u, h0, h1: csen.crop((int((u-1.45+30.5)*P), int((H1-h1)*P), int((u-1.45+30.5)*P)+int(2.9*P), int((H1-h0)*P)))
for h0, h1 in ((3.0, 6.7), (6.7, 12.2)): cham.paste(bay(-4.6, h0, h1), (int((1.91-1.45)*P), int((H1-h1)*P)))
cham.save(D/'cham_flat.png')

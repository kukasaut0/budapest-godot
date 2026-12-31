"""Straightens one photograph of the Opera House into three flat drawings in metres: the front, the porch and the side wing. The camera ("photo_camera" in
opera.json) was solved from the mapped corners; its focal length agrees with the one written in the picture (2649 and 2662 pixels), so heights can be read off."""
from pathlib import Path
import numpy as np
from PIL import Image
import atlas

D = Path(__file__).resolve().parents[3]/'budapest_source/photos/opera'; Q = atlas.config('opera'); F = atlas.Frame(Q['frame']); K = 60


def hom(src, dst):
    A = []
    for (x, y), (u, v) in zip(src, dst): A += [[x, y, 1, 0, 0, 0, -u*x, -u*y, -u], [0, 0, 0, x, y, 1, -v*x, -v*y, -v]]
    return np.linalg.svd(np.array(A, float))[2][-1].reshape(3, 3)


im = Image.open(D/'front.jpg').convert('RGB')
for name, e, u0, u1, h0, h1 in (('front', -.5, -16.5, 17.5, -.5, 23), ('porch', 5.6, -9, 10, -.5, 11), ('wing', -14.1, -27, -14, -.5, 23)):
    q = [(u0, h0), (u1, h0), (u1, h1), (u0, h1)]; px, _ = F.project(Q['photo_camera'], [F.place(u, e, h) for u, h in q]); B = hom([((u-u0)*K, (h1-h)*K) for u, h in q], px); B /= B[2, 2]
    im.transform((int((u1-u0)*K), int((h1-h0)*K)), Image.PERSPECTIVE, tuple(B.ravel()[:8]), Image.BICUBIC).point([min(255, int(i*g)) for g in (.80, .77, .72) for i in range(256)]).save(D/f'{name}_flat.png')

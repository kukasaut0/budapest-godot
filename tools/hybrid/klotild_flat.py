"""The narrow east end of a Klotild palace, with its corner tower, from one nearly head-on photograph, straightened: from the main
balcony (the shop floors below carry lettering and stay modelled) to the tower's first gallery; s from the end's left corner."""
import numpy as np
from PIL import Image
import atlas
D = atlas.photos('klotild'); STONE = (116, 103, 84)
W, H0, H1, S = 15.7, 8.0, 33.0, 48
# photograph pixel <- metres on the wall (the corners at the balcony floor and under the eaves cornice)
PTS = [((0, 8.75), (795, 1740)), ((W, 8.75), (1436, 1715)), ((W, 24), (1419, 1011)), ((0, 24), (812, 1089))]
A, b = [], []
for (s, h), (x, y) in PTS:
    u, v = s*S, (H1-h)*S
    A += [[u, v, 1, 0, 0, 0, -u*x, -v*x], [0, 0, 0, u, v, 1, -u*y, -v*y]]; b += [x, y]
k = np.linalg.solve(np.array(A, float), np.array(b, float))
a = np.array(Image.open(D/'far.jpg').convert('RGB').transform((int(W*S), int((H1-H0)*S)), Image.PERSPECTIVE, tuple(k), Image.BICUBIC, fillcolor=STONE))
c = a.astype(int); a[(c[..., 2] > c[..., 0]+15) & (c.sum(2) > 420)] = STONE      # the sky round the gable and the tower
Image.fromarray(a).save(D/'end_flat.png')

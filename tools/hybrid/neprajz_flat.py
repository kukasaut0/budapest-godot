"""The Museum of Ethnography's end wall from one photograph, straightened to 32 pixels a metre; every wall shows it (tools/blender/neprajz.py).
The young trees before its foot are covered with the clear stretch of wall beside them."""
import numpy as np
from PIL import Image
import atlas
D = atlas.photos('neprajz')
photo = Image.open(D/'end.jpg').convert('RGB')
Q = [(166, 704), (2011, 207), (2113, 1122), (122, 1173)]      # corners of the lace face: top left, top right, bottom right, bottom left
W, H = int(54.2*32), int(16.1*32)
M, b = [], []
for (x, y), (u, v) in zip([(0, 0), (W, 0), (W, H), (0, H)], Q):
    M += [[x, y, 1, 0, 0, 0, -u*x, -u*y], [0, 0, 0, x, y, 1, -v*x, -v*y]]; b += [u, v]
a = np.array(photo.transform((W, H), Image.PERSPECTIVE, np.linalg.solve(M, b), Image.BICUBIC))
for x0, x1, dx in ((0, 360, 420), (850, 1030, -310), (1255, 1430, -215)):
    a[395:, x0:x1] = a[395:, x0+dx:x1+dx]
Image.fromarray(a).save(D/'front_flat.png')


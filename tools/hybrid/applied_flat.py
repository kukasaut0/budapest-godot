"""One sheet for the Museum of Applied Arts, 60 pixels a metre, its regions side by side along s:
a side-wing bay (s 0..4.42), the entrance tower's front (5..17.4) and its left chamfer (18..23.2), a roof slope (24..27.6) and a ceramic gable (28.5..30.7)."""
import numpy as np
from PIL import Image
import atlas
D = atlas.photos('applied'); S, H1 = 60, 32.0; SW = 31


def warp(name, pts, metres, u0, u1, h0, h1, zoom_w):
    """pts: four corners in a 1400 px (or zoom_w) view; metres: their (u, h); gives u0..u1 x h0..h1 head on"""
    im = Image.open(D/name).convert('RGB'); k = zoom_w; A, B = [], []
    for (u, h), (x, y) in zip(metres, pts):
        X, Y, x, y = (u-u0)*S, (h1-h)*S, x*k, y*k; A += [[X, Y, 1, 0, 0, 0, -x*X, -x*Y], [0, 0, 0, X, Y, 1, -y*X, -y*Y]]; B += [x, y]
    size = (int(round((u1-u0)*S)), int(round((h1-h0)*S)))
    return np.array(im.transform(size, Image.PERSPECTIVE, np.linalg.solve(A, B), Image.BICUBIC, fillcolor=(255, 0, 255)))


out = Image.new('RGB', (SW*S, int(H1*S)), (70, 64, 56))
def put(a, s, h_top): out.paste(Image.fromarray(a), (int(round(s*S)), int(round((H1-h_top)*S))))

# the side wing, from the photograph of the side street
k = 1800/1400; side = Image.open(D/'side.jpg')
P = [((1100+x*k), y*k) for x, y in ((358, 870), (712, 990), (750, 1926), (362, 1893))]
w = warp('side.jpg', P, ((-.97, 9.9), (.97, 9.9), (.97, 5.5), (-.97, 5.5)), -3.5, 9, 4, 18, 1)
for (x0, y0), (x1, y1) in (((95, 250), (750, 287)), ((320, 135), (750, 161))):      # the tram wires
    for x in range(x0, min(x1, w.shape[1])):
        y = int(y0+(y1-y0)*(x-x0)/(x1-x0)); w[y-3:y+4, x] = w[y-10:y-3, x]
X = lambda u: int(round((u+3.5)*S)); Y = lambda h: int(round((18-h)*S)); P0 = 4.42
low = w[Y(13.8):Y(4.9), X(-P0/2):X(-P0/2)+int(round(P0*S))]
top = w[:Y(13.8), X(4.75-P0/2):X(4.75-P0/2)+int(round(P0*S))].copy()
hole = (top[..., 0] > 240) & (top[..., 1] < 20) & (top[..., 2] > 240); other = w[:Y(13.8), X(4.75-P0/2+3.75):X(4.75-P0/2+3.75)+top.shape[1]]
hole[:, other.shape[1]:] = False; top[:, :other.shape[1]][hole[:, :other.shape[1]]] = other[hole[:, :other.shape[1]]]
still = (top[..., 0] > 240) & (top[..., 1] < 20) & (top[..., 2] > 240); top[still] = (66, 60, 52)
put((np.concatenate([top, low])*.84).astype(np.uint8), 0, 18)
# the entrance tower: its front face and left chamfer
t = 5184/1400
put(warp('tower.jpg', [(552, 235), (858, 235), (903, 850), (500, 850)], ((-6.2, 26), (6.2, 26), (6.2, 3.3), (-6.2, 3.3)), -6.2, 6.2, 3.3, 31.2, t), 5, 31.2)
put(warp('tower.jpg', [(458, 262), (552, 235), (500, 850), (420, 850)], ((0, 26), (5.2, 26), (5.2, 3.3), (0, 3.3)), 0, 5.2, 3.3, 27.5, t)//4*3, 18, 27.5)
# a slope of the tiled roof, ridge to eaves, two meanders wide
z = 3444/1400
put(warp('wing.jpg', [(850, 368), (1100, 338), (1115, 545), (865, 575)], ((0, 13), (3.6, 13), (3.6, 0), (0, 0)), 0, 3.6, 0, 13, z), 24, 13)
put(warp('wing.jpg', [(1130, 600), (1250, 600), (1250, 798), (1130, 798)], ((0, 3.6), (2.2, 3.6), (2.2, 0), (0, 0)), 0, 2.2, 0, 3.6, z), 28.5, 3.6)
out.save(D/'flat.png')

"""The Castle Garden Bazaar's stair pavilion from one photograph from across the road, 32 pixels a metre; s as tools/blender/varkert.py lays it out.
The flags, the banner over the entrance, a sign and a post are covered with neighbouring wall."""
import numpy as np
from PIL import Image
import atlas
D = atlas.photos('varkert'); S, S0, S1, TOPH = 32, -13.0, 36.0, 16.0
a = np.array(Image.open(D/'pav.jpg').convert('RGB').resize((2212, 1659), Image.LANCZOS))
def patch(x0, x1, y0, y1, x, y):
    """the box takes its pixels from x(columns), y(rows)"""
    i, j = np.arange(x0, x1), np.arange(y0, y1); a[np.ix_(j, i)] = a[np.ix_(y(j), x(i))].copy()
same = lambda v: v
for x0, x1 in ((778, 866), (1344, 1440)): patch(x0, x1, 856, 956, same, lambda y: y+100)     # the banner's ends
for x0, x1, src, w in ((186, 330, 768, 50), (640, 766, 768, 50), (1446, 1572, 1356, 80), (1890, 2030, 1356, 80)):     # flags
    patch(x0, x1, 854, 1178, lambda x: src+(x-x0) % w, same)
patch(1082, 1126, 1205, 1395, lambda x: 2*1082-x, same)      # topiary and post
patch(1290, 1355, 1255, 1372, lambda x: 2*1106-x, same)      # sign board
w, h = int((S1-S0)*S), int(TOPH*S); s = S0+(np.arange(w)+.5)/S; H = TOPH-(np.arange(h)+.5)/S
sheet = np.zeros((h, w, 3), np.uint8)
def put(s0, s1, x, y):
    i = np.where((s >= s0) & (s < s1))[0]; S_, H_ = np.meshgrid(s[i], H)
    sheet[:, i] = a[np.clip(y(S_, H_).astype(int), 0, a.shape[0]-1), np.clip(x(S_, H_).astype(int), 0, a.shape[1]-1)]
put(-13, 13, lambda s, h: 1106+75*s, lambda s, h: np.interp(h, [0, 4.5, 7.25, 9.0, 13.4, 15.4, 16], [1362, 1005, 790, 690, 320, 205, 185]))
put(16, 24, lambda s, h: 1106+68*(s-20), lambda s, h: 1242-(np.where(h < 8.2, 16.4-h, h)-1.6)*68)     # behind the balcony: mirrored
put(28, 36, lambda s, h: 1106+70*(s-32), lambda s, h: 1242-(np.where(h > 5.4, 10.8-h, h)-1.6)*70)     # behind the banner: mirrored
Image.fromarray((sheet*np.array((.98, .93, .83))).astype(np.uint8)).save(D/'front_flat.png')

"""The Műcsarnok's front from one photograph from the square, 32 pixels a metre; s as tools/blender/mucsarnok.py lays it out.
The gable and entablature are mapped whole; the wings and the portico's back wall repeat a part no column, pole or banner crosses."""
import numpy as np
from PIL import Image, ImageEnhance
import atlas
D = atlas.photos('mucsarnok'); S, S0, S1, TOPH = 32, -68.0, 42.0, 20.0
photo = Image.open(D/'hdr.jpg').convert('RGB')
a = np.array(photo); s_ = a.astype(int); a[(s_[..., 2] > s_[..., 0]+20) & (np.arange(a.shape[0])[:, None] < 900)] = (170, 150, 120)      # sky behind the gable
w, h = int((S1-S0)*S), int(TOPH*S); s = S0+(np.arange(w)+.5)/S; H = TOPH-(np.arange(h)+.5)/S
sheet = np.zeros((h, w, 3), np.uint8)
def put(s0, s1, h0, h1, x, y):
    """x, y: functions of (s, h) grids giving the photograph's pixel"""
    i = np.where((s >= s0) & (s < s1))[0]; j = np.where((H >= h0) & (H < h1))[0]; S_, H_ = np.meshgrid(s[i], H[j])
    sheet[np.ix_(j, i)] = a[np.clip(y(S_, H_).astype(int), 0, a.shape[0]-1), np.clip(x(S_, H_).astype(int), 0, a.shape[1]-1)]
# gable and entablature: an affine map through the two ends of the lower cornice and the tip
A = np.linalg.solve([[11.9, 14.0, 1], [-11.9, 14.0, 1], [0, 18.6, 1]], [[1334, 787], [3277, 650], [2258, 313]])
put(-12.5, 12.5, 11.2, 20, lambda s, h: -s*A[0, 0]+h*A[1, 0]+A[2, 0], lambda s, h: -s*A[0, 1]+h*A[1, 1]+A[2, 1])
# the back wall: the door's left half mirrored, beside it a bay of red brick under the frieze
fold = lambda v, n: np.abs((v+n) % (2*n)-n)                  # 0..n..0, a mirrored repeat
def yb(s, h): h = np.where(h < 4.5, 4.5+fold(4.5-h, 1.6), h); return 1884-(h-2.6)*95
put(18, 42, 2, 13.8, lambda s, h: np.where(np.abs(s-30) < 2.4, 2374-np.abs(s-30)*80, 2893+fold(np.abs(s-30)-2.4, 2.95)*80), yb)
# the wings: d from the outer end; an end strip, then one window bay again and again
def xw(s, h):
    u = -40-s; d = np.clip(np.where(u < 0, u+24.8, 26.3-u), .25, None)
    x = np.where(d < 1.17, 4385-d*55, 4320-((d-1.17) % 4.4)*80.5); return x
def yw(s, h): h = np.where(h < 3.2, 3.2+(3.2-h), h); return 1995-h*77
put(-68, -12, 2, 13.8, xw, yw)
im = ImageEnhance.Color(Image.fromarray(sheet)).enhance(.78); Image.fromarray((np.array(im)*.9).astype(np.uint8)).save(D/'front_flat.png')

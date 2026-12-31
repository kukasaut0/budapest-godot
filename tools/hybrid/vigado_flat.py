"""One straight sheet of the Vigadó's Danube front, 60 pixels a metre, u from the left end seen from the square, h from the pavement.
The front photograph has upright verticals and is only scaled. What its trees hide is filled: the end bays from an evening photograph
(its right half of the left bay, mirrored, brought to the colour of the first), the arcade and the great windows by repeating one clear bay."""
import numpy as np
from PIL import Image
import atlas
D = atlas.photos('vigado'); L = 58.51; S = 60; U0, H1 = -.5, 33.0; W, H = int((L+1)*S), int(34*S)
k1 = 4261/2212; k2 = 5184/2353
def sheet(name, c, x0, px, y0):      # display x = x0+(u-c)*px, y = y0-h*px
    k = k1 if name == 'front' else k2; im = Image.open(D/f'{name}.jpg').convert('RGB')
    return np.array(im.transform((W, H), Image.AFFINE, (px*k/S, 0, k*(x0+(U0-c)*px), 0, px*k/S, k*(y0-H1*px)), Image.BICUBIC), float)
a = sheet('front', L/2, 1042, 35., 1330); e = sheet('eve', L/2, 1138, 38.05, 1427)
X = lambda u: int(round((u-U0)*S)); Y = lambda h: int(round((H1-h)*S)); C, BAY = L/2, 4.68; cl, cr = C-21.66, C+21.66
def cut(img, u0, u1, h0, h1): return img[Y(h1):Y(h0), X(u0):X(u0)+int(round((u1-u0)*S))].copy()
def put(piece, u0, h1): a[Y(h1):Y(h1)+piece.shape[0], X(u0):X(u0)+piece.shape[1]] = piece
# the evening's colour to the grey day's, row by row on the same strip of plain wall beside the end window
half = cut(e, cl, cl+7.1, -1, 33); bay = np.concatenate([half[:, ::-1], half], 1)
good = np.median(a[:, X(cr-5.5):X(cr-3.8)], 1); other = np.median(bay[:, int(1.6*S):int(3.3*S)], 1); gain = good/np.maximum(other, 8)
gain[:Y(26.5)] = gain[Y(26.5):Y(25)].mean(0); gain[Y(13):] = gain[Y(15):Y(13)].mean(0); n = 181
gain = np.stack([np.convolve(np.pad(gain[:, i], n//2, 'edge'), np.ones(n)/n, 'valid') for i in range(3)], 1)
bay = np.clip(bay*gain[:, None, :], 0, 255)
# the floodlight's white and blue at the top, and the lamp posts
lum = bay.mean(2, keepdims=True); grey = np.where(lum > 165, 165+(lum-165)*.45, lum)*np.array([1.05, 1.0, .91])
w = np.clip((np.arange(len(bay))[::-1]/S-1-16)/4, 0, 1)[:, None, None]; bay = np.clip(bay*(1-w)+grey*w, 0, 255)
for x in (87, 402, 243):
    x0 = int(x/.504-(cl-7.1+.5)*S)-13; x1 = x0+27; t = np.linspace(0, 1, x1-x0)[None, :, None]; y = Y(14.3)
    bay[y:, x0:x1] = bay[y:, x0-1:x0]*(1-t)+bay[y:, x1:x1+1]*t
for c in (cl, cr): put(bay, c-7.1, 33)
# arcade: the left half of the second bay and its mirror; great windows: the middle bay
half = cut(a, C-BAY-BAY/2, C-BAY, -1, 8.6); arc = np.concatenate([half, half[:, ::-1]], 1); arc[Y(1.3)-Y(8.6):] = arc[Y(1.3)-Y(8.6)-1]
win = cut(a, C-BAY/2, C+BAY/2, 8.6, 20.3)
for i in range(-2, 3): put(arc, C+i*BAY-BAY/2, 8.6); put(win, C+i*BAY-BAY/2, 20.3)
wall = cut(a, C-13.75, C-12.6, 14.2, 17.0)
for u0, u1 in ((C-13.9, C-2.5*BAY), (C+2.5*BAY, C+13.9)):
    t = np.tile(wall, (8, 3, 1))[:Y(-1)-Y(13.8), :X(u1)-X(u0)]; put(t, u0, 13.8)
for c in (cl, cr): a[Y(18.9):Y(11.6), X(c-1.7):X(c+1.7)] *= .7      # the evening lights in the end windows
a[Y(1.4):] = a[Y(1.4)-1]      # railings and people along the foot
Image.fromarray(a.astype(np.uint8)).save(D/'flat.png')

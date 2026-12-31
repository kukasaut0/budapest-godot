"""One straight sheet of the Music Academy's front on Liszt Ferenc tér, 60 pixels a metre, u from the left end seen from the square.
The photograph is a straightened one and is only scaled; it ends six metres into each wing, so a bay of the wings is repeated to the ends."""
import numpy as np
from PIL import Image
import atlas
D = atlas.photos('zene'); L = 60.76; S = 60; U0, H1 = -.5, 31.0; W, H = int((L+1)*S), int(32*S); mid = L/2
im = Image.open(D/'front.jpg').convert('RGB'); k = im.width/2176; px, x0, y0 = 57.5, 1066, 1590
a = np.array(im.transform((W, H), Image.AFFINE, (px*k/S, 0, k*(x0+(U0-mid)*px), 0, px*k/S, k*(y0-H1*px)), Image.BICUBIC), float)
X = lambda u: int(round((u-U0)*S)); Y = lambda h: int(round((H1-h)*S))
for x in (355, 1788):      # the lamp posts
    u = mid+(x-x0)/px; a0, a1 = X(u-.22), X(u+.22); t = np.linspace(0, 1, a1-a0)[None, :, None]; a[Y(8):, a0:a1] = a[Y(8):, a0-1:a0]*(1-t)+a[Y(8):, a1:a1+1]*t
P = 4.45; src = a.copy()
def bay(u, phase, start): c = start+(u-phase) % P; return min(max(X(c), 0), W-1)
for x in range(W):
    u = x/S+U0
    for r0, r1, lo, hi, start in ((Y(8.4), H, 12.05, 44.0, 12.05), (0, Y(8.4), 12.05, 48.8, 44.35)):      # below 8.4 m the left wing's bay (a tree stands before the right one)
        if u < lo: a[r0:r1, x] = src[r0:r1, bay(u, 12.05, start)]
        elif u > hi: a[r0:r1, x] = src[r0:r1, bay(u, 44.35, start)]
Image.fromarray(a.astype(np.uint8)).save(D/'flat.png')
# sky caught inside the attic's cut-out takes the stone's colour
a = np.array(Image.open(D/'flat.png'), float); top = a[:Y(21.5)]
sky = (top[..., 2] > top[..., 0]+22) & (top[..., 2] > 140); top[sky] = (178, 164, 136)
Image.fromarray(a.astype(np.uint8)).save(D/'flat.png')

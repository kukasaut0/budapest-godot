"""The west front of the Inner City Parish Church straightened onto the wall plane, 48 px to the metre, s from the north corner, h above the square:
the lower part from a photograph taken from the square (no lettering there), the upper part from one taken level from the Elisabeth Bridge."""
import numpy as np
from PIL import Image
import atlas
D = atlas.photos('belvarosi'); W, TOP, S, SPLIT = 31.86, 38.0, 48, 19.0
ZOOM = .405   # front.jpg: matched points were read off a copy this much smaller
# (front.jpg reduced) <-> (high.jpg, a part reduced by .737 from y = 400)
PTS = [((640,498),(208,968)),((640,652),(208,1135)),((630,790),(210,1297)),((630,965),(212,1450)),((1150,915),(1135,938)),((1152,1030),(1137,1105)),((1180,1150),(1145,1268)),((1185,1278),(1148,1428)),
       ((1205,1412),(1157,1590)),((1210,1545),(1160,1737)),((965,1405),(678,1695)),((965,1590),(678,1865)),((945,990),(668,1270)),((955,1165),(668,1458)),((945,832),(668,1085))]
A, b = [], []
for (u, v), (x, y) in PTS:
    A += [[u, v, 1, 0, 0, 0, -u*x, -v*x], [0, 0, 0, u, v, 1, -u*y, -v*y]]; b += [x, y]
H = np.append(np.linalg.lstsq(np.array(A, float), np.array(b, float), rcond=None)[0], 1).reshape(3, 3)
# sheet pixel -> reduced high.jpg: 38.5 px to the metre, the north edge at 72, the square at 2215
G = np.array([[38.5/S, 0, 72], [0, 38.5/S, 2215-38.5*TOP], [0, 0, 1]])


def warp(name, M):
    M = M/M[2, 2]; return np.array(Image.open(D/name).convert('RGB').transform((int(W*S), int(TOP*S)), Image.PERSPECTIVE, tuple(M.ravel()[:8]), Image.BICUBIC, fillcolor=(190, 180, 150)))


low = warp('front.jpg', np.diag([1/ZOOM, 1/ZOOM, 1])@np.linalg.inv(H)@G); high = warp('high.jpg', np.array([[1/.737, 0, 0], [0, 1/.737, 400], [0, 0, 1]])@G)
cut = int((TOP-SPLIT)*S); a = high.copy(); a[cut:] = low[cut:]
# the tree and the stone buttresses (modelled) are painted over with plain wall
patch = a[int((TOP-26)*S):int((TOP-24.4)*S), int(2.3*S):int(4.8*S)].copy(); foot = a[int((TOP-1.3)*S):int((TOP-.1)*S), int(11.3*S):int(13.8*S)].copy()


def fill(s0, s1, h0, h1, piece):
    y0, y1, x0, x1 = int((TOP-h1)*S), int((TOP-h0)*S), int(s0*S), int(s1*S); t = np.concatenate([piece, piece[::-1]]); t = np.concatenate([t, t[:, ::-1]], 1)
    a[y0:y1, x0:x1] = np.tile(t, ((y1-y0)//len(t)+1, (x1-x0)//t.shape[1]+1, 1))[:y1-y0, :x1-x0]


for s0, s1, h1 in ((0, 6.3, 11.6), (6.3, 10.0, 8.6), (24.7, 31.86, 9.3)): fill(s0, s1, 1.2, h1, patch); fill(s0, s1, 0, 1.2, foot)
fill(29.5, 31.86, 9.3, 11.8, patch); fill(0, 3.9, 11.3, 12.9, patch)
Image.fromarray(a).save(D/'front_flat.png')

"""The Curia, Markó utca 16, after photographs: the four giant columns over the door, the carved attic and the little
colonnaded tower above them, the limestone wings, and the plainer beige street fronts on rough stone."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import save, quad, box, lathe
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.73, .68, .59), (.60, .55, .47), (.83, .80, .72), (.55, .50, .41)
classical.FRAME, classical.DOOR = (.82, .80, .74), (.10, .08, .06)
from classical import *

LIME, SHADOW, PALE, ROUGH = classical.STONE, classical.SHADE, classical.WHITE, classical.BASE
RENDER, IRON = (.80, .72, .55), (.08, .08, .09)
# the mapped outline, in its own order; outward is (dz, -dx)
ring = [(-264.8, -1397.3), (-252.9, -1394.7), (-253.3, -1393.2), (-232.0, -1388.4), (-231.6, -1389.9), (-212.4, -1385.7),
        (-212.8, -1384.2), (-191.8, -1379.5), (-191.4, -1381.0), (-179.7, -1378.4), (-182.0, -1367.9), (-181.2, -1367.7),
        (-195.7, -1306.6), (-210.6, -1309.9), (-208.1, -1321.5), (-225.9, -1325.5), (-227.0, -1320.3), (-246.2, -1324.6),
        (-245.1, -1329.8), (-262.7, -1333.7), (-265.3, -1322.1), (-280.8, -1325.5), (-278.2, -1337.2), (-278.7, -1337.3),
        (-275.8, -1350.6), (-275.2, -1350.5), (-270.0, -1373.7), (-270.6, -1373.8), (-267.6, -1387.0), (-267.1, -1386.9)]
FRONT = range(12, 22)            # the edges of the front on Markó utca
CENTRE = 16
TOP = 24.0


def edge(i, F=.45):
    a, b = np.array(ring[i]), np.array(ring[(i+1) % len(ring)])
    d = (b-a)/np.linalg.norm(b-a)
    return wall(a, b, (d[1], -d[0]), F)


def windows(w, u0, u1, lime):
    L = u1-u0; n = max(1, int(L/3.3)); p = L/n
    for i in range(n):
        u = u0+(i+.5)*p; wd = min(1.45, p-.7)
        square(w, u, 1.5, 2.6, wd, .1, False); w.slab(u-wd/2-.4, u+wd/2+.4, 4.3, 4.75, PALE, .26)
        square(w, u, 7.1, 2.7, wd, .02, True)
        square(w, u, 11.2, 2.6, wd, .02, False)
        arched(w, u, 15.0, 2.7, wd, .02)
        square(w, u, 19.6, 2.1, wd*.85, .02, False)
        if lime: w.slab(u-wd/2-.2, u+wd/2+.2, 10.0, 10.8, SHADOW, .08)


for i in range(len(ring)):
    w = edge(i); L = w.L
    if L < 2.5:
        w.rect(0, L, -2.5, TOP, LIME if i in FRONT else RENDER, 0); continue
    lime = i in FRONT
    w.rect(0, L, -2.5, TOP, LIME if lime else RENDER, 0)
    rusticated(w, 0, L, 6.0, .04)
    w.slab(0, L, 6.0, 6.5, PALE, .4)
    if i != CENTRE: windows(w, 0, L, lime)
    w.slab(0, L, 18.4, 19.1, PALE, .45)
    w.slab(0, L, 22.5, 22.9, PALE, .35); w.slab(0, L, 22.9, 23.5, PALE, .7)
    balustrade(w, .1, L-.1, 23.5, .1, 1.1)

# the pavilions at the ends of the front: flat strips between the windows and a heavier attic
for i in (12, 20):
    w = edge(i); L = w.L
    for u in (.55, L*.33, L*.67, L-.55):
        w.slab(u-.4, u+.4, 6.5, 18.4, PALE, .3); w.slab(u-.55, u+.55, 17.5, 18.4, PALE, .42)
    w.slab(0, L, 23.5, 25.4, LIME, .15); w.slab(0, L, 25.4, 25.9, PALE, .5)
    for u in (.6, L-.6): urn(xz(w, u, .2), 25.9, 1.4)

# the centre: the door, the four giant columns, the carved attic
w = edge(CENTRE); L = w.L; C = L/2
for u in (2.0, 5.6, L-5.6, L-2.0):
    if abs(u-C) > 3.0:
        for h, hh in ((7.2, 3.2), (11.6, 3.4), (15.4, 2.2)): square(w, u, h, hh, 1.9, .05, False)
for h, hh in ((8.6, 2.8), (12.4, 3.2), (16.2, 1.6)): square(w, C, h, hh, 3.6, .05, False)
w.rect(C-2.0, C+2.0, 1.0, 6.4, classical.DOOR, .2)
for u in (C-1.2, C, C+1.2): w.rect(u-.05, u+.05, 1.0, 6.4, (.25, .2, .14), .24)
for s in (-1, 1): column(w, C+s*2.45, 1.0, 6.6, .36, .75, PALE, 10)
w.slab(C-3.1, C+3.1, 6.5, 7.1, PALE, .9)
for k in (0, 1):                                              # the little gable over the door
    u0, u1 = (C-3.0, C) if k == 0 else (C, C+3.0)
    h0, h1 = (7.1, 8.3) if k == 0 else (8.3, 7.1)
    quad(w(u0, h0, .85), w(u1, h1, .85), w(u1, h1+.3, .85), w(u0, h0+.3, .85), PALE, O(w))
for k in range(5):                                            # the steps
    w.slab(C-6.0, C+6.0, -2.5 if k == 0 else (k-1)*.22, k*.22+.05, ROUGH, 3.4-k*.4)
for u in (1.3, 5.6, L-5.6, L-1.3):
    w.slab(u-1.0, u+1.0, -2.5, 4.4, PALE, 2.1)
    w.slab(u-1.15, u+1.15, 4.0, 4.5, PALE, 2.25)
    column(w, u, 4.4, 17.3, .82, 1.35, LIME, 16)
for u in (1.3, L-1.3):                                        # the lanterns before the outer pedestals
    w.slab(u-.3, u+.3, 4.5, 5.5, IRON, 2.6)
entablature(w, -.2, L+.2, 17.3, 19.8, 1.5)
w.slab(-.2, L+.2, 19.8, 23.6, LIME, .9)
for u0 in (.3, L-5.6):                                        # the carved fields of the attic
    w.slab(u0, u0+5.3, 20.2, 22.6, PALE, 1.05)
    for k in range(9): statue(xz(w, u0+.5+k*.54, 1.15), 20.3, .75 if k % 2 else .9, SHADOW, 6)
for k in range(7): square(w, C-3.6+k*1.2, 20.9, 1.6, .7, .9, False)
w.slab(-.3, L+.3, 23.6, 24.2, PALE, 1.6)
for u in (2.6, L-2.6):
    w.slab(u-1.1, u+1.1, 24.2, 25.0, PALE, 1.2); statue(xz(w, u, 1.0), 25.0, 1.6, PALE)
    w.slab(u-.9, u-.35, 25.0, 26.3, PALE, 1.1); w.slab(u+.35, u+.9, 25.0, 26.3, PALE, 1.1)
balustrade(w, 4.0, L-4.0, 24.2, 1.2, 1.2)

# the tower behind the attic
mid = np.array(w(C, 0, -4.0)); c = (mid[0], mid[2]); d = w.d
box(c, d, 22.0, 27.0, 12.6, 9.0, LIME)
box(c, d, 27.0, 27.5, 13.4, 9.8, PALE)
box(c, d, 27.5, 33.0, 6.4, 4.4, SHADOW)
box(c, d, 27.5, 28.4, 10.4, 7.6, PALE)
o = np.array(w.o)
for t in (-4.5, -2.7, -.9, .9, 2.7, 4.5):
    for s in (-1, 1):
        p = np.array(c)+np.array(d)*t+o*s*3.3
        lathe((p[0], p[1]), [(.45, 28.4), (.3, 28.8), (.25, 32.3), (.45, 32.8)], 8, PALE)
for s in (-1, 1):
    p = np.array(c)+np.array(d)*s*4.5
    lathe((p[0], p[1]), [(.45, 28.4), (.3, 28.8), (.25, 32.3), (.45, 32.8)], 8, PALE)
box(c, d, 32.8, 33.6, 10.6, 7.8, PALE); box(c, d, 33.6, 34.1, 11.4, 8.6, PALE)
box(c, d, 34.1, 35.4, 8.0, 5.6, LIME); box(c, d, 35.4, 35.9, 8.8, 6.4, PALE)
for s in (-1, 1):
    for t in (-1, 1):
        p = np.array(c)+np.array(d)*s*5.2+o*t*3.8; urn((p[0], p[1]), 34.1, 1.3)

save('kuria', [((-232, -1260, 6), (-237, -1322, 16)), ((-300, -1250, 45), (-235, -1340, 12)), ((-150, -1280, 25), (-215, -1340, 12))], centre=(-232, -1350))

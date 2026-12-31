"""The Italian Institute in Bródy Sándor utca, Ybl's old House of Representatives, after photographs: a rusticated ground
floor of tall arched windows and doors, hooded windows between pilasters above, the balustrade and the flags."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import save, quad, box, lathe
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.79, .74, .63), (.66, .61, .51), (.86, .82, .72), (.56, .53, .47)
classical.FRAME, classical.DOOR = (.22, .23, .20), (.09, .08, .07)
from classical import *

STONEC, TRIM = classical.STONE, classical.WHITE
A, B = np.array((563.8, 598.9)), np.array((603.3, 587.7))
D = (B-A)/np.linalg.norm(B-A); OUT = np.array((-D[1], D[0])); LEN = float(np.linalg.norm(B-A))
TOP = 16.0
w = wall(A, B, OUT, .7)

for u, s in ((0, -1), (LEN, 1)):
    quad(w(u, -2.5, -.8), w(u, -2.5), w(u, TOP, 0), w(u, TOP, -.8), STONEC, (D[0]*s, 0, D[1]*s))
w.rect(0, LEN, -2.5, TOP, STONEC, 0.0)
rusticated(w, 0, LEN, 7.4)
entablature(w, 0, LEN, 7.2, 8.4, -.3)

bays = 11; bay = LEN/bays
for k in range(bays):
    u = bay*(k+.5); door = k in (4, 5, 6)
    arched(w, u, .1 if door else 1.2, 5.6 if door else 4.5, 2.1, .12)
    if door: w.rect(u-1.0, u+1.0, .1, 4.4, classical.DOOR, .19); w.rect(u-.04, u+.04, .1, 4.4, classical.FRAME, .22)
    w.slab(u-.22, u+.22, 6.0, 6.55, TRIM, .45)                                   # the head over each arch
    square(w, u, 9.3, 3.1, 1.6, .05)
    if 3 <= k <= 7:                                                              # pediments and crests over the middle
        for s in (-1, 1): quad(w(u+s*1.15, 13.05, .35), w(u, 13.6, .35), w(u, 13.42, .35), w(u+s*.9, 13.05, .35), TRIM, O(w))
        lathe(xz(w, u, .3), [(.3, 13.35), (.38, 13.7), (.2, 14.0), (0, 14.15)], 8, TRIM)
for k in range(bays+1):
    u = min(max(bay*k, .3), LEN-.3)
    w.slab(u-.28, u+.28, 8.4, 13.9, TRIM, .18); w.slab(u-.4, u+.4, 8.4, 9.0, TRIM, .28); w.slab(u-.4, u+.4, 13.4, 13.9, TRIM, .28)
entablature(w, 0, LEN, 13.9, 15.1, -.2)
balustrade(w, 0, LEN, 15.1, .2, .95)
w.slab(bay*3.5, LEN-bay*3.5, 15.1, 16.2, TRIM, .55); w.slab(bay*3.8, LEN-bay*3.8, 15.35, 15.9, classical.SHADE, .6)   # the inscription
for k in range(bays+1): pier(w, min(max(bay*k, .4), LEN-.4), 15.1, .2, 1.1)

# two flags over the middle door
M = LEN/2
for x, cols in ((-.7, ((.10, .45, .24), (.92, .92, .9), (.78, .13, .13))), (.7, ((.10, .20, .55),)*3)):
    quad(w(M+x, 7.6, .3), w(M+x+.06, 7.6, .3), w(M+x*2.2+.06, 10.2, 2.0), w(M+x*2.2, 10.2, 2.0), (.15, .15, .15), O(w))
    for i, c in enumerate(cols):
        u = M+x*2.2+(i*.4 if x > 0 else -(3-i)*.4)
        for s in (1, -1): quad(w(u, 8.3, 2.0), w(u+.4, 8.3, 2.0), w(u+.4, 10.1, 2.0), w(u, 10.1, 2.0), c, (s*w.o[0], 0, s*w.o[1]))

C = A+D*LEN/2
save('olasz', [((*(C+OUT*34), 9), (*C, 9)), ((*(C+D*24+OUT*14), 6), (*C, 8)), ((*(C+OUT*18+D*-10), 3), (*C, 8))], tuple(C))

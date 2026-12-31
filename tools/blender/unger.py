"""The Unger House on Múzeum körút, Ybl's house in dark olive stone, after photographs: carved arches round the shop
doors, two floors of round-headed windows with their little balconies, the frieze of arches and the crest."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import save, quad, box, lathe
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.43, .39, .26), (.31, .28, .19), (.57, .52, .38), (.40, .37, .28)
classical.FRAME, classical.DOOR = (.86, .85, .80), (.08, .06, .05)
from classical import *

STONEC, TRIM, SHADEC = classical.STONE, classical.WHITE, classical.SHADE
A, B = np.array((388.5, 445.0)), np.array((396.2, 464.6))
D = (B-A)/np.linalg.norm(B-A); OUT = np.array((D[1], -D[0])); LEN = float(np.linalg.norm(B-A))
TOP = 17.0
w = wall(A, B, OUT, .6)

for u, s in ((0, -1), (LEN, 1)):
    quad(w(u, -2.5, -.7), w(u, -2.5), w(u, TOP), w(u, TOP, -.7), STONEC, (D[0]*s, 0, D[1]*s))
w.rect(0, LEN, -2.5, TOP, STONEC, 0.0)
w.slab(0, LEN, -2.5, .5, classical.BASE, .2)

bays = 7; bay = LEN/bays
for k in range(bays):
    u = bay*(k+.5)
    arched(w, u, -.1, 4.5, 2.0, .05)
    for i, r in enumerate((1.25, 1.42)): archivolt(w, u, 3.4, r, .12, .2+i*.05, TRIM)
    if k == 3: w.rect(u-1.0, u+1.0, -.1, 3.4, classical.DOOR, .12)
    arched(w, u, 6.0, 3.0, 1.55, .05)
    arched(w, u, 10.1, 2.7, 1.45, .05)
    for h in (5.6, 9.7):                                                          # the little balconies
        w.slab(u-1.15, u+1.15, h, h+.18, TRIM, .6); w.slab(u-1.1, u+1.1, h-.55, h, SHADEC, .18)
        for x in (-.9, .9): w.slab(u+x-.1, u+x+.1, h-.75, h, TRIM, .45)
for k in range(bays+1):
    u = min(max(bay*k, .15), LEN-.15)
    w.slab(u-.2, u+.2, -.1, 3.4, TRIM, .22); w.slab(u-.28, u+.28, 3.2, 3.55, TRIM, .3)
    column(w, u, 5.4, 13.0, .11, .12, TRIM, 8)
w.slab(0, LEN, 4.75, 5.15, TRIM, .35); w.slab(0, LEN, 9.3, 9.5, TRIM, .2); w.slab(0, LEN, 13.0, 13.35, TRIM, .3)
n = 28                                                                            # the frieze of little arches
for k in range(n):
    u = LEN*(k+.5)/n; r = LEN/n*.34
    arch(w, u, 13.5, 14.3, r, SHADEC, .06, 6); archivolt(w, u, 14.3, r, .1, .22, TRIM, 6)
w.slab(0, LEN, 14.7, 15.0, TRIM, .4); w.slab(0, LEN, 15.5, 16.0, TRIM, .65)
for u in np.arange(.4, LEN-.2, .7): w.slab(u-.11, u+.11, 15.1, 15.5, TRIM, .45)
for k in range(24):                                                               # the crest
    u = LEN*(k+.5)/24
    w.slab(u-.3, u+.3, 16.0, 16.45, TRIM, .3); w.slab(u-.14, u+.14, 16.45, 16.75, TRIM, .3)
    lathe(xz(w, u, .2), [(.2, 16.75), (.08, 16.95), (0, 17.2)], 6, TRIM)

C = A+D*LEN/2
save('unger', [((*(C+OUT*27), 9), (*C, 9)), ((*(C+D*18+OUT*14), 6), (*C, 9)), ((*(C+OUT*13+D*-7), 3), (*C, 9))], tuple(C))

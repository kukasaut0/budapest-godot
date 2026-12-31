"""The entrance of the Constitutional Court on Donáti utca, after photographs: a granite frame before the door, the
glazed canopy under it, steps, the revolving door behind and the two flags. The house itself is the city's own."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import save, quad, box, P, GLASS

GRANITE, STEEL, GLAZE, FRAME = (.56, .54, .52), (.16, .17, .18), (.66, .74, .76), (.20, .13, .09)
A, B = np.array((-1391.3, -722.5)), np.array((-1385.2, -701.2))
D = (B-A)/np.linalg.norm(B-A); O = np.array((-D[1], D[0])); MID = A+D*11.0      # O looks to the street, westward


def at(u, h, e): q = MID+D*u+O*e; return P(q[0], h, q[1])
def block(u, e, h0, h1, w, t, col): box(MID+D*u+O*e, D, h0, h1, w, t, col)
def face(u0, u1, h0, h1, e, col): quad(at(u0, h0, e), at(u1, h0, e), at(u1, h1, e), at(u0, h1, e), col, (O[0], 0, O[1]))


face(-3.0, 3.0, -.5, 3.6, .06, (.09, .09, .10))                      # the dark recess of the door
for u in (-1.9, -.65, .65, 1.9): block(u, .12, -.5, 3.1, .09, .1, FRAME)
block(0, .12, 3.0, 3.2, 3.9, .14, FRAME)
for u in (-.6, .6): face(u-.5, u+.5, .5, 2.9, .09, GLASS)
for u in (-2.6, 2.6): block(u, 2.4, -2.0, 5.0, .55, .55, GRANITE)     # the frame: two posts and the beam
block(0, 2.4, 4.55, 5.05, 5.75, .55, GRANITE)
for u in (-2.6, 2.6): block(u, 1.2, 4.55, 5.0, .3, 2.0, GRANITE)
for k in range(4): block(0, .45+k*.75, 3.95, 4.05, 4.7, .65, GLAZE)   # the canopy's panes on their ribs
for u in (-2.35, -.78, .78, 2.35): block(u, 1.6, 4.05, 4.2, .12, 3.2, STEEL)
block(0, 3.2, 3.95, 4.2, 4.82, .1, STEEL)
for k in range(3): block(0, .35+k*.35, -1.0, .45-k*.15, 4.6, .35, GRANITE if k % 2 else (.63, .61, .59))
for s, cols in ((-1, [(.05, .10, .40)]), (1, [(.62, .08, .08), (.85, .85, .83), (.10, .35, .15)])):      # flags
    for i in range(8):
        u, h, e = s*(2.9+i*.13), 4.6+i*.2, 2.55+i*.04
        block(u, e, h, h+.22, .08, .08, STEEL)
    for j, c in enumerate(cols):
        hh = 1.2/len(cols); top = 6.1-j*hh
        for side in (1, -1):
            quad(at(s*3.75, top-hh, 2.75), at(s*4.0, top-hh-.25, 3.05), at(s*4.0, top-.25, 3.05), at(s*3.75, top, 2.75), c, (D[0]*side, 0, D[1]*side))

eye = MID+O*11+D*5; to = MID
save('alkotmany', [((eye[0], eye[1], 4), (to[0], to[1], 3)), (tuple([*(MID+O*14), 3]), (to[0], to[1], 3)), (tuple([*(MID+O*8-D*9), 7]), (to[0], to[1], 3))], tuple(MID))

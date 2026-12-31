"""The Operetta Theatre, Nagymező utca 17, after photographs: the pink pavilion under its great cream arch, the gilded
figure with a lyre over an iron canopy, the dark red entrance below, and the lower pilastered wing beside it."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import save, quad, box, lathe
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.87, .60, .55), (.72, .50, .46), (.89, .83, .72), (.55, .27, .25)
classical.FRAME, classical.DOOR = (.90, .87, .80), (.16, .10, .08)
from classical import *

PINK, CREAM, ROSE, ROSE2 = classical.STONE, classical.WHITE, (.62, .31, .29), (.54, .26, .25)
IRON, GOLD, DARK = (.08, .08, .09), (.79, .62, .27), (.07, .055, .05)
A, B = np.array((377.0, -714.2)), np.array((393.6, -695.8))
d = (B-A)/np.linalg.norm(B-A); o = np.array((-d[1], d[0]))
w = wall(A, B, tuple(o), .45); L = w.L
P, C = 12.6, 6.3                                       # the pavilion's width and middle

w.rect(0, L, -2.5, 16.0, PINK, 0); w.rect(0, P, 16.0, 17.6, PINK, 0)


def banded(u0, u1, top):
    w.rect(u0, u1, -2.5, top, ROSE2, .04)
    h = 0.0
    while h < top-.3: w.slab(u0, u1, h+.06, min(h+.52, top), ROSE, .12); h += .55


banded(0, P, 6.0); banded(P, L, 5.6)
# the entrance: a deep flat arch with white and gold doors
w.rect(2.7, P-2.7, 0, 3.9, DARK, .16)
for k in range(16):                                    # the flat arch over the doors
    a0, a1 = math.pi*k/16, math.pi*(k+1)/16
    q = lambda t, r=0.0: w(C+(3.6+r)*math.cos(t), 3.9+(1.5+r)*math.sin(t), .18)
    quad(w(C, 3.9, .18), q(a0), q(a1), q(a1), DARK, O(w))
    quad(q(a0), q(a0, .45), q(a1, .45), q(a1), CREAM, O(w))
for i in range(6):
    u = 3.3+i*1.2
    w.slab(u-.52, u+.52, .05, 3.2, classical.FRAME, .2); w.rect(u-.34, u+.34, .9, 2.95, classical.GLASS, .32)
    w.rect(u-.45, u+.45, .5, .62, GOLD, .32); w.rect(u-.45, u+.45, .75, .85, GOLD, .32)
w.slab(2.7, P-2.7, 3.2, 3.75, CREAM, .3)
for u in (1.3, P-1.3):                                 # lamps in their ovals, poster cases below
    w.slab(u-.55, u+.55, 3.3, 4.5, CREAM, .22); w.slab(u-.2, u+.2, 3.55, 4.2, IRON, .5)
    w.slab(u-.65, u+.65, 1.1, 2.9, IRON, .24); w.rect(u-.5, u+.5, 1.25, 2.7, (.30, .16, .22), .27)
# the iron canopy with its glass
for k in range(14):
    a0, a1 = math.pi*k/14, math.pi*(k+1)/14
    q = lambda t, h, f=1.0: w(C-5.4*f*math.cos(t), h, .2+2.6*f*math.sin(t))
    quad(w(C, 7.0, .2), q(a0, 6.3), q(a1, 6.3), q(a1, 6.3), (.36, .42, .43), (0, 1, 0))
    quad(q(a0, 6.05), q(a1, 6.05), q(a1, 6.45), q(a0, 6.45), IRON, O(w))
    quad(q(a0, 6.45), q(a1, 6.45), q(a1, 6.95, .97), q(a0, 6.45), IRON, O(w))
# the figure with the lyre on its corbel
w.slab(C-.9, C+.9, 7.0, 7.5, CREAM, .9); w.slab(C-.5, C+.5, 7.5, 8.2, CREAM, .75)
statue(xz(w, C, .55), 8.2, 1.35, GOLD); w.slab(C+.3, C+.75, 9.9, 10.7, GOLD, .75)
# windows
for u in (C-2.3, C+2.3):
    square(w, u, 7.6, 2.9, 1.7, .02, True)
    w.slab(u-.6, u+.6, 10.9, 11.4, CREAM, .18)
    w.slab(u-1.2, u+1.2, 12.1, 12.4, CREAM, .3)
    arched(w, u, 12.4, 3.1, 1.7, .05); archivolt(w, u, 15.5-.85, .85, .28, .25, CREAM)
# cream piers carrying the great arch
for u0 in (0, P-1.7):
    w.slab(u0, u0+1.7, 6.0, 17.6, CREAM, .3)
    for h in (7.0, 12.0): w.slab(u0+.4, u0+1.3, h, h+3.6, classical.SHADE, .34); w.slab(u0+.55, u0+1.15, h+.15, h+3.45, CREAM, .38)
    w.slab(u0+.45, u0+1.25, 15.9, 16.9, GOLD, .42)
    w.slab(u0-.15, u0+1.85, 17.6, 18.0, CREAM, .6)
    urn(xz(w, u0+.85, .2), 18.0, 1.3)
R = C-1.7
for k in range(24):                                    # the great arch and the curved gable over it
    a0, a1 = math.pi*k/24, math.pi*(k+1)/24
    q = lambda t, r, ry, e: w(C+r*math.cos(t), 16.0+ry*math.sin(t), e)
    quad(q(a0, R, 3.0, .12), q(a1, R, 3.0, .12), w(C, 16.0, .12), w(C, 16.0, .12), PINK, O(w))
    for r0, r1, y0, y1, e, col in ((R, R+.35, 3.0, 3.35, .55, CREAM), (R+.35, R+.9, 3.35, 3.9, .35, classical.SHADE),
                                   (R+.9, R+1.6, 3.9, 4.6, .45, CREAM)):
        quad(q(a0, r0, y0, e), q(a0, r1, y1, e), q(a1, r1, y1, e), q(a1, r0, y0, e), col, O(w))
w.slab(C-2.6, C+2.6, 19.55, 19.95, classical.SHADE, .52)                      # where the name stands
w.slab(C-.6, C+.6, 17.0, 18.1, CREAM, .3); w.slab(C-.3, C+.3, 17.25, 17.85, GOLD, .4)
# the wing
n = 4; p = (L-P)/n
for i in range(n):
    u = P+(i+.5)*p
    arched(w, u, .1, 4.6, min(p-.6, 2.2), .14); archivolt(w, u, 4.7-min(p-.6, 2.2)/2, min(p-.6, 2.2)/2, .3, .3, CREAM)
    square(w, u, 11.6, 2.6, 1.4, .02, True); arched(w, u, 6.8, 3.2, 1.4, .05); archivolt(w, u, 9.3, .7, .22, .25, CREAM)
    w.slab(u-.7, u+.7, 10.5, 11.1, CREAM, .16)
for i in range(n+1):
    u = P+i*p
    w.slab(max(u-.28, P), min(u+.28, L), 6.0, 14.9, CREAM, .28); w.slab(max(u-.4, P), min(u+.4, L), 14.4, 14.9, CREAM, .4)
w.slab(P, L, 5.3, 5.6, CREAM, .5)
w.slab(P, L, 5.6, 6.0, CREAM, .35)
balustrade(w, P+.2, L-.2, 6.0, .25, .9)
w.slab(P, L+.1, 14.9, 15.3, CREAM, .5); w.slab(P, L+.1, 15.3, 16.0, CREAM, .75)
w.slab(0, P, 5.75, 6.05, CREAM, .5)

save('operett', [((359, -689, 8), (385, -707, 9)), ((337, -649, 40), (385, -707, 8)), ((372, -695, 3), (384, -707, 11))], centre=(385, -705))

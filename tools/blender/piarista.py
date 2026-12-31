"""The Piarist centre, the white front towards the Danube, after a photograph: a banded ground floor with tall arched
doors, giant pilasters round two floors of windows with garlands, two floors of small ones, and the slate roof with its
lantern."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import save, quad, box, lathe
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.83, .81, .76), (.68, .66, .62), (.91, .89, .84), (.76, .74, .69)
classical.FRAME, classical.DOOR = (.80, .80, .78), (.20, .13, .08)
from classical import *

STONEC, TRIM = classical.STONE, classical.WHITE
SLATE, DARK = (.42, .45, .50), (.12, .12, .12)
A, B = np.array((-239.3, 496.4)), np.array((-214.2, 542.8))
D = (B-A)/np.linalg.norm(B-A); OUT = np.array((-D[1], D[0])); LEN = float(np.linalg.norm(B-A))
TOP = 22.0
w = wall(A, B, OUT, .9)

for u, s in ((0, -1), (LEN, 1)):
    quad(w(u, -2.5, -1.0), w(u, -2.5), w(u, TOP), w(u, TOP, -1.0), STONEC, (D[0]*s, 0, D[1]*s))
w.rect(0, LEN, -2.5, TOP, STONEC, 0.0)
w.slab(0, LEN, -2.5, 1.0, classical.BASE, .25)
for h in np.arange(1.5, 7.6, .55): w.rect(0, LEN, h, h+.07, classical.SHADE, .02)
w.slab(0, LEN, 8.0, 8.6, TRIM, .45)

pw = 7.5                                       # the end pavilions, the seven bays between them
bay = (LEN-2*pw)/7
for k in range(7):
    u = pw+bay*(k+.5)
    arched(w, u, -.3, 7.0, 2.5, .05)
    for x in (-.6, .6): w.rect(u+x-.04, u+x+.04, -.3, 5.4, DARK, .14)
    w.slab(u-1.3, u+1.3, 9.0, 10.1, TRIM, .2); w.slab(u-.8, u+.8, 9.25, 9.85, classical.SHADE, .26)
    arched(w, u, 10.6, 4.4, 2.0, .03)
    for x in (-.7, -.35, 0, .35, .7): h = 15.75-.35*(1-(x/.7)**2); w.slab(u+x-.19, u+x+.19, h-.22, h+.18, TRIM, .2)   # garland
    w.slab(u-1.2, u+1.2, 16.0, 16.3, TRIM, .15)
    for x in (-.65, .65): square(w, u+x, 16.6, 1.5, .85, .03, hood=False); square(w, u+x, 19.6, 1.4, .85, .03, hood=False)
for k in range(8):
    u = pw+bay*k
    w.slab(u-.42, u+.42, 8.6, 18.4, TRIM, .28); w.slab(u-.6, u+.6, 17.6, 18.4, TRIM, .4)
for u0, u1 in ((0, pw), (LEN-pw, LEN)):
    m = (u0+u1)/2
    for h in np.arange(9.1, 18.0, .75): w.rect(u0, u0+1.6, h, h+.09, classical.SHADE, .03); w.rect(u1-1.6, u1, h, h+.09, classical.SHADE, .03)
    for x in (-1.0, 1.0): square(w, m+x, 2.6, 2.2, 1.1, .05); square(w, m+x, 11.0, 3.0, 1.2, .05); square(w, m+x, 16.6, 1.5, .9, .03, hood=False); square(w, m+x, 19.6, 1.4, .9, .03, hood=False)
    w.slab(m-1.9, m+1.9, 9.1, 10.2, TRIM, .2)
for h0, h1, e in ((18.4, 18.9, .55), (TOP-.55, TOP, .8), (TOP, TOP+.3, .95)): w.slab(0, LEN, h0, h1, TRIM, e)
for u in np.arange(.5, LEN-.3, .75): w.slab(u-.13, u+.13, TOP-.85, TOP-.55, TRIM, .5)

# the slate roof with a row of dormers, and the lantern over the middle
def r(u, h, e): return w(u, h, e)
quad(r(0, TOP+.3, .6), r(LEN, TOP+.3, .6), r(LEN-2.5, TOP+4.6, -3.6), r(2.5, TOP+4.6, -3.6), SLATE, (OUT[0], .8, OUT[1]))
for u, v, s in ((0, 2.5, -1), (LEN, LEN-2.5, 1)):
    q = r(v, TOP+4.6, -3.6); quad(r(u, TOP+.3, .6), r(u, TOP+.3, -6.0), q, q, SLATE, (D[0]*s, .8, D[1]*s))
    quad(r(u, TOP+.3, -6.0), r(v, TOP+4.6, -3.6), q, q, SLATE, (D[0]*s, .8, D[1]*s))
for u in np.arange(3.5, LEN-3, 2.6):
    w.slab(u-.6, u+.6, TOP+1.2, TOP+2.4, TRIM, -.3); w.rect(u-.4, u+.4, TOP+1.35, TOP+2.15, classical.GLASS, -.27)
    quad(r(u-.75, TOP+2.4, -.2), r(u+.75, TOP+2.4, -.2), r(u+.75, TOP+2.6, -2.0), r(u-.75, TOP+2.6, -2.0), SLATE, (0, 1, 0))
    for x, s in ((-.6, -1), (.6, 1)): quad(r(u+x, TOP+1.2, -.3), r(u+x, TOP+1.2, -1.2), r(u+x, TOP+2.4, -2.0), r(u+x, TOP+2.4, -.3), SLATE, (D[0]*s, 0, D[1]*s))
m = LEN/2; c = xz(w, m, -4.2)
box(c, w.d, TOP+3.0, TOP+6.2, 4.6, 3.0, SLATE)
box(c, w.d, TOP+6.2, TOP+6.5, 4.9, 3.3, DARK)
for x in (-2.0, -1.0, 0, 1.0, 2.0):
    for y in (-1.3, 1.3): box(xz(w, m+x, -4.2+y), w.d, TOP+6.5, TOP+8.0, .14, .14, DARK)
box(c, w.d, TOP+8.0, TOP+8.3, 4.6, 3.0, DARK)
for u in (.8, pw, LEN-pw, LEN-.8): lathe(xz(w, u, -.2), [(.25, TOP+.3), (.12, TOP+.8), (.35, TOP+1.2), (.1, TOP+1.6), (0, TOP+2.1)], 8, TRIM)

M = A+D*LEN/2
save('piarista', [((*(M+OUT*48), 16), (*M, 13)), ((*(M+D*30+OUT*28), 8), (*M, 12)), ((*(M+OUT*30+D*-14), 40), (*M, 16))], tuple(M))

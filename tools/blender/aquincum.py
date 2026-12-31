"""The old museum of Aquincum, after a photograph: a white pavilion with two columns between piers and a pediment, a colonnaded wing
on each side, and a column with a figure in front. Coordinates are relative to the mapped middle of the house, h above the ground there."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import TAU, jit, quad, tri, P, lathe, save, Wall

A = np.array((.159, -.987))      # along the front
N = np.array((-.987, -.159))     # out of the front, to the west
WHITE, TRIM, STONE, DARK, ROOF, IRON = (.87, .85, .79), (.93, .91, .86), (.66, .62, .53), (.09, .09, .10), (.50, .52, .54), (.16, .16, .17)
random.seed(8)


def at(u, e): p = A*u+N*e; return (float(p[0]), float(p[1]))
def V(u, h, e): x, z = at(u, e); return P(x, h, z)


def block(u0, u1, e0, e1, h0, h1, col, top=True):
    """a box in the house's own axes"""
    for a, b, o in (((u0, e1), (u1, e1), N), ((u1, e0), (u0, e0), -N), ((u1, e1), (u1, e0), A), ((u0, e0), (u0, e1), -A)):
        w = Wall(at(*a), at(*b), o); w.rect(0, w.L, h0, h1, col)
    if top: quad(V(u0, h1, e0), V(u1, h1, e0), V(u1, h1, e1), V(u0, h1, e1), col, (0, 1, 0))
    quad(V(u0, h0, e0), V(u1, h0, e0), V(u1, h0, e1), V(u0, h0, e1), col, (0, -1, 0))


def column(u, e, h0, h1, r, corinthian=True):
    block(u-r*1.5, u+r*1.5, e-r*1.5, e+r*1.5, h0, h0+.16, TRIM)
    cap = r*2.6 if corinthian else r*1.3
    lathe(at(u, e), [(r*1.3, h0+.16), (r*1.1, h0+.3), (r, h0+.36), (r*.99, h0+(h1-h0)*.4), (r*.82, h1-cap)], 14, STONE, jitter=.03)
    if corinthian:
        lathe(at(u, e), [(r*.9, h1-cap), (r*1.05, h1-cap*.66), (r*.95, h1-cap*.6), (r*1.3, h1-cap*.3), (r*1.1, h1-cap*.28), (r*1.55, h1-.1)], 10, TRIM, jitter=.09)
    else: lathe(at(u, e), [(r*.82, h1-cap), (r*1.25, h1-.1)], 14, TRIM, jitter=0)
    block(u-r*1.55, u+r*1.55, e-r*1.55, e+r*1.55, h1-.1, h1, TRIM)


def pane(w, u, h0, h1, r):
    """a dark door or window in a stone frame with bars"""
    w.slab(u-r-.14, u+r+.14, h1, h1+.22, TRIM, .09)
    for s in (-1, 1): w.slab(u+min(s*r, s*(r+.14)), u+max(s*r, s*(r+.14)), h0, h1, TRIM, .06)
    w.rect(u-r, u+r, h0, h1, DARK, .02)
    for k in (-1, 0, 1): w.slab(u+k*r*.5-.02, u+k*r*.5+.02, h0, h1, IRON, .045)
    w.slab(u-r, u+r, h0+(h1-h0)*.7, h0+(h1-h0)*.7+.05, IRON, .05)


def gable(u0, u1, e0, e1, h, rise, wallcol):
    """a roof with its ridge running back from the front, the triangles closed"""
    m = (u0+u1)/2
    for a, b, s in ((u0, m, -1), (u1, m, 1)):
        quad(V(a, h, e0), V(a, h, e1), V(b, h+rise, e1), V(b, h+rise, e0), ROOF, (A[0]*s, 1.5, A[1]*s))
        for k in range(1, int((e1-e0)/.6)):
            e = e0+k*.6; quad(V(a, h+.03, e-.025), V(a, h+.03, e+.025), V(b, h+rise+.03, e+.025), V(b, h+rise+.03, e-.025), (.40, .42, .44), (A[0]*s, 1.5, A[1]*s))
    for e, o in ((e1-.12, N), (e0+.02, -N)): tri(V(u0, h, e), V(u1, h, e), V(m, h+rise, e), wallcol) if o is N else tri(V(u1, h, e), V(u0, h, e), V(m, h+rise, e), wallcol)
    for a, b in ((u0, m), (m, u1)):                                   # the raking cornice
        ha, hb = (h, h+rise) if a == u0 else (h+rise, h)
        quad(V(a, ha-.02, e1+.05), V(b, hb-.02, e1+.05), V(b, hb+.24, e1+.05), V(a, ha+.24, e1+.05), TRIM, (N[0], 0, N[1]))
        quad(V(a, ha+.24, e1+.05), V(b, hb+.24, e1+.05), V(b, hb+.24, e1-.3), V(a, ha+.24, e1-.3), TRIM, (0, 1, 0))
        quad(V(a, ha-.02, e1+.05), V(b, hb-.02, e1+.05), V(b, hb-.02, e1-.3), V(a, ha-.02, e1-.3), TRIM, (0, -1, 0))


# the platform and the steps
block(-18.8, 18.8, -5.6, 5.6, -1.5, .75, STONE)
for k in range(4): block(-3.6, 3.6, 5.6, 6.0+(3-k)*.42, -.5 if k == 0 else k*.19, (k+1)*.19, TRIM)
# the pavilion: walls, the porch between two piers, its columns, beam and pediment
block(-5, 5, -5.4, 2.6, .75, 8.0, WHITE, top=False)
for s in (-1, 1):
    block(*sorted((s*3.9, s*5.0)), 2.6, 5.0, .75, 6.6, WHITE)
    block(*sorted((s*3.82, s*5.08)), 2.6, 5.1, .75, 1.3, TRIM); block(*sorted((s*3.8, s*5.1)), 2.6, 5.12, 6.25, 6.6, TRIM)
    column(s*1.55, 4.55, .75, 6.6, .33)
block(-5.05, 5.05, 2.5, 5.08, 6.6, 7.35, WHITE); block(-5.2, 5.2, 2.4, 5.22, 7.35, 7.5, TRIM); block(-5.15, 5.15, -5.55, 5.18, 7.9, 8.15, TRIM)
block(-5.05, 5.05, 2.5, 5.0, 7.5, 7.9, WHITE, top=False)
for k in range(-8, 9): block(k*.19-.05, k*.19+.05, 5.0, 5.04, 7.58, 7.84, IRON)      # the lettering, too small to read
gable(-5.3, 5.3, -5.6, 5.15, 8.15, 1.75, WHITE)
w = Wall(at(-5, 2.6), at(5, 2.6), N); pane(w, 5.0, .75, 4.4, .85); pane(w, 2.2, 1.9, 3.7, .45); pane(w, 7.8, 1.9, 3.7, .45)
# the wings: a colonnade before a wall with tall windows, a flat beam and a low roof behind
for s in (-1, 1):
    u0, u1 = sorted((s*5.0, s*18.4))
    block(u0, u1, -5.2, 1.4, .75, 4.9, WHITE, top=False)
    w = Wall(at(u0, 1.4), at(u1, 1.4), N)
    for k in range(5): pane(w, (k+.5)*w.L/5, 1.1, 3.8, .55)
    for k in range(5): column(s*(6.2+k*2.9), 3.7, .75, 4.3, .24, False)
    block(u0, u1+(.15 if s > 0 else 0), 1.4, 4.2, 4.3, 4.85, WHITE); block(u0-(.2 if s < 0 else 0), u1+(.2 if s > 0 else 0), -5.4, 4.4, 4.85, 5.05, TRIM)
    for a, b, o in (((u0, 4.2), (u1, 4.2), 1), ((u1, -5.2), (u0, -5.2), -1)):
        quad(V(a[0], 5.05, a[1]), V(b[0], 5.05, b[1]), V(b[0], 5.95, -.5), V(a[0], 5.95, -.5), ROOF, (N[0]*o, 2, N[1]*o))
    e = s*18.4
    for p, q in ((4.2, -.5), (-.5, -5.2)):
        hp, hq = (5.05, 5.95) if p == 4.2 else (5.95, 5.05); tri(V(e, 5.05, p), V(e, hp, p), V(e, hq, q), WHITE); tri(V(e, hq, q), V(e, hp, p), V(e, 5.05, p), WHITE)
        tri(V(e, 5.05, p), V(e, hq, q), V(e, 5.05, q), WHITE); tri(V(e, 5.05, q), V(e, hq, q), V(e, 5.05, p), WHITE)
    w = Wall(at(s*18.4, -5.2), at(s*18.4, 1.4), A*s)
    for u in (1.6, 4.9): pane(w, u, 1.6, 3.8, .5)
# the column with a figure, standing before the north wing
block(9.3, 10.7, 8.3, 9.7, -.5, 1.2, STONE); block(9.2, 10.8, 8.2, 9.8, 1.2, 1.4, TRIM)
column(10, 9, 1.4, 6.4, .25)
lathe(at(10, 9), [(.24, 6.4), (.3, 6.45), (.22, 6.9), (.16, 7.35), (.2, 7.55), (.1, 7.65), (.14, 7.82), (.11, 8.0), (0, 8.06)], 10, STONE, jitter=.06)

c = at(0, 0)
save('aquincum', views=[((-34, 2, 8), (0, 0, 3.5)), ((-24, -26, 14), (0, 0, 3)), ((-15, 8, 2), (0, -3, 4))], centre=c)

"""The Andrássy palace on Bem rakpart, the front on the Danube, after photographs: a rusticated ground floor with tall
arched windows behind grilles, three floors of framed windows, and in the middle the glazed bay over the iron porch."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import save, quad, box, lathe
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.69, .66, .54), (.57, .55, .45), (.77, .74, .62), (.55, .50, .44)
classical.FRAME, classical.DOOR = (.72, .72, .68), (.10, .09, .08)
from classical import *

PLASTER, TRIM, ROUGH = classical.STONE, classical.WHITE, classical.BASE
GREEN, IRON = (.55, .56, .43), (.09, .09, .09)
OUT = (.975, -.224)
TOP = 22.0


def ground(w, u0, u1, e=0.0):
    w.rect(u0, u1, -2.5, 6.0, GREEN, e)
    for h in np.arange(1.7, 5.9, .55): w.rect(u0, u1, h, h+.06, classical.SHADE, e+.02)
    w.slab(u0, u1, -2.5, 1.3, ROUGH, e+.16); w.slab(u0, u1, 6.0, 6.5, TRIM, e+.35)


def grille(w, u, e):
    r, sill, spring = 1.15, 1.7, 4.1
    arch(w, u, sill, spring, r, classical.GLASS, e+.05); archivolt(w, u, spring, r, .28, e+.16)
    for k in range(-2, 3): w.rect(u+k*.42-.025, u+k*.42+.025, sill, spring+math.sqrt(max(r*r-(k*.42)**2, 0)), IRON, e+.12)
    for h in np.arange(sill+.3, spring+.5, .5): w.rect(u-r, u+r, h, h+.04, IRON, e+.12)


def window(w, u, sill, h, wd, kind, e):
    square(w, u, sill, h, wd, e, hood=False)
    if kind == 'tri':                                                    # a triangular pediment
        a, b, c = w(u-wd/2-.45, sill+h+.45, e+.3), w(u+wd/2+.45, sill+h+.45, e+.3), w(u, sill+h+1.15, e+.3)
        quad(a, b, c, c, TRIM, O(w)); w.slab(u-wd/2-.45, u+wd/2+.45, sill+h+.3, sill+h+.45, TRIM, e+.38)
    elif kind == 'flat': w.slab(u-wd/2-.34, u+wd/2+.34, sill+h+.45, sill+h+.65, TRIM, e+.32)
    w.slab(u-wd/2-.1, u+wd/2+.1, sill-.9, sill-.25, classical.SHADE, e+.06)


def upper(w, u0, u1, e=0.0):
    w.rect(u0, u1, 6.0, TOP, PLASTER, e)
    for h in (11.4, 16.6): w.slab(u0, u1, h, h+.3, TRIM, e+.22)
    w.slab(u0, u1, TOP-1.3, TOP-.6, classical.SHADE, e+.12)
    for u in np.arange(u0+.35, u1-.2, .75): w.slab(u-.12, u+.12, TOP-.6, TOP-.25, TRIM, e+.5)
    w.slab(u0, u1, TOP-.25, TOP+.3, TRIM, e+.75)
    w.slab(u0, u1, TOP+.3, TOP+1.2, PLASTER, e+.1); w.slab(u0, u1, TOP+1.2, TOP+1.4, TRIM, e+.25)


def floors(w, u, e, wd=1.35):
    window(w, u, 7.6, 2.8, wd, 'tri', e); window(w, u, 12.7, 2.7, wd, 'flat', e); window(w, u, 17.6, 2.2, wd, 'none', e)


PARTS = [((-1121.0, -366.0), (-1117.2, -349.3), 4, .45), ((-1117.2, -349.3), (-1114.0, -336.0), 3, .95),
         ((-1114.0, -336.0), (-1109.8, -317.8), 4, .45)]
WALLS = [wall(a, b, OUT, F) for a, b, n, F in PARTS]
for s, v, w in zip((-1, 1), WALLS, WALLS[1:]):                                     # the returns of the middle part
    for h0, h1, col in ((-2.5, 6.0, GREEN), (6.0, TOP+1.4, PLASTER)):
        quad(v(v.L, h0, 0), w(0, h0, 0), w(0, h1, 0), v(v.L, h1, 0), col, (s*w.d[0], 0, s*w.d[1]))
for k, (w, (a, b, n, F)) in enumerate(zip(WALLS, PARTS)):
    L = w.L
    ground(w, 0, L); upper(w, 0, L)
    for u in (.3, L-.3):
        w.slab(u-.3, u+.3, 6.5, TOP-1.3, TRIM, .12)
    p = L/n
    for i in range(n):
        u = (i+.5)*p
        if k != 1:
            grille(w, u, 0); floors(w, u, 0)
    if k != 1: continue
    C = L/2
    # the carriage way under the iron porch
    arch(w, C, 0, 3.6, 1.7, classical.DOOR, .06); archivolt(w, C, 3.6, 1.7, .35, .18)
    for u in (C-4.2, C+4.2): grille(w, u, 0)
    for u in (C-4.3, C+4.3): floors(w, u, 0, 1.3)
    window(w, C, 17.6, 2.2, 3.2, 'none', 0)
    for u in (C-4.6, C-1.9, C+1.9, C+4.6):                             # thin iron posts and their brackets
        lathe(xz(w, u, 2.0), [(.14, 0), (.09, .5), (.08, 5.6), (.16, 6.0)], 8, IRON)
    w.slab(C-5.0, C+5.0, 6.0, 6.4, IRON, 2.2)
    for u in np.arange(C-4.9, C+5.0, .28): box(xz(w, u, 2.15), w.d, 6.4, 7.45, .05, .05, IRON)
    w.slab(C-5.0, C+5.0, 7.45, 7.55, IRON, 2.22)
    # the bay of two floors
    w.slab(C-2.6, C+2.6, 6.4, 16.6, PLASTER, 1.1)
    for h0 in (7.4, 12.4):
        for u in (C-1.6, C, C+1.6): square(w, u, h0, 3.3, 1.15, 1.1, hood=False)
        w.slab(C-2.75, C+2.75, h0+3.75, h0+4.15, TRIM, 1.35)
    for u in (C-2.45, C-.8, C+.8, C+2.45): w.slab(u-.17, u+.17, 6.4, 16.6, TRIM, 1.28)
    a, b, c = w(C-2.9, 16.6, 1.3), w(C+2.9, 16.6, 1.3), w(C, 18.0, 1.3)
    quad(a, b, c, c, TRIM, O(w))

mid = (-1115.0, -342.0)
save('andrassypalota', [((-1070, -340, 14), mid+(11,)), ((-1088, -385, 6), mid+(9,)), ((-1095, -325, 8), mid+(9,))], centre=mid)

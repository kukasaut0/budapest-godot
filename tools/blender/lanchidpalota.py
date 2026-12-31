"""Lánchíd Palota on Clark Ádám tér (Ybl, 1868), after a photograph: a red plinth, a banded ground floor with round-headed
windows, a floor of pedimented windows and one of hooded ones, end pavilions with arched windows, pilasters and attics."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import jit, quad, tri, box, lathe, save
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.82, .76, .63), (.69, .63, .52), (.89, .85, .74), (.76, .70, .58)
classical.FRAME = (.22, .13, .08)
from classical import *

random.seed(5)
RED, LEAD = (.52, .30, .22), (.42, .45, .47)
TOP = 21.0


def pointed(w, u, h, wd, e):
    quad(w(u-wd/2, h, e+.34), w(u+wd/2, h, e+.34), w(u, h+.55, e+.34), w(u, h+.55, e+.34), WHITE, O(w))
    w.slab(u-wd/2, u+wd/2, h-.18, h, WHITE, e+.4)


def front(w, u, door=False):      # one bay of the middle
    if door: arch(w, u, 0, 4.4, 1.15, DOOR, .14); archivolt(w, u, 4.4, 1.15, .4, .26)
    else:
        arched(w, u, 2.9, 3.0, 1.5, .08); w.rect(u-.6, u+.6, .9, 1.7, GLASS, .26); w.slab(u-.75, u+.75, 1.7, 1.95, WHITE, .3)
    square(w, u, 8.5, 3.0, 1.35, hood=False); pointed(w, u, 12.25, 2.1, 0)
    square(w, u, 14.6, 2.6, 1.35)


def pavilion(w, u0, u1):
    u = (u0+u1)/2; e = .35
    w.rect(u0, u1, 7.0, 19.0, STONE, e); rusticated(w, u0, u1, 6.4, e)
    for s in (u0, u1):      # the returns
        quad(w(s, -2.5, 0), w(s, -2.5, e), w(s, TOP, e), w(s, TOP, 0), SHADE, (w.d[0]*(1 if s == u1 else -1), 0, w.d[1]*(1 if s == u1 else -1)))
    for h, hh in ((2.6, 3.3), (8.5, 3.5), (14.4, 3.4)): arched(w, u, h, hh, 1.6, e+(.1 if h < 6 else 0))
    for x in (u0+.4, u1-.4):
        for h0, h1 in ((7.2, 13.0), (13.6, 19.0)): w.slab(x-.32, x+.32, h0, h1, WHITE, e+.2); w.slab(x-.45, x+.45, h1-.45, h1, WHITE, e+.32); w.slab(x-.45, x+.45, h0, h0+.5, WHITE, e+.32)
    w.slab(u0, u1, 6.4, 7.2, WHITE, e+.45); w.slab(u0, u1, 13.0, 13.6, WHITE, e+.3); entablature(w, u0, u1, 19.0, TOP, e)
    # the attic
    w.rect(u0+.2, u1-.2, TOP, TOP+2.2, STONE, e); balustrade(w, u0+.9, u1-.9, TOP+.4, e, 1.1)
    for x in (u0+.55, u1-.55): w.slab(x-.4, x+.4, TOP, TOP+2.2, WHITE, e+.25)
    w.slab(u0+.1, u1-.1, TOP+2.2, TOP+2.55, WHITE, e+.45)
    quad(w(u0+.2, TOP+2.55, e+.4), w(u1-.2, TOP+2.55, e+.4), w(u1-.7, TOP+3.1, -2.5), w(u0+.7, TOP+3.1, -2.5), LEAD, (0, 1, 0))
    for s, x in ((-1, u0+.2), (1, u1-.2)): quad(w(x, TOP, e), w(x, TOP, -2.5), w(x, TOP+3.1, -2.5), w(x, TOP+2.55, e), STONE, (w.d[0]*s, 0, w.d[1]*s))


def face(a, b, o, n, door=None):
    a, b = np.array(a), np.array(b); d = (b-a)/np.linalg.norm(b-a); w = wall(a-d*.45, b+d*.45, o, .25); L = w.L; P_ = 5.0
    rusticated(w, P_, L-P_, 6.4); w.rect(P_, L-P_, 6.4, 19, STONE); w.rect(0, L, -2.5, .2, RED, .4); w.slab(P_, L-P_, -.3, 2.2, RED, .2)
    step = (L-2*P_)/n
    for k in range(n):
        u = P_+step*(k+.5); front(w, u, k == door)
    for k in range(n+1):
        u = P_+step*k
        for h0, h1 in ((7.2, 13.0), (13.6, 19.0)): w.slab(u-.18, u+.18, h0, h1, BASE, .1)
    w.slab(P_, L-P_, 6.4, 7.2, WHITE, .45); w.slab(P_, L-P_, 7.2, 8.3, STONE, .12); w.slab(P_, L-P_, 13.0, 13.6, WHITE, .3); entablature(w, P_, L-P_, 19.0, TOP)
    pavilion(w, 0, P_); pavilion(w, L-P_, L)


face((-1096.5, -140.7), (-1062.5, -151.9), (.31, .95), 7)
face((-1107.5, -183.3), (-1097.2, -140.4), (-.97, .23), 9, 4)
face((-1062.5, -151.9), (-1073.3, -188.9), (.96, -.28), 8)

save('lanchidpalota', [((-1070, -95, 20), (-1081, -146, 11)), ((-1150, -110, 35), (-1085, -160, 8)), ((-1025, -130, 14), (-1075, -165, 11))], centre=(-1085, -165))

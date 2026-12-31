"""The Palace of Justice on Kossuth tér (Hauszmann, 1896), after photographs: rusticated ground floor with three arches, a
columned portico under a pediment, two towers, the bronze chariot, colonnaded wings and end pavilions with attics.
x z as in the city, h from the ground; the rest of the house is the mapped block, 25 m high."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import TAU, jit, quad, P, box, lathe, save

random.seed(11)
from classical import *

OUT = np.array((-1., 0.))
# windows and rustication come from the photograph (tools/hybrid/justice_flat.py)
square = arched = lambda *a, **k: None
def rusticated(w, u0, u1, top, e=0.0): w.rect(u0, u1, -2.5, top, STONE, e)


def wing(a, b, o=OUT, south=True):
    w = wall(a, b, o); L = w.L; rusticated(w, 0, L, 7.2); w.rect(0, L, 7.2, 21.7, STONE)
    w.slab(0, L, 7.2, 7.8, WHITE, .45); w.slab(0, L, 21.0, 21.7, WHITE, .6); balustrade(w, 0, L, 21.7)
    for k in range(7):
        u = 2.55+4.27*k; u = u if south else L-u
        if not .4 < u < L-.4: continue
        w.slab(u-.6, u+.6, 7.8, 9.4, STONE, .7); column(w, u, 9.4, 18.8, .42, .55)
        pier(w, u, 21.7, 0, 1.3); statue(xz(w, u, .05), 23.0, 1.35)


def pavilion(a, b, o=OUT):
    """the end of a wing: one great bay between paired pilasters, an attic with a cartouche above the cornice"""
    w = wall(a, b, o, 1.2); L = w.L; c = L/2
    for u0, d in ((0, 1), (L, -1)):      # the returns back to the wing
        side = np.array(w(u0, 0, 0))[[0, 2]]; q = side-w.o*1.4
        s = wall(q, side, -w.d*d, 0); rusticated(s, 0, s.L, 7.2); s.rect(0, s.L, 7.2, 22, STONE); entablature(s, 0, s.L, 18.8, 22.0)
    rusticated(w, 0, L, 7.2); w.rect(0, L, 7.2, 22, STONE)
    for u, wd in ((c, 2.6), (c-4.2, 1.4), (c+4.2, 1.4)):
        square(w, u, 1.3, 2.3, wd*.75, .1, False); square(w, u, 4.6, 1.5, wd*.7, .1, False)
        arched(w, u, 8.5, 5.6 if wd > 2 else 5.0, wd); (arched if wd > 2 else square)(w, u, 15.4, 4.4 if wd > 2 else 3.4, wd)
    w.slab(0, L, 7.2, 7.8, WHITE, .45); w.slab(0, L, 14.3, 14.7, WHITE, .25)
    for u in (.6, 1.6, c-2.8, c+2.8, L-1.6, L-.6):
        w.slab(u-.45, u+.45, 7.8, 9.4, STONE, .55); w.slab(u-.34, u+.34, 9.4, 18.2, WHITE, .3); w.slab(u-.52, u+.52, 18.2, 18.8, WHITE, .42)
    entablature(w, 0, L, 18.8, 22.0)
    # the attic, a block of its own on the roof
    K = [xz(w, u, e) for u, e in ((1.0, -.1), (L-1.0, -.1), (L-1.0, -7.0), (1.0, -7.0))]
    for i in range(4):
        p, q = np.array(K[i]), np.array(K[(i+1) % 4]); m = (p+q)/2-np.mean(K, 0); s = wall(p, q, m, 0)
        s.rect(0, s.L, 22, 30, STONE); s.slab(0, s.L, 25, 25.7, WHITE, .2); entablature(s, -.3, s.L+.3, 28.4, 30.2)
        for u in np.linspace(.5, s.L-.5, 4 if s.L > 9 else 2): s.slab(u-.35, u+.35, 25.7, 28.4, WHITE, .2)
        if i == 0:
            v = s.L/2; arch(s, v, 25.9, 26.7, 1.3, SHADE, .06); archivolt(s, v, 26.7, 1.3, .3, .2)
            statue(xz(s, v, .35), 26.0, .8)
    quad(*[P(x, 30.2, z) for x, z in K], SHADE, (0, 1, 0))
    for u in (1.3, L-1.3):
        statue(xz(w, u, -.3), 30.2, 1.35); urn(xz(w, u, -6.6), 30.2, 1.3)
    for u in (c-2.6, c+2.6): urn(xz(w, u, -.2), 30.2, 1.0)
    statue(xz(w, c, -.4), 30.2, 1.0)
    for u in (.6, L-.6): pier(w, u, 22.0); statue(xz(w, u, .05), 23.35, 1.2)


def tower_face(w):
    """one side of a tower above the main cornice, two stages"""
    c = w.L/2
    w.rect(0, w.L, 25, 33.5, STONE); arched(w, c, 26.8, 4.4, 2.2)
    for u in (.55, w.L-.55): w.slab(u-.45, u+.45, 25.6, 31.8, WHITE, .25)
    w.slab(0, w.L, 25, 25.6, WHITE, .35); entablature(w, -.45, w.L+.45, 31.8, 33.6)


def tower(c0):
    cx, cz = c0; h = 3.9
    K = [(cx-h, cz-h), (cx+h, cz-h), (cx+h, cz+h), (cx-h, cz+h)]
    for i, o in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
        tower_face(wall(K[i], K[(i+1) % 4], o, 0))
    for half, h0, h1 in ((3.1, 33.6, 41.0),):
        Q = [(cx-half, cz-half), (cx+half, cz-half), (cx+half, cz+half), (cx-half, cz+half)]
        for i, o in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
            s = wall(Q[i], Q[(i+1) % 4], o, 0); c = s.L/2
            s.rect(0, s.L, h0, h1, STONE); s.slab(0, s.L, h0, h0+.7, WHITE, .2)
            arch(s, c, 35.0, 37.6, 1.15, GLASS, .04); archivolt(s, c, 37.6, 1.15, .28, .14); s.slab(c-1.5, c+1.5, 34.7, 35.0, WHITE, .3)
            for u in (.55, s.L-.55): column(s, u, 34.3, 39.4, .27, .3, n=8)
            entablature(s, -.5, s.L+.5, 39.4, 41.2)
        quad(*[P(x, 41.2, z) for x, z in Q], SHADE, (0, 1, 0))
        for x, z in Q: urn((x, z), 41.2, 1.3)
    for x, z in K: statue((x-.0, z), 33.6, 1.0)
    quad(*[P(x, 33.6, z) for x, z in K], SHADE, (0, 1, 0))
    box((cx, cz), (1, 0), 41.2, 43.0, 4.2, 4.2, STONE); box((cx, cz), (1, 0), 43.0, 43.4, 4.8, 4.8, WHITE)
    for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)): urn((cx+s*2.0, cz+t*2.0), 43.4, .9)
    lathe((cx, cz), [(2.0, 43.4), (1.5, 44.4), (.6, 45.0), (0, 46.2)], 8, SHADE)


def centre(a, b):
    w = wall(a, b, OUT); L = w.L; c = L/2; TW = 7.8
    rusticated(w, 0, L, 8.4, 0); w.rect(0, L, 8.4, 25, STONE)
    for u0, u1, sgn in ((0, TW, 1), (L-TW, L, -1)):      # the tower fronts and their outer sides
        m = (u0+u1)/2
        square(w, m, 1.4, 2.4, 1.5, .1, False); square(w, m, 5.0, 1.8, 1.5, .1)
        arched(w, m, 10.0, 5.4, 2.3); square(w, m, 17.3, 2.9, 1.8)
        for u in (u0+.6, u1-.6): w.slab(u-.5, u+.5, 8.4, 21.0, WHITE, .3); w.slab(u-.65, u+.65, 20.4, 21.4, WHITE, .4)
        entablature(w, u0, u1, 21.4, 25.0)
        tower(xz(w, m, -3.9))
    for u0, sg in ((0, -1), (L, 1)):
        p = np.array(w(u0, 0, 0))[[0, 2]]; q = p-w.o*8.4; s = wall(p, q, w.d*sg, 0); m = s.L/2
        rusticated(s, 0, s.L, 8.4); s.rect(0, s.L, 8.4, 25, STONE)
        square(s, m, 1.4, 2.4, 1.5, .1, False); square(s, m, 5.0, 1.8, 1.5, .1)
        arched(s, m, 10.0, 5.4, 2.3); square(s, m, 17.3, 2.9, 1.8); entablature(s, 0, s.L, 21.4, 25.0)
    # the porch: the ground floor stands forward with three doorways, the columns on it
    f = wall(xz(w, TW+.6, 0), xz(w, L-TW-.6, 0), OUT, F=2.2); M = f.L; m = M/2
    rusticated(f, 0, M, 7.6)
    for u, sg in ((0, -1), (M, 1)):
        p = np.array(f(u, 0, 0))[[0, 2]]; s = wall(p-f.o*2.2, p, f.d*sg, 0); rusticated(s, 0, s.L, 7.6)
    for k in (-1, 0, 1):
        u = m+k*5.6
        arch(f, u, 0, 4.3, 1.75, DOOR, .14); archivolt(f, u, 4.3, 1.75, .55, .3)
        arch(f, u, 4.3, 4.3, 1.4, GLASS, .17)
        for s in (-1, 0, 1): f.rect(u+s*.85-.04, u+s*.85+.04, 0, 4.2, BRONZE, .18)
        for s in (-1, 1): f.slab(u+s*1.75, u+s*2.2, 0, 4.3, WHITE, .26)
    for u in (1.6, M-1.6): square(f, u, 1.4, 2.6, 1.3, .1); statue(xz(f, u+(1.6 if u < m else -1.6), .8), 1.6, 1.3)
    f.slab(-.2, M+.2, 7.6, 8.4, WHITE, .5)
    quad(f(0, 8.4, 0), f(M, 8.4, 0), f(M, 8.4, -2.6), f(0, 8.4, -2.6), SHADE, (0, 1, 0))
    balustrade(f, 0, M, 8.4, .1)
    # great windows behind the columns
    for k in (-1, 0, 1):
        arched(w, m+TW+.6+k*5.8, 10.4, 7.8, 3.2); square(w, m+TW+.6+k*5.8, 19.4, 1.7, 2.0, 0, False)
    for s in (-1, 1):
        arched(w, c+s*11.7, 10.4, 5.0, 1.5); square(w, c+s*11.7, 17.0, 3.0, 1.4)
    for x in (-11.0, -8.7, -2.9, 2.9, 8.7, 11.0): column(w, c+x, 9.6, 22.2, .62, 1.55, n=16); w.slab(c+x-.75, c+x+.75, 8.4, 9.6, WHITE, 2.35)
    entablature(w, c-12.4, c+12.4, 22.2, 25.6, 1.6)
    entablature(w, TW, c-12.4, 22.2, 25.6, .1); entablature(w, c+12.4, L-TW, 22.2, 25.6, .1)
    W, H = 13.2, 5.6; e = 2.3
    quad(w(c-W, 25.6, e), w(c+W, 25.6, e), w(c, 25.6+H, e), w(c, 25.6+H, e), STONE, O(w))
    for s in (-1, 1):
        a0, a1 = c+s*(W+.5), c; h0, h1 = 25.6, 25.6+H
        quad(w(a0, h0, e+.7), w(a1, h1, e+.7), w(a1, h1+.6, e+.7), w(a0, h0+.6, e+.7), WHITE, O(w))
        quad(w(a0, h0+.6, e+.7), w(a1, h1+.6, e+.7), w(a1, h1+.6, -1.5), w(a0, h0+.6, -1.5), SHADE, (w.d[0]*s, 1, w.d[1]*s))
        quad(w(a0, h0, e+.7), w(a1, h1, e+.7), w(a1, h1, e), w(a0, h0, e), SHADE, (0, -1, 0))
    for k in range(13):      # the sculpture of the tympanum
        x = (k-6)/6.6; hh = (1-abs(x))*H*.72; statue(xz(w, c+x*W*.95, e+.12), 25.75, max(hh, .9)/2.42*(1 if k % 2 else .86), WHITE, 6)
    balustrade(w, TW, c-W-.3, 25.6, .3); balustrade(w, c+W+.3, L-TW, 25.6, .3)
    # the attic behind the pediment and the chariot
    A = wall(xz(w, c-12.5, -1.8), xz(w, c+12.5, -1.8), OUT, F=0); v = A.L/2
    A.rect(0, A.L, 25, 31.2, STONE); balustrade(A, 0, v-4.6, 31.2); balustrade(A, v+4.6, A.L, 31.2)
    for u in (1.4, A.L-1.4): box(xz(A, u, -.4), A.d, 31.2, 33.0, 2.4, 1.4, WHITE); statue(xz(A, u, -.4), 33.0, 1.3); urn(xz(A, u+(1 if u < v else -1)*1.3, 0), 31.2, 1.2)
    box(xz(A, v, -1.4), A.d, 25, 33.6, 8.6, 3.4, STONE); box(xz(A, v, -1.4), A.d, 33.6, 34.2, 9.4, 4.0, WHITE)
    A.slab(v-3.2, v+3.2, 31.8, 33.0, WHITE, .36)
    d, o = w.d, w.o; base = np.array(xz(A, v, -1.0)); y = 34.2
    for k in (-2.4, -.8, .8, 2.4):      # four horses abreast
        q = base+d*k
        box(q, o, y+1.3, y+2.3, 1.9, .7, BRONZE)
        for fw, sd in ((-.7, -.2), (-.7, .2), (.75, -.2), (.75, .2)): lathe(tuple(q+o*fw+d*sd), [(.09, y), (.15, y+1.4)], 5, BRONZE)
        lathe(tuple(q+o*.95), [(.34, y+1.9), (.24, y+2.6), (.2, y+3.0)], 7, BRONZE); box(q+o*1.25, o, y+2.8, y+3.35, .85, .32, BRONZE)
    box(base-o*1.6, o, y, y+1.3, 1.2, 1.8, BRONZE); statue(tuple(base-o*1.6), y+1.0, 1.75, BRONZE)
    box(base-o*1.6+d*.75, d, y+3.9, y+4.6, .16, .16, BRONZE); lathe(tuple(base-o*1.6+d*.75), [(.06, y+2.6), (.06, y+5.6), (.3, y+5.8), (0, y+6.2)], 6, BRONZE)


centre((-525.7, -1127.7), (-527.3, -1176.2))
# south: wing from the porch to x = -1099, the end pavilion beyond; north: the same, mirrored
wing((-518.1, -1127.7), (-517.9, -1099.4)); pavilion((-518.2, -1099.4), (-518.6, -1088.3))
wing((-519.2, -1176.5), (-519.9, -1204.8), south=False); pavilion((-519.9, -1204.8), (-520.4, -1217.2))
box((-508, -1152), (0, 1), 21.5, 25.0, 45, 18, SHADE)      # the middle stands higher than the mapped block

import stone, sheets
from museum import F
V_, C_ = stone.V[:], stone.C[:]; stone.V.clear(); stone.C.clear(); sheets.NAMES.append('front')
for i, c in enumerate(C_):
    t = np.array(V_[3*i:3*i+3], float); n = np.cross(t[2]-t[0], t[1]-t[0]); ar = np.linalg.norm(n); n = n/max(ar, 1e-9)
    if n[0] > 0: n = -n if False else n
    front = ar > .02 and t[:, 0].mean() < -505 and tuple(c) != BRONZE and (n[0] < -.97 or n[0] < -.45 and t[:, 1].max() <= 22.0)
    if front: sheets.V.append(t); sheets.UV.append([(p[2]+1151.95, p[1]) for p in t]); sheets.K.append(0)
    else:
        stone.V.extend(V_[3*i:3*i+3]); stone.C.append((1., 0., 1.) if max(abs(c[k]-STONE[k]) for k in range(3)) < .02 else c)
sheets.save_panels('justice')
save('justice_base')

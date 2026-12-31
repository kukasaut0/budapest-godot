"""The Metropolitan Court on Markó utca, after photographs of its stonework: cream stone over a rusticated ground floor,
a cornice on consoles, the attic of yellow brick panels under a slate mansard, and on the Markó utca front the middle
with its Corinthian columns and the arms in bronze."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import quad, save, jit
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.75, .64, .45), (.60, .51, .36), (.83, .74, .56), (.62, .54, .40)
classical.FRAME, classical.DOOR = (.42, .36, .26), (.20, .13, .08)
from classical import *

ST, WH, SH = classical.STONE, classical.WHITE, classical.SHADE
BRICK, SLATE, BRONZE_, ZINC = (.80, .66, .40), (.30, .29, .31), (.21, .24, .21), (.45, .48, .50)


def mansard(w, u0, u1, h, hh, e0, col):
    quad(w(u0, h, e0), w(u1, h, e0), w(u1, h+hh*.75, e0-1.3), w(u0, h+hh*.75, e0-1.3), col, (w.o[0], .6, w.o[1]))
    quad(w(u0, h+hh*.75, e0-1.3), w(u1, h+hh*.75, e0-1.3), w(u1, h+hh, e0-3.2), w(u0, h+hh, e0-3.2), col, (w.o[0]*.3, 1, w.o[1]*.3))
    w.slab(u0, u1, h+hh*.75-.05, h+hh*.75+.18, ZINC, e0-1.2)


def front(a, b, o, middle=False):
    a, b = np.array(a), np.array(b); d = (b-a)/np.linalg.norm(b-a)
    w = wall(a-d*.35, b+d*.35, o, .4); L = w.L
    rusticated(w, 0, L, 7.2); w.rect(0, L, 7.2, 23.0, ST, 0)
    w.slab(0, L, 7.2, 7.55, WH, .35); w.slab(0, L, 7.55, 7.75, ST, .2)
    w.slab(0, L, 13.0, 13.25, WH, .2)
    w.slab(0, L, 18.3, 18.75, WH, .22)
    for u in np.arange(.4, L-.3, .95): w.slab(u-.14, u+.14, 18.75, 19.35, WH, .6)
    w.slab(-.3, L+.3, 19.35, 19.75, WH, .9); w.slab(-.3, L+.3, 19.75, 20.0, ST, 1.05)
    w.slab(0, L, 22.5, 22.75, WH, .25); w.slab(-.2, L+.2, 22.75, 23.0, WH, .45)
    n = max(int(round(L/4.6)), 1); n += middle and not n % 2; p = L/n; mid = n//2
    for i in range(n):
        u = (i+.5)*p
        if middle and abs(i-mid) <= 1: continue
        arched(w, u, 1.6, 4.3, 1.9, .14); archivolt(w, u, 4.95, 1.08, .3, .26)
        arched(w, u, 8.5, 3.9, 1.6, 0)
        for s in (-1, 1): w.slab(u+s*1.2-.16, u+s*1.2+.16, 8.3, 12.2, WH, .2)
        w.slab(u-1.55, u+1.55, 12.55, 12.85, WH, .45)
        square(w, u, 14.1, 3.2, 1.5, 0)
        w.slab(u-1.45, u+1.45, 20.55, 22.0, BRICK, .08)
        for k in range(1, 6): w.slab(u-1.45, u+1.45, 20.55+k*.24, 20.57+k*.24, SH, .1)
    for i in range(n+1):
        u = min(max(i*p, .3), L-.3); w.slab(u-.28, u+.28, 7.75, 18.3, WH, .14); w.slab(u-.22, u+.22, 20.1, 22.5, WH, .16)
    mansard(w, 0, L, 23.0, 3.6, .2, SLATE)
    for i in range(1, n, 2):
        u = i*p
        w.slab(u-.55, u+.55, 23.3, 24.7, WH, -.3); w.slab(u-.35, u+.35, 23.5, 24.5, GLASS, -.28); w.slab(u-.7, u+.7, 24.7, 24.95, ZINC, -.2)
    if not middle: return
    u0, u1 = L/2-p*1.5, L/2+p*1.5
    w.rect(u0-.6, u1+.6, 7.75, 18.3, SH, .02)
    for i in range(3):
        u = u0+(i+.5)*p
        arched(w, u, 8.5, 8.6, 2.2, .1); w.slab(u-1.2, u+1.2, 12.8, 13.3, WH, .35)
        arch(w, u, -.3, 4.6, 1.5, classical.DOOR, .42); archivolt(w, u, 4.6, 1.5, .5, .5)
        balustrade(w, u-p/2+.6, u+p/2-.6, 7.75, .2, 1.0)
    for k in range(4):
        u = u0+k*p
        w.slab(u-.7, u+.7, 7.75, 8.9, WH, .95); column(w, u, 8.9, 18.3, .45, .75)
    w.slab(u0-.9, u1+.9, 18.4, 20.0, WH, 1.25)
    c = L/2
    w.slab(c-3.3, c+3.3, 20.0, 23.0, WH, .5); w.slab(c-3.7, c+3.7, 23.0, 23.4, WH, .8)
    for i in range(10):
        a, b_ = math.pi*i/10, math.pi*(i+1)/10
        quad(w(c, 23.4, .6), w(c+3.0*math.cos(a), 23.4+1.5*math.sin(a), .6), w(c+3.0*math.cos(b_), 23.4+1.5*math.sin(b_), .6), w(c, 23.4, .6), ST, O(w))
        q = lambda r, t: w(c+r*math.cos(t), 23.4+r*.5*math.sin(t), .75)
        quad(q(3.0, a), q(3.4, a), q(3.4, b_), q(3.0, b_), WH, O(w))
    # the arms in bronze with their crown, drapery and two small shields
    for u, h, rx, ry, col, e in ((c, 22.3, 1.2, 1.5, BRONZE_, .62), (c, 22.3, .7, 1.0, (.34, .34, .27), .68), (c, 24.1, .6, .45, BRONZE_, .9), (c-2.6, 21.8, .4, 1.1, BRONZE_, .6), (c+2.6, 21.8, .4, 1.1, BRONZE_, .6)):
        for i in range(14):
            a, b_ = math.tau*i/14, math.tau*(i+1)/14
            quad(w(u, h, e), w(u+rx*math.cos(a), h+ry*math.sin(a), e), w(u+rx*math.cos(b_), h+ry*math.sin(b_), e), w(u, h, e), jit(col, .05), O(w))
    for s in (-1, 1):
        pts = [(c+s*(1.0+1.4*t), 23.0-1.3*math.sin(math.pi*t*.9)) for t in np.linspace(0, 1, 9)]
        for (a0, b0), (a1, b1) in zip(pts, pts[1:]): quad(w(a0, b0, .66), w(a1, b1, .66), w(a1, b1+.45, .66), w(a0, b0+.45, .66), WH, O(w))
        for u in (c+s*4.6, c+s*(p*1.5+.9)): urn(xz(w, u, .4), 23.0, 1.3)


def ret(a, b, o):
    w = wall(a, b, o, .42); L = w.L
    rusticated(w, 0, L, 7.2); w.rect(0, L, 7.2, 23.0, ST, 0)
    for h0, h1, e in ((7.2, 7.55, .35), (13.0, 13.25, .2), (18.3, 18.75, .22), (19.35, 20.0, .9), (22.75, 23.0, .45)): w.slab(-.2, L+.2, h0, h1, WH, e)
    mansard(w, -.4, L+.4, 23.0, 3.6, .2, SLATE)


# each long front steps forward in the middle
N, S = (.21, -.98), (.122, .993)
front((-183.6, -1280.6), (-158.2, -1275.1), N)
front((-157.8, -1277.4), (-135.6, -1272.7), N, True)
front((-136.1, -1270.4), (-110.5, -1264.9), N)
ret((-158.2, -1275.1), (-157.8, -1277.4), (-.98, -.21))
ret((-135.6, -1272.7), (-136.1, -1270.4), (.98, .21))
front((-110.5, -1264.9), (-129.1, -1152.0), (.987, .163))
front((-135.0, -1146.5), (-161.0, -1143.0), S)
front((-160.8, -1141.4), (-182.5, -1138.5), S)
front((-182.7, -1140.1), (-212.5, -1137.0), S)
ret((-161.0, -1143.0), (-160.8, -1141.4), (.993, -.122))
ret((-182.5, -1138.5), (-182.7, -1140.1), (-.993, .122))
front((-214.4, -1141.5), (-183.6, -1280.6), (-.976, -.216))

save('torvenyszek', [((-150, -1325, 16), (-147, -1273, 15)), ((-205, -1330, 45), (-150, -1250, 12)), ((-50, -1090, 70), (-160, -1200, 8))], centre=(-160, -1210))

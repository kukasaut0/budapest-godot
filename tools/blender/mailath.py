"""The Mailáth house on Úri utca, after a photograph: one floor over a banded tan ground storey, triangular and curved
window heads, statues in niches, grilles bellying out below and the carved stone gate; plainer on the other two sides."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import quad, save, jit
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.86, .81, .68), (.72, .66, .52), (.69, .60, .43), (.62, .50, .41)
classical.FRAME, classical.DOOR = (.80, .79, .74), (.36, .19, .12)
from classical import *

CREAM, TAN, TRIM, BASE = classical.STONE, (.66, .56, .39), classical.WHITE, classical.BASE
IRON, DARK, STATUE = (.11, .11, .12), (.55, .47, .33), (.60, .52, .40)
TOP = 10.8


def pediment(w, u, h, r, curved):
    w.slab(u-r, u+r, h, h+.16, TRIM, .3)
    pts = ([(u-r+2*r*t/10, h+.16+.55*math.sin(math.pi*t/10)) for t in range(11)] if curved
           else [(u-r, h+.16), (u, h+.82), (u+r, h+.16)])
    for (u0, h0), (u1, h1) in zip(pts, pts[1:]):
        quad(w(u0, h+.16, .1), w(u1, h+.16, .1), w(u1, h1, .1), w(u0, h0, .1), TRIM, O(w))
        quad(w(u0, h0, .08), w(u1, h1, .08), w(u1, h1, .36), w(u0, h0, .36), DARK, (0, 1, 0))
        quad(w(u0, h0-.02, .36), w(u1, h1-.02, .36), w(u1, h1+.16, .36), w(u0, h0+.16, .36), TRIM, O(w))


def window_up(w, u, curved):
    w.slab(u-.85, u+.85, 6.05, 9.0, TRIM, .1)
    w.rect(u-.55, u+.55, 6.3, 8.6, GLASS, .13)
    for a, b in ((u-.04, u+.04), (u-.55, u-.47), (u+.47, u+.55)): w.rect(a, b, 6.3, 8.6, classical.FRAME, .16)
    w.rect(u-.55, u+.55, 7.82, 7.92, classical.FRAME, .16)
    w.slab(u-.95, u+.95, 5.9, 6.08, TRIM, .3); w.slab(u-.7, u+.7, 5.1, 5.75, TRIM, .11)
    w.slab(u-.12, u+.12, 8.65, 9.2, TRIM, .2)
    pediment(w, u, 9.05, .95, curved)


def window_down(w, u):
    w.slab(u-.75, u+.75, 1.6, 3.9, TRIM, .14); w.rect(u-.55, u+.55, 1.75, 3.7, GLASS, .17)
    w.rect(u-.04, u+.04, 1.75, 3.7, classical.FRAME, .2)
    for k in range(7):
        x = u-.62+k*1.24/6
        w.slab(x-.022, x+.022, 2.5, 3.75, IRON, .3)
        for (h0, e0), (h1, e1) in (((2.5, .3), (2.0, .52)), ((2.0, .52), (1.6, .3))):
            quad(w(x-.025, h0, e0), w(x+.025, h0, e0), w(x+.025, h1, e1), w(x-.025, h1, e1), IRON, O(w))
    for h, e in ((3.55, .3), (2.5, .31), (2.0, .53)): w.slab(u-.66, u+.66, h, h+.06, IRON, e)
    w.slab(u-.9, u+.9, 4.3, 4.5, TRIM, .26); w.slab(u-.16, u+.16, 3.9, 4.3, TRIM, .22)
    w.slab(u-.95, u+.95, 1.25, 1.45, BASE, .34); w.rect(u-.4, u+.4, .3, .85, IRON, .2)
    for s in (-1, 1): w.slab(u+s*.72-.1, u+s*.72+.1, .1, 1.25, BASE, .28)


def niche(w, u):
    w.slab(u-.55, u+.55, 6.3, 9.2, TRIM, .08)
    arch(w, u, 6.4, 8.55, .42, DARK, .11)
    w.slab(u-.6, u+.6, 6.2, 6.4, TRIM, .34)
    statue(xz(w, u, .26), 6.4, .95, STATUE)


def house(a, b, o, plan):
    w = wall(a, b, o, .3); L = w.L; p = L/len(plan)
    w.rect(0, L, -2.5, 5.0, TAN, 0); w.rect(0, L, 5.0, TOP, CREAM, 0)
    w.slab(0, L, -2.5, 1.2, BASE, .15)
    h = 1.3
    while h < 4.6: w.slab(0, L, h+.05, h+.48, jit(TAN, .03), .07); h += .53
    w.slab(0, L, 5.0, 5.3, TRIM, .22); w.slab(0, L, 5.85, 6.0, TRIM, .1)
    w.slab(0, L, 9.9, 10.1, TRIM, .14)
    for x in np.arange(.2, L-.1, .42): w.slab(x, x+.18, 10.1, 10.35, TRIM, .3)
    w.slab(-.1, L+.1, 10.35, 10.6, TRIM, .55); w.slab(-.1, L+.1, 10.6, TOP, DARK, .7)
    for i, k in enumerate(plan):
        u = (i+.5)*p
        if k == 'N': niche(w, u)
        else: window_up(w, u, k in 'SG')
        if k != 'G': window_down(w, u)
    g = [(i+.5)*p for i, k in enumerate(plan) if k == 'G']
    if not g: return
    c = sum(g)/len(g)
    w.slab(c-2.35, c+2.35, -.3, 5.0, BASE, .2)
    arch(w, c, -.3, 2.9, 1.45, classical.DOOR, .24)
    w.rect(c-.04, c+.04, -.3, 4.3, IRON, .27)
    for s in (-1, 1):
        for h0 in (.5, 1.7): w.slab(c+s*.7-.45, c+s*.7+.45, h0, h0+.9, (.30, .15, .10), .28)
        w.slab(c+s*2.0-.3, c+s*2.0+.3, -.3, 4.5, BASE, .42); w.slab(c+s*2.0-.4, c+s*2.0+.4, 4.3, 4.6, BASE, .5)
    archivolt(w, c, 2.9, 1.45, .34, .34, BASE)
    w.slab(c-2.45, c+2.45, 4.6, 5.45, TAN, .4)
    for x in np.arange(c-2.2, c+2.2, .4): w.slab(x, x+.22, 4.78, 5.2, TRIM, .46)
    w.slab(c-2.65, c+2.65, 5.45, 5.75, BASE, .75)


A, B, C, D = np.array((-1853.1, -528.8)), np.array((-1876.1, -547.1)), np.array((-1902.3, -522.2)), np.array((-1879.1, -504.9))
house(B, A, (.622, -.782), 'TSSNTTNGGNTT')
house(C, B, (-.69, -.724), 'TTSSTTSSTTSSTT')
house(D, C, (-.598, .802), 'TTSSTTSSTTT')

save('mailath', [((-1838, -575, 8), (-1868, -538, 5)), ((-1856, -556, 3), (-1866, -539, 5)), ((-1920, -470, 25), (-1885, -525, 5))], centre=(-1876, -526))

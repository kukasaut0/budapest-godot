"""The Károlyi palace, after photographs: the two-storey Classicist front on Károlyi utca with round-headed windows,
a balcony on consoles over the carriage way and the iron arms on the attic, and the side on Ferenczy István utca."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import quad, save
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.78, .76, .69), (.68, .66, .60), (.84, .82, .76), (.60, .57, .52)
classical.FRAME, classical.DOOR = (.34, .40, .44), (.24, .17, .11)
from classical import *

IRON, LEAD, MARBLE = (.12, .13, .14), (.50, .53, .56), (.56, .45, .40)
ST, WH = classical.STONE, classical.WHITE
TOP = 15.6


def body(w, bays, end, gate):
    """end bays at both ends have hooded square windows upstairs; gate: the middle bays with doors and balcony"""
    L = w.L; p = L/bays; mid = bays//2
    w.rect(0, L, -2.5, TOP, ST, 0); w.slab(0, L, -2.5, .9, classical.BASE, .18)
    w.slab(0, L, 6.6, 6.95, WH, .25); w.slab(0, L, 7.6, 7.8, WH, .12)
    entablature(w, -.2, L+.2, 13.0, 14.5)
    w.slab(0, L, 14.5, TOP-.3, ST, .12); w.slab(-.2, L+.2, TOP-.3, TOP, WH, .35)
    for i in range(bays):
        u = (i+.5)*p
        if gate and abs(i-mid) <= 1:
            if i == mid:
                w.rect(u-1.75, u+1.75, -.3, 5.2, IRON, .06)
                for s in (-1, 1): w.slab(u+s*1.75-.25, u+s*1.75+.25, -.3, 5.5, MARBLE, .25)
                w.slab(u-2.0, u+2.0, 5.2, 5.55, MARBLE, .3)
            else:
                w.rect(u-.85, u+.85, -.3, 3.9, classical.DOOR, .1)
                for s in (-1, 1): w.slab(u+s*.95-.12, u+s*.95+.12, -.3, 4.1, WH, .2)
                w.slab(u-1.3, u+1.3, 4.35, 4.6, WH, .4)
        else:
            arched(w, u, 1.7, 3.9, 1.7, 0); archivolt(w, u, 4.75, .95, .3, .14)
        if i < end or i >= bays-end:
            square(w, u, 8.2, 3.3, 1.5, 0)
        else:
            arched(w, u, 7.9, 4.5, 1.75, 0); archivolt(w, u, 11.52, 1.0, .28, .14)
    for u in (end*p, L-end*p): w.slab(u-.2, u+.2, .9, 13.0, WH, .1)
    if not gate: return
    c = L/2; half = p*1.5+.4
    w.slab(c-half, c+half, 7.1, 7.55, MARBLE, 1.15)
    for u in (c-half+.3, c-p*.5-.45, c-p*.5+.1, c+p*.5-.1, c+p*.5+.45, c+half-.3):
        for k, e in enumerate((.35, .6, .9)): w.slab(u-.18, u+.18, 5.9+k*.4, 6.3+k*.4, MARBLE, e)
    w.slab(c-half, c+half, 8.55, 8.63, IRON, 1.12); w.slab(c-half, c+half, 7.7, 7.76, IRON, 1.12)
    for u in np.arange(c-half+.05, c+half, .28): w.slab(u-.025, u+.025, 7.55, 8.6, IRON, 1.1)
    # the arms in iron on the attic: shield, crown, two lions and their scrolls
    w.slab(c-5.2, c+5.2, TOP, TOP+.35, WH, .25)
    w.slab(c-.75, c+.75, TOP+.35, TOP+2.3, LEAD, .2); w.slab(c-.45, c+.45, TOP+.8, TOP+1.8, IRON, .24)
    w.slab(c-.85, c+.85, TOP+2.3, TOP+2.65, LEAD, .25)
    for k in range(5): w.slab(c-.8+k*.38, c-.66+k*.38, TOP+2.65, TOP+2.95, LEAD, .2)
    for s in (-1, 1):
        statue(xz(w, c+s*1.5, .1), TOP+.35, 1.5, LEAD)
        pts = [(c+s*(1.9+t*3.1), TOP+.45+1.0*(1-t)*abs(math.cos(t*7))) for t in np.linspace(0, 1, 14)]
        for (u0, h0), (u1, h1) in zip(pts, pts[1:]):
            quad(w(u0, h0, .15), w(u1, h1, .15), w(u1, h1+.3, .15), w(u0, h0+.3, .15), LEAD, O(w))


A, B, E = np.array((213.2, 647.0)), np.array((255.5, 704.6)), np.array((280.9, 599.1))
body(wall(A, B, (-.806, .592), .35), 19, 3, True)
body(wall(A, E, (-.578, -.817), .35), 22, 22, False)

save('karolyi', [((180, 700, 14), (235, 672, 8)), ((175, 610, 40), (245, 650, 6)), ((212, 690, 3), (236, 678, 12))], centre=(240, 655))

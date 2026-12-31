"""The Academy's Library on Arany János utca, after photographs: a cream block over a rusticated ground floor of tall
round-arched dark doors, three storeys of framed windows, arched on the quay, and a cornice on consoles."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import save
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.74, .65, .53), (.60, .52, .42), (.82, .74, .62), (.56, .49, .40)
classical.FRAME, classical.DOOR = (.20, .16, .12), (.14, .10, .07)
from classical import *

ST, WH, SH, BASE_ = classical.STONE, classical.WHITE, classical.SHADE, classical.BASE
TOP = 22.0
PTS = [(-624.0, -451.0), (-636.0, -449.1), (-637.7, -455.5), (-647.1, -454.2), (-645.9, -447.6), (-659.2, -445.5),
       (-660.5, -452.4), (-669.1, -451.2), (-668.1, -444.2), (-680.3, -442.3), (-684.0, -460.8), (-630.3, -469.0)]
AREA = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(PTS, PTS[1:]+PTS[:1]))


def front(a, b):
    a, b = np.array(a), np.array(b); d = (b-a)/np.linalg.norm(b-a)
    o = np.array((d[1], -d[0])) if AREA > 0 else np.array((-d[1], d[0]))
    quay, street = o[0] < -.9, o[1] < -.9
    w = wall(a-d*.35, b+d*.35, tuple(o), .4); L = w.L
    rusticated(w, 0, L, 7.2); w.rect(0, L, 7.2, TOP, ST, 0)
    w.slab(0, L, 0, .9, BASE_, .18)
    w.slab(0, L, 7.2, 7.55, WH, .4); w.slab(0, L, 7.55, 7.75, ST, .22)
    w.slab(0, L, 12.55, 12.85, WH, .22); w.slab(0, L, 16.85, 17.15, WH, .22)
    w.slab(0, L, 20.7, 21.0, WH, .2)
    for u in np.arange(.35, L-.2, .8): w.slab(u-.12, u+.12, 21.0, 21.5, WH, .55)
    w.slab(-.2, L+.2, 21.5, 21.85, WH, .85); w.slab(-.2, L+.2, 21.85, 22.05, ST, 1.0)
    w.slab(0, L, 22.05, 22.8, ST, .1); w.slab(0, L, 22.8, 22.95, WH, .25)
    n = int(L//3.7)
    if not n: return
    p = L/n
    for i in range(n):
        u = (i+.5)*p
        arched(w, u, 1.0, 4.9, 2.0, .14); archivolt(w, u, 4.9, 1.15, .35, .28)
        w.slab(u-.95, u+.95, 1.0, 4.2, classical.DOOR, .24); w.slab(u-.03, u+.03, 1.0, 4.2, SH, .26)
        middle = 1 < i < n-2
        if quay and middle:
            for h in (8.5, 13.4): arched(w, u, h, 3.1, 1.6, 0); archivolt(w, u, h+2.3, .95, .25, .22)
        else:
            square(w, u, 8.6, 3.1, 1.5, 0, True); square(w, u, 13.4, 2.8, 1.45, 0)
            w.slab(u-1.2, u+1.2, 16.35, 16.55, WH, .35)
        square(w, u, 17.8, 2.4, 1.35, 0)
        if street and i == n//2:
            for k in (-1, 1): column(w, u+k*1.6, 7.75, 12.5, .26, .5)
            balustrade(w, u-1.8, u+1.8, 7.75, .2, 1.0)
    if quay:
        for u in (.45, p*2, L-p*2, L-.45): w.slab(u-.3, u+.3, 7.75, 20.7, WH, .2)


for a, b in zip(PTS, PTS[1:]+PTS[:1]):
    front(a, b)

save('mtakonyvtar', [((-672, -510, 14), (-650, -465, 10)), ((-730, -480, 25), (-670, -450, 10)), ((-590, -380, 50), (-655, -455, 10))], centre=(-654, -456))

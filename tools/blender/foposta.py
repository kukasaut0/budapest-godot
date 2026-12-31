"""The Main Post Office (1873), after a photograph: a cream stone palace, a rusticated ground floor of great arches, two
storeys of round-arched windows between columns, an attic storey and a deep cornice; on Petőfi Sándor utca the middle
stands on columns with allegorical figures above them."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import save
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.78, .72, .60), (.63, .57, .46), (.86, .81, .70), (.55, .52, .46)
classical.FRAME, classical.DOOR = (.22, .17, .12), (.20, .13, .08)
from classical import *

ST, WH, SH, BASE_ = classical.STONE, classical.WHITE, classical.SHADE, classical.BASE
FIG = (.78, .76, .70)
PTS = [(-101.1, 304.6), (-56.5, 262.5), (-9.6, 289.3), (-8.9, 292.6), (-8.2, 295.7), (-64.4, 346.7), (-69.2, 341.1)]
AREA = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(PTS, PTS[1:]+PTS[:1]))
TOP = 23.6


def front(a, b, main):
    a, b = np.array(a), np.array(b); d = (b-a)/np.linalg.norm(b-a)
    o = np.array((d[1], -d[0])) if AREA > 0 else np.array((-d[1], d[0]))
    w = wall(a-d*.35, b+d*.35, tuple(o), .4); L = w.L
    rusticated(w, 0, L, 6.6); w.rect(0, L, 6.6, TOP, ST, 0)
    w.slab(0, L, 0, .8, BASE_, .2)
    w.slab(0, L, 6.6, 6.95, WH, .45); w.slab(0, L, 6.95, 7.2, ST, .25)
    w.slab(0, L, 12.7, 13.05, WH, .35); w.slab(0, L, 18.2, 18.5, WH, .28)
    w.slab(0, L, 21.6, 21.95, WH, .2)
    for u in np.arange(.35, L-.2, .85): w.slab(u-.13, u+.13, 21.95, 22.55, WH, .6)
    w.slab(-.2, L+.2, 22.55, 23.0, WH, .95); w.slab(-.2, L+.2, 23.0, 23.25, ST, 1.1)
    w.slab(0, L, 23.25, TOP, ST, .15)
    n = max(int(L//3.8), 1); p = L/n
    mid = range(n//2-2, n//2+3) if main and n > 6 else ()
    for i in range(n):
        u = (i+.5)*p
        arched(w, u, .9, 4.5, 2.3, .14); archivolt(w, u, 4.5, 1.3, .4, .3)
        arched(w, u, 8.0, 3.1, 1.55, 0); archivolt(w, u, 10.3, .95, .25, .24)
        arched(w, u, 13.8, 2.9, 1.45, 0); archivolt(w, u, 15.95, .9, .22, .22)
        w.slab(u-1.1, u+1.1, 17.35, 17.55, WH, .4)
        square(w, u, 19.1, 2.0, 1.25, 0)
        if i in mid: w.slab(u-.8, u+.8, .9, 3.6, classical.DOOR, .22)
    for i in range(n+1):
        u = min(max(i*p, .5), L-.5)
        if i in (0, 1, n-1, n) and n > 4:
            for h in np.arange(7.3, 21.4, .7): w.slab(u-.5, u+.5, h, h+.55, ST, .2)        # rusticated strips at the ends
        else:
            column(w, u, 7.3, 12.6, .2, .3); column(w, u, 13.1, 18.1, .18, .28)
    if mid:
        u0, u1 = mid[0]*p, (mid[-1]+1)*p
        for i in range(mid[0], mid[-1]+2): column(w, i*p, .9, 5.9, .38, .75)
        w.slab(u0-.6, u1+.6, 5.9, 6.95, WH, 1.25)
        balustrade(w, u0-.4, u1+.4, 7.0, 1.1, .9)
        for i in (mid[0], mid[1], mid[-1], mid[-1]+1):
            w.slab(i*p-.45, i*p+.45, 6.95, 8.0, ST, 1.2); statue(xz(w, i*p, .9), 8.0, 1.25, FIG)


for i, (a, b) in enumerate(zip(PTS, PTS[1:]+PTS[:1])):
    front(a, b, i == len(PTS)-1)

save('foposta', [((-135, 370, 12), (-80, 320, 11)), ((-160, 250, 45), (-60, 310, 8)), ((-101, 345, 8), (-80, 320, 10))], centre=(-55, 305))

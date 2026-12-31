"""The office block at 7-8 Széchenyi István tér (2001), after a photograph: a pale stone grid of deep square-cut windows,
a terracotta or turquoise strip beside them, glass bays on the square, red awnings and a curved zinc roof."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import save, quad
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.73, .71, .68), (.55, .54, .52), (.82, .81, .78), (.46, .44, .42)
from classical import wall

ST, SH, WH, BS = classical.STONE, classical.SHADE, classical.WHITE, classical.BASE
RED, TURQ, ZINC, AWN = (.50, .22, .17), (.56, .74, .73), (.50, .54, .58), (.46, .09, .10)
GLASS, FRAME = (.10, .15, .19), (.36, .39, .40)
PTS = [(-528.4, -309.8), (-557.7, -305.4), (-566.8, -331.4), (-575.3, -355.7), (-584.7, -382.6), (-539.3, -389.6),
       (-531.5, -390.8), (-526.4, -353.7), (-502.1, -357.6), (-496.4, -314.4)]
AREA = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(PTS, PTS[1:]+PTS[:1]))
TOP = 28.6


def window(w, u0, u1, h0, h1, mullions=1):
    w.rect(u0, u1, h0, h1, GLASS, .03)
    for k in range(1, mullions+1):
        u = u0+(u1-u0)*k/(mullions+1); w.slab(u-.04, u+.04, h0, h1, FRAME, .08)
    w.slab(u0-.1, u0, h0, h1, SH, .16); w.slab(u1, u1+.1, h0, h1, SH, .16)
    w.slab(u0-.1, u1+.1, h1, h1+.1, SH, .16); w.slab(u0-.1, u1+.1, h0-.12, h0, WH, .2)


def front(a, b):
    a, b = np.array(a), np.array(b); d = (b-a)/np.linalg.norm(b-a)
    o = np.array((d[1], -d[0])) if AREA > 0 else np.array((-d[1], d[0]))
    w = wall(a-d*.35, b+d*.35, tuple(o), .45); L = w.L; square = o[0] < -.8
    w.rect(0, L, 0, TOP, ST, 0)
    w.slab(0, L, 0, .5, BS, .12)
    n = max(int(L//3.2), 1); p = L/n
    bays = {n//4, n*3//4} if square and n > 6 else set()
    for i in range(n):
        u = (i+.5)*p
        window(w, u-p/2+.45, u+p/2-.45, .5, 4.1, 2)                 # shop fronts between the piers
        w.slab(u-p/2+.3, u+p/2-.3, 3.45, 3.62, AWN, .9); w.slab(u-p/2+.3, u+p/2-.3, 3.2, 3.45, AWN, .25) if i % 4 != 3 else None
        window(w, u-p/2+.35, u+p/2-.35, 5.4, 8.1, 2)                 # the wide windows of the first floor
        if i in bays:
            w.rect(u-p/2+.05, u+p/2-.05, 9.0, TOP-.6, TURQ, .015)
            for h in np.arange(9.9, TOP-2, 3.15):
                window(w, u-p/2+.3, u+p/2-.3, h, h+2.2, 2); w.slab(u-p/2, u+p/2, h-.5, h-.38, FRAME, .5)
            continue
        for f, h in enumerate(np.arange(9.7, TOP-2.5, 3.15)):
            shift = .14 if f % 2 else -.14
            window(w, u-.72+shift, u+.72+shift, h, h+2.15)
            col = RED if (i+f//2) % 3 else TURQ
            side = -1 if f % 2 else 1; x = u+shift+side*1.0
            w.rect(x-.17, x+.17, h-.55, h+2.6, col, .04)
    for i in range(n+1):
        u = i*p; w.slab(u-.18, u+.18, 0, 4.5, ST, .3)
        w.slab(max(u-.07, 0), min(u+.07, L), 4.5, 9.0, RED, .09)
    w.slab(0, L, 4.3, 4.75, WH, .35); w.slab(0, L, 8.55, 8.85, WH, .15)
    w.slab(-.1, L+.1, TOP-.35, TOP, WH, .5)
    out = (o[0], .7, o[1])                                          # the curved roof, in three turns
    rise = [(TOP, .3), (30.0, -.5), (31.0, -1.8), (31.4, -3.8)]
    for (h0, e0), (h1, e1) in zip(rise, rise[1:]):
        quad(w(-e0, h0, e0), w(L+e0, h0, e0), w(L+e1, h1, e1), w(-e1, h1, e1), ZINC, out)


for a, b in zip(PTS, PTS[1:]+PTS[:1]):
    front(a, b)

save('roosevelt', [((-640, -300, 18), (-570, -345, 14)), ((-650, -420, 45), (-550, -350, 10)), ((-480, -270, 30), (-520, -330, 14))], centre=(-545, -347))

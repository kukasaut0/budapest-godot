"""The Fairy Palace, Könyves Kálmán körút 40 (a school of about 1910, now a library), after photographs: white
Hungarian secession walls with green windows, stepped gables, the four tall arched windows of the hall over the gate
and small turrets with pointed tiled caps."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import save, quad, lathe
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.87, .86, .83), (.72, .71, .68), (.93, .92, .89), (.60, .58, .54)
classical.FRAME, classical.DOOR, classical.GLASS = (.13, .24, .19), (.12, .20, .16), (.13, .18, .20)
from classical import *

TILE, DARK, RED = (.62, .27, .18), (.24, .16, .13), (.42, .16, .13)
WH, SH, BS, FR = classical.WHITE, classical.SHADE, classical.BASE, classical.FRAME
PTS = [(3365.0, 2214.8), (3357.5, 2228.5), (3324.6, 2210.5), (3328.0, 2204.3), (3325.6, 2203.0), (3329.7, 2195.4), (3338.4, 2200.2),
       (3336.6, 2203.6), (3339.8, 2205.3), (3352.2, 2182.6), (3347.7, 2180.1), (3349.3, 2177.3), (3344.5, 2174.7), (3351.4, 2162.0),
       (3357.4, 2165.4), (3359.1, 2162.3), (3363.0, 2164.4), (3375.3, 2142.0), (3373.3, 2141.0), (3371.6, 2144.1), (3362.2, 2139.0),
       (3364.0, 2135.7), (3331.4, 2117.8), (3336.6, 2108.3), (3402.4, 2144.4), (3396.2, 2155.7), (3394.2, 2154.5), (3392.2, 2158.1),
       (3388.3, 2156.0), (3390.3, 2152.2), (3384.4, 2148.9), (3373.2, 2169.3), (3375.8, 2170.8), (3372.4, 2176.9), (3374.2, 2177.9),
       (3370.2, 2185.0), (3367.9, 2183.8), (3365.2, 2188.7), (3362.7, 2187.3), (3349.7, 2211.1), (3355.6, 2214.4), (3357.6, 2210.7)]
RING = list(zip(PTS, PTS[1:]+PTS[:1]))
AREA = sum(a[0]*b[1]-b[0]*a[1] for a, b in RING)
TOP = 13.6


def turret(p, h, r=1.0):
    lathe(p, [(r, h-3.0), (r, h+1.6), (r*1.25, h+1.8), (r*1.25, h+2.0)], 8, WH)
    lathe(p, [(r*1.4, h+2.0), (r*.55, h+3.6), (.12, h+4.6), (.22, h+4.9), (0, h+5.3)], 8, DARK)


def gable(w, u, half, h, rise, e=0.0):
    """a stepped and waved gable: narrowing steps, each with its dark capping"""
    steps = 4
    for k in range(steps):
        hw = half*(1-k/steps); h0, h1 = h+rise*k/steps, h+rise*(k+1)/steps
        w.slab(u-hw, u+hw, h0, h1, classical.STONE, e+.25)
        for s in (-1, 1):
            x0, x1 = sorted((u+s*hw, u+s*(hw-half/steps*.8)))
            w.slab(x0-.1, x1+.1, h1, h1+.2, DARK, e+.34)
            w.slab(u+s*hw-.22, u+s*hw+.22, h1-.1, h1+.55, WH, e+.3)
    w.slab(u-.3, u+.3, h+rise, h+rise+.9, WH, e+.3); w.slab(u-.12, u+.12, h+rise+.9, h+rise+1.5, DARK, e+.3)
    w.rect(u-.28, u+.28, h+rise*.3, h+rise*.55, RED, e+.3)


def window(w, u, sill, h, wd, e=.02):
    w.rect(u-wd/2, u+wd/2, sill, sill+h, classical.GLASS, e+.03)
    for k in (-1, 0, 1): w.rect(u+k*wd/4-.035, u+k*wd/4+.035, sill, sill+h, FR, e+.06)
    w.rect(u-wd/2, u+wd/2, sill+h*.65, sill+h*.65+.08, FR, e+.06)
    for s in (-1, 1): w.slab(u+s*wd/2-.07, u+s*wd/2+.07, sill, sill+h, FR, e+.09)
    w.slab(u-wd/2-.2, u+wd/2+.2, sill-.2, sill, WH, e+.25); w.slab(u-wd/2-.15, u+wd/2+.15, sill+h, sill+h+.28, WH, e+.18)


def front(a, b):
    d = np.subtract(b, a); L0 = np.linalg.norm(d); d /= L0
    o = (d[1], -d[0]) if AREA > 0 else (-d[1], d[0])
    w = wall(a, b, o, .42); L = w.L
    w.rect(0, L, -2.5, TOP, classical.STONE, 0)
    w.slab(0, L, -2.5, 1.1, BS, .18)
    if L > 2.6:
        n = max(int(L//2.9), 1); p = L/n
        for i in range(n):
            u = (i+.5)*p; wd = min(p-.9, 1.7)
            arched(w, u, 1.6, 2.6, wd, .05); archivolt(w, u, 4.2-wd/2, wd/2, .25, .2, WH)
            window(w, u, 5.6, 2.6, wd); window(w, u, 9.6, 2.4, wd)
            for k in (-.5, 0, .5): w.slab(u+k-.09, u+k+.09, 8.6, 9.05, RED if k == 0 else WH, .12)
    w.slab(0, L, 4.7, 4.95, WH, .2)
    w.slab(-.1, L+.1, TOP-.3, TOP, WH, .45); w.slab(-.1, L+.1, TOP, TOP+.18, DARK, .5)
    if L > 8:
        gable(w, L/2, min(L*.2, 3.6), TOP, 3.2)


for a, b in RING:
    front(a, b)

# the hall bay over the gate, standing before the Könyves Kálmán front
d = np.array((-.487, .873)); o = np.array((.873, .487))
C = np.array((3373.6, 2179.2))
w = wall(C-d*9.5, C+d*9.5, o, .45); L = w.L; bay = L/4
w.rect(0, L, -2.5, TOP+1.2, classical.STONE, 0)
for u, s in ((0, -1), (L, 1)):                                              # its cheeks, back to the block
    q = w(u, 0, -3.0); q2 = w(u, 0, 0); side = (s*d[0], 0, s*d[1])
    quad((q[0], -2.5, q[2]), (q2[0], -2.5, q2[2]), (q2[0], TOP+1.2, q2[2]), (q[0], TOP+1.2, q[2]), classical.STONE, side)
w.slab(0, L, -2.5, 1.1, BS, .18)
for i in range(4):
    u = (i+.5)*bay
    if i in (0, 3):
        arched(w, u, 1.6, 2.6, 1.9, .05)
    window(w, u, 5.0, 2.0, 2.9)
    arched(w, u, 8.2, 4.6, 2.9, .05); archivolt(w, u, 12.8-1.45, 1.45, .4, .25, WH)
    w.slab(u-1.6, u+1.6, 7.35, 8.05, WH, .18)
for i in range(5):
    w.slab(i*bay-.4, i*bay+.4, -2.5, TOP+1.2, WH, .4)
w.rect(L/2-2.4, L/2+2.4, 0, 3.3, classical.DOOR, .12)                        # the gate under its wavy hood
for k in range(-2, 3): w.slab(L/2+k*1.0-.05, L/2+k*1.0+.05, 0, 3.3, DARK, .3)
for s in (-1, 1): w.slab(L/2+s*2.9-.45, L/2+s*2.9+.45, -2.5, 4.6, WH, .9); urn(xz(w, L/2+s*2.9, .7), 4.6, 1.0)
w.slab(L/2-2.6, L/2+2.6, 3.4, 4.3, WH, .8); w.slab(L/2-1.2, L/2+1.2, 4.3, 4.9, WH, .8); w.slab(L/2-2.7, L/2+2.7, 4.3, 4.45, DARK, .9)
w.slab(-.1, L+.1, TOP+.9, TOP+1.2, WH, .5); w.slab(-.1, L+.1, TOP+1.2, TOP+1.4, DARK, .55)
gable(w, L/2, 4.6, TOP+1.3, 4.6)
for i in (.5, 3.5): gable(w, i*bay, 1.7, TOP+1.3, 1.8)
for u in (-.2, L+.2): turret(xz(w, u, -.1), TOP+1.4, 1.1)
for p in ((3331.4, 2117.8), (3336.6, 2108.3), (3402.4, 2144.4), (3396.2, 2155.7), (3357.5, 2228.5), (3324.6, 2210.5)):
    turret(p, TOP+.4, .7)

save('tunderpalota', [((3440, 2200, 14), (3372, 2178, 9)), ((3470, 2130, 50), (3365, 2175, 8)), ((3405, 2180, 8), (3373, 2179, 10))],
     centre=(3363, 2170))

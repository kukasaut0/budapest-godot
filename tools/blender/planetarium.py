"""The TIT Planetarium in Nepliget: the low round house clad in pale stone under its deep ring eave, the ribbed green copper
dome, the black granite entrance with its steps and the yellow brick wing, on the mapped outline, after photographs on
Wikimedia Commons (looked at, not copied). No lettering.  blender -b --factory-startup -P tools/blender/planetarium.py [-- preview_folder]"""
import math, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
from museum import F, rect, slab, beam3
from classic import roof

TRAV = ((.74, .70, .61), (.68, .64, .55), (.79, .75, .66), (.62, .58, .50))
BRICK = ((.66, .44, .16), (.58, .37, .13), (.72, .50, .20), (.50, .31, .12))
GRANITE, DOME, DOME2, RIB, FRAME, DOOR, FELT = (.055, .055, .06), (.37, .47, .38), (.33, .42, .35), (.24, .31, .26), (.66, .68, .66), (.06, .09, .10), (.36, .35, .32)
random.seed(5)

ROUND = [(3539.0, 2280.7), (3535.5, 2275.2), (3530.4, 2271.2), (3524.3, 2268.9), (3517.7, 2268.7), (3511.5, 2270.6), (3506.4, 2273.9), (3503.3, 2270.6), (3501.0, 2272.6),
         (3498.6, 2275.8), (3496.9, 2278.2), (3495.9, 2280.2), (3494.3, 2285.4), (3494.2, 2289.1), (3494.8, 2296.1), (3497.3, 2302.7), (3501.4, 2308.4), (3506.9, 2312.8),
         (3513.5, 2315.5), (3520.4, 2316.4), (3527.4, 2315.4), (3530.6, 2314.3), (3533.8, 2312.5), (3531.0, 2308.2), (3535.0, 2305.1), (3536.7, 2302.6)]
WING = [(3544.2, 2304.7), (3544.2, 2314.8), (3552.8, 2315.1), (3558.7, 2315.0), (3558.5, 2282.7), (3545.8, 2282.3), (3546.0, 2285.2)]
# (the porch steps out of the circle on the map; the walls keep to the circle, the flat front stands before it)
ROUND = [tuple(float(c) for c in np.array((3518.0, 2292.5))+(np.array(p)-(3518.0, 2292.5))*min(1, 23.85/math.dist(p, (3518.0, 2292.5)))) for p in ROUND]
RING = ROUND+WING+[(3539.3, 2284.4)]
C0 = (3518.0, 2292.5)      # middle of the round part, radius 23.85
DC = (3519.2, 2289.7)      # middle of the dome, 26 m across


def walls():
    for i, (a, b) in enumerate(zip(RING, RING[1:]+RING[:1])):
        f = F(a, b, RING); brick = a in WING and b in WING
        if brick:
            rect(f, 0, f.L, -2, 0, BRICK[3])
            for y in np.arange(0, 4.6, .2):
                u = -random.random()
                while u < f.L:
                    w = random.uniform(.7, 1.5); rect(f, max(u, 0), min(u+w, f.L), y, min(y+.175, 4.6), random.choice(BRICK)); u += w
                rect(f, 0, f.L, min(y+.175, 4.6), min(y+.2, 4.6), (.42, .30, .17))
            slab(f, -.1, f.L+.1, 4.6, 4.85, -.2, .14, (.16, .15, .14))
        else:      # stone laid as narrow standing wedges, light and dark in turn
            n = max(int(round(f.L/.75)), 1); w = f.L/n; rect(f, 0, f.L, -2, .1, TRAV[3])
            for k in range(n):
                u = k*w; lo, hi = (.1, 4.3) if (k+i) % 2 == 0 else (4.3, .1)
                out = (f.o[0], 0, f.o[1])
                c1, c2 = jit(TRAV[0 if (k+i) % 2 == 0 else 2], .03), jit(TRAV[1], .03)
                quad(f(u, lo, .02), f(u+w, lo, .02), f(u+w/2, hi, .10), f(u+w/2, hi, .10), c1, out)
                quad(f(u, lo, .02), f(u+w/2, hi, .10), f(u, hi, .02), f(u, hi, .02), c2, out)
                quad(f(u+w, lo, .02), f(u+w, hi, .02), f(u+w/2, hi, .10), f(u+w/2, hi, .10), c2, out)
            rect(f, 0, f.L, 4.3, 4.4, TRAV[1])


walls()
roof([RING], 4.4, FELT)
# the ring eave, faced with stone slabs, and the roof behind it
lathe(C0, [(23.4, 4.25), (24.9, 4.3)], 96, TRAV[3])
for i in range(96): lathe(C0, [(24.9, 4.3), (24.9, 5.75)], 1, TRAV[(0, 2, 0, 1)[i % 4]], TAU*i/96+.003, TAU*(i+1)/96)
lathe(C0, [(24.9, 4.3), (24.86, 5.75)], 96, TRAV[3])
lathe(C0, [(24.95, 5.75), (24.95, 5.9), (23.9, 6.0), (13.4, 6.05)], 96, FELT)
# the dome
prof = [(13.15*math.cos(a), 6.6+11.4*math.sin(a)) for a in np.linspace(0, math.pi/2, 15)]; prof[-1] = (.02, 18.0)
lathe(DC, [(13.4, 6.0), (13.4, 6.55), (13.15, 6.6)], 96, RIB)
for i in range(48): lathe(DC, prof, 2, DOME if i % 2 else DOME2, TAU*i/48, TAU*(i+1)/48, jitter=.05)
for i in range(48):
    a = TAU*i/48; pts = [(DC[0]+(r+.05)*math.cos(a), h+.03, DC[1]+(r+.05)*math.sin(a)) for r, h in prof[:-1]]
    for p, q in zip(pts, pts[1:]): beam3(p, q, .12, .14, RIB)
lathe(DC, [(.7, 17.9), (.5, 18.3), (.1, 18.5), (.06, 19.6)], 12, RIB)

# the entrance, a flat black granite front with five double doors, looking north-west
o = np.array((-1., -1.))/math.sqrt(2); d = np.array((-o[1], o[0]))
m = np.array(C0)+o*24.05
f = F(tuple(m-d*6.7), tuple(m+d*6.7), [tuple(C0), tuple(m-d*6.7-o*3), tuple(m+d*6.7-o*3)])
slab(f, 0, 13.4, 3.35, 4.3, -2.2, .25, GRANITE)
slab(f, 0, 13.4, 4.3, 4.45, -2.2, .6, TRAV[1])
rect(f, .1, 13.3, .6, 3.35, DOOR, .02)
for k in range(6):
    u = k*(13.4-.6)/5; slab(f, u, u+.6, .6, 3.35, -.3, .25, GRANITE)
for k in range(5):
    u0 = .6+k*2.56; u1 = u0+1.96
    for u in (u0+.1, (u0+u1)/2, u1-.1): slab(f, u-.04, u+.04, .6, 3.3, 0, .09, FRAME)
    for y in (.6, 2.85, 3.25): slab(f, u0+.1, u1-.1, y, y+.07, 0, .09, FRAME)
    for u in ((u0+u1)/2-.18, (u0+u1)/2+.14): slab(f, u, u+.04, 1.3, 2.0, .06, .14, IRON)
for k in range(4): slab(f, -.6, 14.0, -1.5, .6-.15*k, -.2+.42*k, .25+.42*(k+1), jit(TRAV[1], .04))
slab(f, -1.4, -.6, -1.5, .75, -.2, 2.0, TRAV[3]); slab(f, 14.0, 14.8, -1.5, .75, -.2, 2.0, TRAV[3])

# the wing: its doors, the sundial over one of them, narrow windows
s = F((3544.2, 2315.0), (3558.7, 2315.0), RING)
for u in (3.0, 10.5):
    rect(s, u, u+1.9, .15, 3.0, DOOR, .12)
    for v in (u, u+.93, u+1.86): slab(s, v, v+.06, .15, 3.0, 0, .17, FRAME)
    for y in (2.35, 2.96): slab(s, u, u+1.9, y, y+.06, 0, .17, FRAME)
    slab(s, u-.3, u+2.2, -.4, .15, 0, .9, TRAV[1])
sundial = s.L-u-1.9
slab(s, u-.05, u+1.95, 3.05, 4.55, 0, .12, (.17, .14, .10))
for k in range(11):
    a = math.pi*(.08+.84*k/10); beam3(s(u+.95, 4.45, .15), s(u+.95-.9*math.cos(a), 4.45-1.3*math.sin(a), .15), .025, .025, (.55, .46, .28))
e = F((3558.7, 2315.0), (3558.5, 2282.7), RING)
for u in np.arange(2.5, e.L-3, 3.6):
    rect(e, u, u+1.0, 1.1, 3.4, DOOR, .04); slab(e, u-.08, u+1.08, 3.4, 3.52, 0, .12, TRAV[1]); slab(e, u-.08, u+1.08, .98, 1.1, 0, .12, TRAV[1]); slab(e, u+.47, u+.53, 1.1, 3.4, 0, .07, FRAME)

save('planetarium', views=[((3482, 2255, 7), (3515, 2288, 7)), ((3478, 2335, 22), (3522, 2292, 6)), ((3575, 2345, 16), (3540, 2295, 5))], centre=(3519, 2292))

"""The Eötvös utca front of the Historical Archives of State Security Services (7 Eötvös utca, Terézváros), after street
photographs: two storeys, symmetric. Five bays of arched windows between two end pavilions: in each pavilion a great
arched window between columns upstairs, below it the arched door (left) and a paired window (right); a rusticated
ground floor, a rosette frieze, a balustrade, pedimented upper windows and a carved frieze under the cornice.
It stands before the mapped house, whose wall here is left blank."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import jit, quad, save
from classical import wall, O, arch, column, balustrade, GLASS

random.seed(7)
UPPER, TRIM, ROUGH, JOINT, DOORC, IRON, WOOD = (.72, .66, .55), (.79, .73, .62), (.57, .53, .46), (.42, .39, .34), (.19, .12, .08), (.07, .07, .07), (.34, .17, .11)
A, B = np.array((800.7, -838.2)), np.array((784.7, -856.5))
n = np.array((-.753, .658))
if (B-A) @ np.array((n[1], -n[0])) < 0: A, B = B, A
w = wall(A, B, n, .25); L = w.L; o = O(w)
M = L/2
BAYS = [M+2.9*i for i in (-2, -1, 0, 1, 2)]     # window centres, the same on both storeys
ENDS = (2.9, L-2.9)                             # the pavilions: door on the left, paired window on the right


def flat(pts, e, col):
    for i in range(1, len(pts)-1): quad(w(*pts[0], e), w(*pts[i], e), w(*pts[i+1], e), w(*pts[i+1], e), col, o)


def prism(pts, e, col, back=0.0):
    """a flat piece e out with its edges carried back to the wall"""
    flat(pts, e, col)
    cu, ch = sum(p[0] for p in pts)/len(pts), sum(p[1] for p in pts)/len(pts)
    for i in range(len(pts)):
        (ua, ha), (ub, hb) = pts[i], pts[(i+1) % len(pts)]
        mu, mh = (ua+ub)/2-cu, (ha+hb)/2-ch
        quad(w(ua, ha, back), w(ub, hb, back), w(ub, hb, e), w(ua, ha, e), col, (w.d[0]*mu, mh, w.d[1]*mu))


def ring(u, spring, r, th, e, col, n_=10, gap=0.0, vary=0.0):
    """stones round an arch"""
    for i in range(n_):
        a, b = math.pi*i/n_+gap, math.pi*(i+1)/n_-gap
        q = lambda rr, t: (u+rr*math.cos(t), spring+rr*math.sin(t))
        prism([q(r, a), q(r+th, a), q(r+th, b), q(r, b)], e, jit(col, vary) if vary else col)


def window(u, sill, spring, r, glaze=GLASS, bar=TRIM, e=.12):
    arch(w, u, sill, spring, r, glaze, e, seg=8)
    w.rect(u-.04, u+.04, sill, spring+r-.03, bar, e+.02)
    w.rect(u-r, u+r, spring-.05, spring+.05, bar, e+.025)


# walls
w.rect(0, L, -1.5, 8.7, JOINT, 0)
w.rect(0, L, 8.7, 14.75, UPPER, 0)

# rusticated ground floor: blocks with open joints, bossed and rougher on the pavilions
h, k = 1.3, 0
while h < 7.4:
    u = -(k % 2)*.75
    while u < L:
        u0, u1 = max(u, 0), min(u+1.5, L)
        if u1-u0 > .15:
            end = u0 < 1.0 or u1 > L-1.0 or 3.9 < u0 < 4.6 or L-4.8 < u0 < L-4.1
            w.slab(u0+.03, u1-.03, h+.03, h+.51, jit(ROUGH, .08 if end else .035), .1 if end else .06)
        u += 1.5
    h += .54; k += 1

# plinth with the basement windows
for u0, u1 in ((0, ENDS[0]-1.2), (ENDS[0]+1.2, L)):
    w.slab(u0, u1, -1.5, 1.05, ROUGH, .14); w.slab(u0, u1, 1.05, 1.3, TRIM, .2)
w.slab(ENDS[0]-1.2, ENDS[0]+1.2, -1.5, 0, ROUGH, .2)
for u in BAYS+[ENDS[1]]:
    w.rect(u-.55, u+.55, .3, .8, IRON, .16)
    for x in (-.28, 0, .28): w.rect(u+x-.02, u+x+.02, .3, .8, ROUGH, .175)

# ground-floor windows: voussoirs, iron grilles, sills on consoles
for u in BAYS:
    ring(u, 5.25, .72, .72, .13, ROUGH, 9, .012, .07)
    ring(u, 5.25, .72, .16, .17, TRIM)
    for s in (-1, 1): w.slab(u+s*.72, u+s*.9, 3.05, 5.25, TRIM, .17)
    window(u, 3.05, 5.25, .72)
    for x in np.arange(-.56, .6, .16): w.rect(u+x-.016, u+x+.016, 3.05, 5.25+math.sqrt(.72**2-x*x)-.03, IRON, .165)
    for hh in (3.6, 4.4, 5.2): w.rect(u-.72, u+.72, hh-.02, hh+.02, IRON, .17)
    w.slab(u-1.02, u+1.02, 2.82, 3.05, TRIM, .36)
    for s in (-1, 1): w.slab(u+s*.82-.11, u+s*.82+.11, 2.35, 2.82, TRIM, .25)

# the door in the left pavilion
u = ENDS[0]
ring(u, 5.3, 1.2, .65, .15, ROUGH, 9, .012, .07)
ring(u, 5.3, 1.2, .16, .2, TRIM)
arch(w, u, 0, 5.3, 1.2, DOORC, .17, seg=12)
for i in range(7):                                                  # the iron fanlight
    t = math.pi*(i+.5)/7
    prism([(u+.05*math.sin(t), 5.3-.05*math.cos(t)), (u+1.15*math.cos(t)+.02, 5.3+1.15*math.sin(t)), (u+1.15*math.cos(t)-.02, 5.3+1.15*math.sin(t))], .19, IRON, .17)
w.slab(u-1.2, u+1.2, 5.15, 5.38, TRIM, .22)
w.rect(u-.025, u+.025, 0, 5.15, IRON, .19)
for s in (-1, 1):
    for h0, h1 in ((.35, 1.5), (1.75, 3.5), (3.75, 4.85)):
        w.slab(u+s*.6-.42, u+s*.6+.42, h0, h1, jit(DOORC, .02), .21)
        w.slab(u+s*.6-.22, u+s*.6+.22, h0+.25, h1-.25, DOORC, .24)

# the paired window in the right pavilion
u = ENDS[1]
ring(u, 5.25, 1.2, .65, .13, ROUGH, 9, .012, .07)
ring(u, 5.25, 1.2, .18, .2, TRIM)
arch(w, u, 3.0, 5.25, 1.2, TRIM, .11)
for s in (-1, 1):
    window(u+s*.55, 3.05, 4.9, .45, e=.14)
    for x in (-.22, 0, .22): w.rect(u+s*.55+x-.016, u+s*.55+x+.016, 3.05, 5.2, IRON, .175)
prism([(u+.34*math.cos(t*math.pi/4), 5.85+.34*math.sin(t*math.pi/4)) for t in range(8)], .19, ROUGH, .11)
prism([(u+.2*math.cos(t*math.pi/4), 5.85+.2*math.sin(t*math.pi/4)) for t in range(8)], .22, GLASS, .19)
w.slab(u-1.45, u+1.45, 2.8, 3.05, TRIM, .36)
for s in (-1, 1): w.slab(u+s*1.1-.12, u+s*1.1+.12, 2.3, 2.8, TRIM, .25)

# ground-floor entablature with the rosettes
w.slab(0, L, 7.4, 7.6, TRIM, .22)
w.slab(0, L, 7.6, 8.45, UPPER, .14)
for u in np.arange(.4, L-.2, .66):
    prism([(u+.23*math.cos(t*math.pi/3), 8.02+.23*math.sin(t*math.pi/3)) for t in range(6)], .2, TRIM, .14)
    w.rect(u-.06, u+.06, 7.96, 8.08, JOINT, .22)
w.slab(0, L, 8.45, 8.65, TRIM, .3); w.slab(0, L, 8.65, 8.9, TRIM, .48)

# the balustrade across the first floor: pedestals, with open balusters before each window
spans = [(u-.9, u+.9) for u in BAYS]+[(u-1.25, u+1.25) for u in ENDS]
for u0, u1 in spans:
    w.rect(u0, u1, 8.9, 9.95, JOINT, .06)
    balustrade(w, u0, u1, 8.9, e=.1, hh=.85)
last = 0
for u0, u1 in sorted(spans)+[(L, L)]:
    if u0-last > .05: w.slab(last, u0, 8.9, 9.98, TRIM, .45)
    last = u1

# ashlar joints upstairs
for hh in np.arange(10.45, 13.4, .5): w.rect(0, L, hh, hh+.02, JOINT, .015)

# upper windows: arches on little pilasters, consoles, entablature and a triangular pediment
for u in BAYS:
    ring(u, 11.6, .66, .17, .14, TRIM)
    for s in (-1, 1):
        w.slab(u+s*.66, u+s*.82, 9.95, 11.6, TRIM, .14)
        w.slab(u+s*1.02-.12, u+s*1.02+.12, 9.95, 12.55, TRIM, .2)
        w.slab(u+s*1.02-.14, u+s*1.02+.14, 12.0, 12.55, TRIM, .34)          # console
    window(u, 9.95, 11.6, .66, bar=WOOD)
    w.slab(u-1.22, u+1.22, 12.55, 12.78, TRIM, .42)
    prism([(u-1.14, 12.78), (u+1.14, 12.78), (u, 13.38)], .1, JOINT)          # sunk tympanum
    for s in (-1, 1): prism([(u+s*1.3, 12.78), (u+s*1.3, 12.94), (u, 13.62), (u, 13.44)], .46, TRIM)

# the pavilions: a great arched window between columns
for u in ENDS:
    ring(u, 12.0, 1.15, .24, .16, TRIM, 12)
    for s in (-1, 1): w.slab(u+s*1.15, u+s*1.39, 9.95, 12.0, TRIM, .16)
    window(u, 9.95, 12.0, 1.15, bar=WOOD)
    for x in (-.55, .55): w.rect(u+x-.035, u+x+.035, 9.95, 12.95, WOOD, .15)
    w.rect(u-1.15, u+1.15, 10.95, 11.03, WOOD, .15)
    for s in (-1, 1):
        w.slab(u+s*1.78-.34, u+s*1.78+.34, 9.95, 10.3, TRIM, .55)
        column(w, u+s*1.78, 10.3, 13.45, .19, .36, TRIM, n=8)
        prism([(u+s*.55, 13.45), (u+s*1.4, 13.45), (u+s*1.4, 12.6), (u+s*1.05, 13.0)], .2, jit(TRIM, .03))   # spandrel figures

# the upper entablature with its carved frieze, the dentils, the cornice and the parapet
w.slab(0, L, 13.62, 13.76, TRIM, .2)
w.slab(0, L, 13.76, 14.2, UPPER, .13)
for u in np.arange(.2, L-.15, .36):
    hh = random.uniform(.06, .14)
    w.rect(u-.12, u+.12, 13.98-hh, 13.98+hh, jit(TRIM, .06), .18)
w.slab(0, L, 14.2, 14.3, TRIM, .28)
for u in np.arange(.15, L-.1, .42): w.slab(u-.09, u+.09, 14.3, 14.45, TRIM, .5)
w.slab(0, L, 14.45, 14.62, TRIM, .68); w.slab(0, L, 14.62, 14.75, TRIM, .78)
w.slab(0, L, 14.75, 14.9, UPPER, .25)
for u in ENDS:
    w.slab(u-2.15, u+2.15, 13.76, 14.45, UPPER, .42)
    for x in np.arange(-1.6, 1.7, .4): w.slab(u+x-.13, u+x+.13, 13.9, 14.15, jit(TRIM, .06), .47)
    w.slab(u-2.2, u+2.2, 14.45, 14.78, TRIM, .86)
    w.slab(u-2.0, u+2.0, 14.78, 15.07, UPPER, .45)

m = (A+B)/2+n*.25
d = (B-A)/np.linalg.norm(B-A)
save('abtl', [((m[0]+n[0]*27, m[1]+n[1]*27, 7), (m[0], m[1], 7)),
              ((m[0]+n[0]*18-d[0]*20, m[1]+n[1]*18-d[1]*20, 1.6), (m[0]-d[0]*2, m[1]-d[1]*2, 6.5))], (m[0], m[1]))

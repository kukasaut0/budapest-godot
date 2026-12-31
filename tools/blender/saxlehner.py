"""The Andrássy út front of the Saxlehner palace, after photographs: a rusticated ground floor of arches, the wooden
portal between two winged bronze torch-bearers, and three storeys of stone with green bronze figures lying on the
first-floor pediments. It stands before the mapped house, whose wall here is left blank."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import jit, quad, tri, P, box, lathe, save
from classical import wall, arch, archivolt, O, GLASS

random.seed(54)
STONE, PALE, JOINT, GROUND = (.72, .66, .55), (.80, .75, .65), (.55, .50, .42), (.70, .64, .53)
WOOD, WOOD2, IRON, BRONZE, VERDI, FRAME = (.35, .18, .09), (.27, .13, .07), (.09, .09, .09), (.22, .27, .23), (.30, .55, .49), (.24, .15, .10)
A, B = np.array((25.6, -241.4)), np.array((51.7, -267.5))
out = np.array((-.707, -.707))
w = wall(A, B, out, .3); L = w.L; o = O(w)
p = L/7; H = 20.46


def beam(a, b, r, col):
    a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.linalg.norm(b-a)
    s = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); s /= np.linalg.norm(s); t = np.cross(d, s)
    ring = [math.cos(k)*s*r+math.sin(k)*t*r for k in np.arange(6)*math.tau/6]
    for u, v in zip(ring, ring[1:]+ring[:1]): quad(P(*(a+u)), P(*(a+v)), P(*(b+v*.75)), P(*(b+u*.75)), col, tuple(u+v))


def pt(u, h, e): return np.array(w(u, h, e))
def flat(pts, e, col):
    for i in range(1, len(pts)-1): quad(w(*pts[0], e), w(*pts[i], e), w(*pts[i+1], e), w(*pts[i+1], e), col, o)


# the walls: joints behind, blocks before
w.rect(0, L, -2.0, H, JOINT, -.02)
y, row = -.4, 0
while y < H-.9:
    h = .58 if y < 5.6 else .5
    u = -.9 if row % 2 else 0.0
    while u < L:
        a, b = max(u, 0), min(u+1.8, L)
        if b-a > .2: w.rect(a, b-.03, y, y+h-(.09 if y < 5.6 else .025), jit(GROUND if y < 5.6 else STONE, .035), 0)
        u += 1.8
    y += h; row += 1

# ground floor: seven arches, the door in the middle
for i in range(7):
    u = (i+.5)*p; door = i == 3
    r, spring = (1.45, 3.9) if door else (1.6, 3.5)
    sill = 0.0 if door else .55
    arch(w, u, sill, spring, r+.12, IRON, .12)
    for k in range(9):      # the wedge stones round the arch
        a, b = math.pi*k/9+.02, math.pi*(k+1)/9-.02; R = r+.12
        q = [(u+rr*math.cos(t), spring+rr*math.sin(t)) for rr, t in ((R, a), (R+.75, a), (R+.75, b), (R, b))]
        flat(q, .2, jit(PALE, .04))
    if door:
        w.rect(u-r, u+r, 0, spring, WOOD, .16); w.rect(u-.04, u+.04, 0, spring, WOOD2, .2)
        for s in (-1, 1):
            c = u+s*.72
            for h0, h1 in ((.3, 1.1), (1.3, 2.35), (3.05, 3.65)):
                w.slab(c-.5, c+.5, h0, h1, WOOD2, .22); w.rect(c-.36, c+.36, h0+.12, h1-.12, WOOD, .25)
            flat([(c-.62, 2.55), (c+.62, 2.55), (c, 2.98)], .34, WOOD2)
            w.rect(c-.24, c+.24, 1.45, 2.2, IRON, .27)
        w.slab(u-r, u+r, spring-.14, spring+.04, WOOD2, .3)
        for k in range(13):      # the iron fan over the door
            t = math.pi*k/12; beam(pt(u, spring+.05, .2), pt(u+r*.95*math.cos(t), spring+.05+r*.95*math.sin(t), .2), .03, BRONZE)
        for s in (-1, 1):      # the winged torch-bearers
            c = u+s*(r+.95)
            w.slab(c-.14, c+.14, 1.5, 3.6, BRONZE, .2)
            beam(pt(c, 1.6, .25), pt(c, 2.5, .55), .09, BRONZE); beam(pt(c, 2.4, .5), pt(c, 3.45, .75), .22, BRONZE)
            h = pt(c, 3.7, .8); lathe((h[0], h[2]), [(.08, 3.45), (.17, 3.65), (.14, 3.85), (0, 3.93)], 8, BRONZE)
            for side in (-1, 1):
                flat([(c+side*.1, 3.05), (c+side*.75, 3.95), (c+side*.55, 3.2)], .4, BRONZE)
                flat([(c+side*.1, 3.05), (c+side*.55, 3.2), (c+side*.45, 2.75)], .41, BRONZE)
            beam(pt(c, 3.3, .75), pt(c-s*.1, 3.45, 1.15), .07, BRONZE); beam(pt(c-s*.1, 3.1, 1.15), pt(c-s*.1, 4.2, 1.15), .06, BRONZE)
            f = pt(c-s*.1, 4.2, 1.15); lathe((f[0], f[2]), [(.07, 4.2), (.16, 4.35), (.1, 4.55), (0, 4.75)], 8, (.86, .80, .62))
    else:
        w.rect(u-r, u+r, sill, spring, GLASS, .16); arch(w, u, spring, spring, r, GLASS, .16)
        for x in (-.55, .55): w.rect(u+x-.04, u+x+.04, sill, spring+1.3, FRAME, .2)
        w.rect(u-r, u+r, spring-.07, spring+.07, FRAME, .21)
        w.slab(u-r-.2, u+r+.2, .2, .55, PALE, .3)

# bands and the main cornice
w.slab(0, L, 5.75, 6.25, PALE, .35); w.slab(0, L, 10.95, 11.25, PALE, .25); w.slab(0, L, 15.4, 15.65, PALE, .2)
w.slab(0, L, H-.95, H-.6, STONE, .25)
for u in np.arange(.4, L-.2, .7): w.slab(u-.13, u+.13, H-.6, H-.32, PALE, .6)
w.slab(-.1, L+.1, H-.32, H, PALE, .85)
# the quoins at the ends
for u0, u1 in ((0, .9), (L-.9, L)):
    for k, h in enumerate(np.arange(6.3, H-1.2, .62)): w.slab(u0 if k % 2 == 0 or u0 == 0 else u0+.2, u1 if k % 2 == 0 or u0 > 0 else u1-.2, h, h+.54, PALE, .14)


def window(u, sill, h, wd):
    w.rect(u-wd/2, u+wd/2, sill, sill+h, GLASS, .05)
    w.rect(u-.04, u+.04, sill, sill+h, FRAME, .08); w.rect(u-wd/2, u+wd/2, sill+h*.68, sill+h*.68+.08, FRAME, .08)
    for s in (-1, 1): w.slab(u+s*wd/2, u+s*(wd/2+.16), sill, sill+h, PALE, .12)
    w.slab(u-wd/2-.3, u+wd/2+.3, sill-.2, sill, PALE, .25)


def figure(u, h, s):      # one lying on a slope of the pediment, head to the middle
    beam(pt(u+s*1.15, h+.08, .42), pt(u+s*.62, h+.32, .45), .09, VERDI); beam(pt(u+s*.66, h+.3, .45), pt(u+s*.38, h+.78, .4), .17, VERDI)
    c = pt(u+s*.33, h+.95, .4); lathe((c[0], c[2]), [(.07, h+.82), (.14, h+.98), (.1, h+1.14), (0, h+1.2)], 8, VERDI)
    beam(pt(u+s*.45, h+.65, .5), pt(u+s*.85, h+.5, .55), .06, VERDI)


for i in range(7):
    u = (i+.5)*p
    # first floor: columns and a pediment
    window(u, 6.8, 2.7, 1.45)
    for s in (-1, 1):
        c = pt(u+s*1.15, 0, .28); lathe((c[0], c[2]), [(.18, 6.6), (.13, 6.8), (.11, 9.25), (.19, 9.55)], 10, PALE)
    w.slab(u-1.45, u+1.45, 9.55, 9.9, PALE, .4)
    if i % 2:
        flat([(u-1.55, 9.9), (u+1.55, 9.9), (u, 10.55)], .36, STONE)
        for s in (-1, 1): beam(pt(u+s*1.6, 9.93, .38), pt(u, 10.62, .38), .09, PALE)
        figure(u, 10.0, -1); figure(u, 10.0, 1)
        c = pt(u, 10.95, .3); lathe((c[0], c[2]), [(0, 10.7), (.2, 10.82), (.2, 11.05), (0, 11.18)], 8, VERDI)
    else:
        arc = [(u+1.55*math.cos(t), 9.9+.65*math.sin(t)) for t in np.linspace(0, math.pi, 10)]
        flat(arc, .36, STONE)
        for a, b in zip(arc, arc[1:]): beam(pt(*a, .38), pt(*b, .38), .09, PALE)
    # second floor: hoods
    window(u, 12.1, 2.35, 1.3)
    w.slab(u-.95, u+.95, 14.75, 14.98, PALE, .3)
    # third floor: paired round-headed lights
    for s in (-1, 1):
        x = u+s*.52; arch(w, x, 16.4, 18.2, .5, PALE, .04); arch(w, x, 16.45, 18.2, .38, GLASS, .07); w.rect(x-.03, x+.03, 16.45, 18.55, FRAME, .1)
    w.slab(u-1.2, u+1.2, 16.15, 16.4, PALE, .25)

# balconies on the first floor: over the door and at both ends
for i in (0, 3, 6):
    u = (i+.5)*p
    w.slab(u-2.0, u+2.0, 6.05, 6.3, PALE, 1.15)
    for x in np.arange(u-1.85, u+1.9, .37):
        c = pt(x, 0, 1.0); lathe((c[0], c[2]), [(.07, 6.3), (.13, 6.55), (.05, 6.95), (.08, 7.1)], 6, PALE)
    w.slab(u-2.0, u+2.0, 7.1, 7.26, PALE, 1.15)
    for x in (u-1.7, u+1.7): w.slab(x-.16, x+.16, 5.3, 6.05, PALE, .75)

m = (A+B)/2+out*.3
save('saxlehner', [((m[0]-22, m[1]-22, 9), (m[0], m[1], 9)), ((m[0]-8, m[1]-10, 4), (m[0], m[1], 5))], (m[0], m[1]))

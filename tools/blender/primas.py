"""The Úri utca front of the Primate's Palace in the Castle, after photographs: pale green baroque, two storeys, eleven
bays with white frames, a stone gate under a long iron balcony and a pediment over the middle. It stands before the
mapped house, whose wall here is left blank."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import jit, quad, P, lathe, save
from classical import wall, O, GLASS

random.seed(56)
GREEN, LINE, TRIM, STONE, WOOD, IRON, FRAME = (.70, .76, .61), (.60, .66, .52), (.89, .88, .80), (.69, .62, .47), (.17, .10, .07), (.06, .06, .06), (.82, .81, .76)
A, B = np.array((-1934.7, -608.0)), np.array((-1911.6, -578.2))
n = np.array((.78, -.62))
if (B-A) @ np.array((n[1], -n[0])) < 0: A, B = B, A
w = wall(A, B, n, .25); L = w.L; o = O(w)
p = L/11; H = 9.0


def flat(pts, e, col):
    for i in range(1, len(pts)-1): quad(w(*pts[0], e), w(*pts[i], e), w(*pts[i+1], e), w(*pts[i+1], e), col, o)
def line(a, b, t, e, col):
    a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.linalg.norm(b-a); s = np.array((-d[1], d[0]))*t/2
    flat([tuple(a+s), tuple(b+s), tuple(b-s), tuple(a-s)], e, col)


w.rect(0, L, -1.5, H, GREEN, 0)
w.slab(0, L, -1.5, .9, STONE, .12)
for h in np.arange(1.35, 4.3, .45): w.rect(0, L, h, h+.05, LINE, .015)
w.slab(0, L, 4.45, 4.7, TRIM, .14)
w.slab(0, L, H-.65, H-.45, TRIM, .1); w.slab(0, L, H-.3, H-.12, TRIM, .3); w.slab(-.15, L+.15, H-.12, H+.08, TRIM, .5)
for u in np.arange(.3, L, .55): w.slab(u-.09, u+.09, H-.45, H-.3, TRIM, .22)


def window(u, sill, h, wd):
    w.slab(u-wd/2-.18, u+wd/2+.18, sill-.14, sill+h+.18, TRIM, .09)
    w.rect(u-wd/2, u+wd/2, sill, sill+h, GLASS, .11)
    w.rect(u-.045, u+.045, sill, sill+h, FRAME, .13)
    for k in (.34, .67): w.rect(u-wd/2, u+wd/2, sill+h*k-.03, sill+h*k+.03, FRAME, .13)


for i in range(11):
    u = (i+.5)*p; mid = 4 <= i <= 6
    if i != 5:
        window(u, 1.75, 1.75, 1.15)
        for x in np.arange(u-.45, u+.5, .22): w.rect(x-.018, x+.018, 1.75, 3.5, IRON, .2)       # bars below
        for h in (2.2, 3.05): w.rect(u-.57, u+.57, h-.02, h+.02, IRON, .2)
        w.slab(u-.85, u+.85, 3.75, 3.9, TRIM, .2); w.slab(u-.7, u+.7, 1.38, 1.55, TRIM, .16)
    if mid: window(u, 4.75, 2.85, 1.15)
    else:
        window(u, 5.55, 2.05, 1.15)
        w.slab(u-.6, u+.6, 4.9, 5.3, TRIM, .04)
        flat([(u-.45, 5.3), (u+.45, 5.3), (u, 4.95)], .06, GREEN)
    w.slab(u-.85, u+.85, 7.95, 8.1, TRIM, .22)
    flat([(u-.3, 7.82), (u+.3, 7.82), (u, 8.0)], .24, TRIM)
for i in range(12):      # the pilasters of the upper storey
    u = i*p; u = min(max(u, .25), L-.25)
    w.slab(u-.22, u+.22, 4.7, H-.65, TRIM if 4 <= i <= 7 else GREEN, .1); w.slab(u-.3, u+.3, H-.9, H-.65, TRIM, .18)

# the gate
u = L/2; r = 1.65
arch = [(u+r*math.cos(t), 2.9+.75*math.sin(t)) for t in np.linspace(0, math.pi, 12)]
w.slab(u-r-.5, u+r+.5, 0, 3.95, STONE, .2)
w.rect(u-r, u+r, 0, 2.9, WOOD, .22); flat(arch, .22, WOOD); w.rect(u-.04, u+.04, 0, 3.65, IRON, .25)
for a, b in zip(arch, arch[1:]): line(a, b, .22, .27, TRIM)
for s in (-1, 1):
    for h0, h1 in ((.35, 1.35), (1.6, 2.7)): w.slab(u+s*.82-.55, u+s*.82+.55, h0, h1, (.21, .13, .09), .26)

# the balcony on its four stone brackets, and its iron rail
u0, u1 = 4*p+.1, 7*p-.1
for x in (u0+.6, u-2.2, u+2.2, u1-.6): w.slab(x-.2, x+.2, 3.95, 4.5, STONE, .85)
w.slab(u0, u1, 4.5, 4.75, STONE, 1.05)
for x in np.arange(u0+.05, u1, .19): w.slab(x-.016, x+.016, 4.75, 5.75, IRON, 1.02) if False else w.rect(x-.016, x+.016, 4.75, 5.75, IRON, 1.0)
for h in (4.82, 5.72): w.slab(u0, u1, h, h+.07, IRON, 1.05)
for x in np.arange(u0+.5, u1-.3, .95):
    for t in range(10):
        a, b = math.tau*t/10, math.tau*(t+1)/10
        line((x+.3*math.cos(a), 5.27+.36*math.sin(a)), (x+.3*math.cos(b), 5.27+.36*math.sin(b)), .045, 1.02, IRON)

# the pediment
c0, c1 = 4*p-.2, 7*p+.2
flat([(c0, H+.08), (c1, H+.08), (L/2, H+2.2)], .2, TRIM)
flat([(c0+.75, H+.3), (c1-.75, H+.3), (L/2, H+1.82)], .22, GREEN)
for a, b in (((c0, H+.12), (L/2, H+2.25)), ((c1, H+.12), (L/2, H+2.25))):
    line(a, b, .24, .42, TRIM)
    quad(w(a[0], a[1]+.12, .42), w(b[0], b[1]+.12, .42), w(b[0], b[1]+.12, -.4), w(a[0], a[1]+.12, -.4), TRIM, (0, 1, 0))
flat([(L/2-.5, H+.55), (L/2+.5, H+.55), (L/2+.35, H+1.15), (L/2, H+1.35), (L/2-.35, H+1.15)], .26, STONE)

m = (A+B)/2+n*.25
save('primas', [((m[0]+n[0]*27, m[1]+n[1]*27, 7), (m[0], m[1], 5.5)), ((m[0]+n[0]*9+9, m[1]+n[1]*9+4, 3), (m[0], m[1], 4.5))], (m[0], m[1]))

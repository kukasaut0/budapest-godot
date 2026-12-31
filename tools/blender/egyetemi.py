"""The University Church on Papnövelde utca, after photographs: an ochre-orange baroque hall with dark stone pilasters
and cornices, a north front with two towers under green copper caps and a gable with a statue between them.
Heights count from the pavement."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import jit, tri, quad, P, box, lathe, save
import classical
from classical import wall, arch, statue, O

random.seed(17)
OCHRE, DARK, LIGHT, COPPER = (.70, .41, .23), (.37, .32, .27), (.62, .57, .49), (.29, .50, .41)
WOOD, TILE, GOLD, GLASS = (.20, .12, .08), (.40, .24, .19), (.82, .64, .22), classical.GLASS
ring = [(212.7, 733.4), (237.7, 728.5), (239.7, 738.6), (237.9, 738.8), (244.9, 772.5), (243.2, 776.3), (239.8, 778.8), (235.8, 779.8),
        (232.0, 779.1), (229.6, 777.0), (224.7, 777.8), (222.6, 765.3), (226.9, 764.5), (222.6, 742.1), (214.9, 743.4)]
mid = np.array((231.0, 755.0)); EAVE, up = 18.0, (0, 1, 0)


def inside(p):
    x, z = p; n = 0
    for (ax, az), (bx, bz) in zip(ring, ring[1:]+ring[:1]):
        if (az > z) != (bz > z) and x < ax+(z-az)/(bz-az)*(bx-ax): n += 1
    return n % 2 == 1


def side(a, b, F=.25):
    a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.linalg.norm(b-a); n = np.array((d[1], -d[0]))
    if inside((a+b)/2+n*.3): n = -n
    return wall(a, b, (a+b)/2-n*50, F) if False else classical.Wall(a+n*F, b+n*F, n)


def window(w, u, sill, h, wd, col=GLASS, e=0.0):
    r = wd/2; spring = sill+h-r
    arch(w, u, sill-.15, spring, r+.4, DARK, e+.08); arch(w, u, sill, spring, r, col, e+.12)
    w.rect(u-.05, u+.05, sill, spring+r*.9, DARK, e+.15); w.rect(u-r, u+r, spring-.06, spring+.06, DARK, e+.15)
    w.slab(u-r-.55, u+r+.55, spring+r+.55, spring+r+.85, DARK, e+.3); w.slab(u-.2, u+.2, spring+r, spring+r+.55, LIGHT, e+.25)
    w.slab(u-r-.45, u+r+.45, sill-.4, sill-.15, LIGHT, e+.25)


def pilaster(w, u, h0, h1, wd=.8, e=0.0):
    w.slab(u-wd/2-.12, u+wd/2+.12, h0, h0+.6, DARK, e+.34); w.slab(u-wd/2, u+wd/2, h0+.6, h1-.7, jit(DARK, .05), e+.22)
    w.slab(u-wd/2-.2, u+wd/2+.2, h1-.7, h1, LIGHT, e+.36)


def cornice(w, u0, u1, h, e=0.0):
    w.slab(u0, u1, h, h+.35, DARK, e+.3); w.slab(u0, u1, h+.35, h+.75, LIGHT, e+.65); w.slab(u0, u1, h+.75, h+.95, DARK, e+.8)


def disc(w, u, h, r, col, e):
    for i in range(16):
        a, b = math.tau*i/16, math.tau*(i+1)/16
        p, q, m = w(u+r*math.cos(a), h+r*math.sin(a), e), w(u+r*math.cos(b), h+r*math.sin(b), e), w(u, h, e)
        quad(m, p, q, q, col, O(w))


# sides and apse
for i in range(1, len(ring)):
    w = side(ring[i], ring[(i+1) % len(ring)]); L = w.L
    w.rect(-.2, L+.2, -2.5, EAVE, OCHRE, 0); w.slab(-.3, L+.3, -2.5, 1.3, DARK, .18); cornice(w, -.3, L+.3, EAVE-.9)
    if L < 3: pilaster(w, L/2, 1.3, EAVE-.9, min(.8, L*.6)); continue
    n = max(1, int(round(L/6.0))); p = L/n
    for k in range(n+1): pilaster(w, min(max(k*p, .45), L-.45), 1.3, EAVE-.9)
    for k in range(n): window(w, (k+.5)*p, 8.0, 6.5, min(2.0, p-2.2))

# the front
f = side(ring[0], ring[1]); L = f.L; d = (np.array(ring[1])-ring[0])/L; n = f.o; T = 7.4; c = L/2
f.rect(-.2, L+.2, -2.5, EAVE, OCHRE, 0); f.slab(-.3, L+.3, -2.5, 1.5, DARK, .25)
cornice(f, -.4, L+.4, 8.6); cornice(f, -.5, L+.5, EAVE-.9)
for u in (.6, 2.0, T-.6, T+.7, c-2.9, c+2.9, L-T-.7, L-T+.6, L-2.0, L-.6): pilaster(f, u, 1.5, 8.6, .75); pilaster(f, u, 9.55, EAVE-.9, .65)
for u in (T/2+.05, L-T/2-.05):
    window(f, u, 2.4, 4.6, 1.8); window(f, u, 10.4, 5.0, 1.8)
window(f, c, .2, 6.6, 2.9, WOOD); window(f, c, 10.2, 6.4, 2.6)
# gable between the towers
f.rect(T, L-T, EAVE, 21.6, OCHRE, .05); cornice(f, T-.3, L-T+.3, 21.2, .05)
for u in (T+.5, c-2.2, c+2.2, L-T-.5): pilaster(f, u, EAVE+.1, 21.2, .6, .05)
window(f, c, 18.3, 2.7, 1.5, DARK, .05); statue((f(c, 0, .5)[0], f(c, 0, .5)[2]), 18.3, .95, LIGHT)
apex = 26.0
quad(f(T, 22.1, .05), f(L-T, 22.1, .05), f(c, apex, .05), f(c, apex, .05), OCHRE, O(f))
for a, b in ((T-.3, c), (L-T+.3, c)):
    for e, dh, col in ((.5, 0, DARK), (.7, .3, LIGHT)):
        quad(f(a, 22.1+dh, e), f(b, apex+dh, e), f(b, apex+dh+.35, e), f(a, 22.1+dh+.35, e), col, O(f))
    quad(f(a, 22.75, .7), f(b, apex+.65, .7), f(b, apex+.65, -.8), f(a, 22.75, -.8), DARK, up)
statue((f(c, 0, .1)[0], f(c, 0, .1)[2]), apex+.6, 1.0, LIGHT)
for u in (T+.4, L-T-.4): statue((f(u, 0, .2)[0], f(u, 0, .2)[2]), 22.2, .9, LIGHT)

# the towers
for u in (T/2+.05, L-T/2-.05):
    mm = np.array(ring[0])+d*u-n*(T/2-.3); h0, h1 = EAVE, 33.0
    K = [mm+d*s*T/2+n*t*T/2 for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        a, b = K[i], K[(i+1) % 4]; o = (a+b)/2-mm; o /= np.linalg.norm(o); w = classical.Wall(a, b, o)
        w.rect(0, w.L, h0, h1, OCHRE, 0); cornice(w, -.3, w.L+.3, 24.6); cornice(w, -.5, w.L+.5, h1-.9)
        for q in (.5, 1.5, w.L-1.5, w.L-.5): pilaster(w, q, h0+.1, 24.6, .6); pilaster(w, q, 25.55, h1-.9, .55)
        window(w, w.L/2, 19.2, 4.2, 1.7, DARK); window(w, w.L/2, 25.9, 3.6, 1.8, WOOD)
        disc(w, w.L/2, 30.9, 1.05, DARK, .4); disc(w, w.L/2, 30.9, .9, (.86, .84, .78), .42)
        w.rect(w.L/2-.05, w.L/2+.05, 30.9, 31.6, (.1, .1, .1), .45); w.rect(w.L/2, w.L/2+.55, 30.86, 30.96, (.1, .1, .1), .45)
    at = (float(mm[0]), float(mm[1]))
    lathe(at, [(5.2, 33.0), (5.3, 33.4), (4.3, 34.1), (3.9, 35.4), (4.3, 36.8), (4.0, 38.3), (2.7, 39.6), (1.8, 40.2)], 8, COPPER)
    lathe(at, [(1.55, 40.2), (1.55, 43.6)], 8, COPPER)
    for k in range(8):
        a = math.tau*(k+.5)/8; o = np.array((math.cos(a), math.sin(a))); t = np.array((-o[1], o[0]))
        q = mm+o*1.47
        quad(P(*(q-t*.32)[:1], 40.7, (q-t*.32)[1]), P((q+t*.32)[0], 40.7, (q+t*.32)[1]), P((q+t*.32)[0], 43.0, (q+t*.32)[1]), P((q-t*.32)[0], 43.0, (q-t*.32)[1]), (.07, .09, .09), (o[0], 0, o[1]))
    lathe(at, [(2.0, 43.6), (2.1, 44.0), (1.5, 44.7), (1.0, 45.6), (1.35, 46.6), (.85, 47.7), (.25, 48.6), (.14, 50.2)], 8, COPPER)
    lathe(at, [(0, 50.0), (.38, 50.35), (0, 50.7)], 8, GOLD)
    box(mm, d, 50.6, 52.6, .14, .14, GOLD); box(mm, d, 51.7, 51.9, .9, .14, GOLD)

# the roof: every side climbs to a ridge along the hall
R0, R1 = np.array((226.2, 738.0)), np.array((232.8, 770.0)); axis = R1-R0
def ridge(p): return R0+axis*min(1, max(0, float((np.array(p)-R0) @ axis/(axis @ axis))))
for i in range(len(ring)):
    a, b = np.array(ring[i]), np.array(ring[(i+1) % len(ring)]); ra, rb = ridge(a), ridge(b)
    quad(P(a[0], EAVE, a[1]), P(b[0], EAVE, b[1]), P(rb[0], 24.0, rb[1]), P(ra[0], 24.0, ra[1]), jit(TILE), up)

save('egyetemi', [((226, 690, 32), (226, 731, 24))], (231, 755))

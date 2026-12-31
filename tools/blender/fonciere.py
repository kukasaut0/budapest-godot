"""The corner pavilion of the Foncière palace at the foot of Andrássy út, after photographs: two giant Corinthian
columns over a balcony, an entablature and pediment, a gilded Mercury between two griffins, and a balustrade
along the roof. It stands in front of the mapped house, which stays."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import jit, quad, tri, P, box, lathe, save
import classical
from classical import wall, statue

random.seed(47)
STONE, PALE, DARK, GOLD = (.66, .61, .55), (.74, .70, .63), (.36, .33, .29), (.66, .50, .13)
A, B = np.array((8.7, -281.9)), np.array((15.3, -279.1))               # the front edge of the portico
out = np.array((-.39, .92))
w = wall(A, B, out, 0); L = w.L
O = (out[0], 0, out[1])


def at(u, e=0.0): p = w(u, 0, e); return (p[0], p[2])
def slab(h0, h1, e, col=PALE, over=None): x = e if over is None else over; w.slab(-x, L+x, h0, h1, col, e)


slab(10.3, 10.8, 1.1); slab(10.8, 11.0, 1.25)                           # the balcony
for u in (.5, L*.34, L*.66, L-.5): w.slab(u-.18, u+.18, 9.4, 10.3, STONE, .8)
for u in np.arange(.35, L-.2, .42): lathe(at(u, 1.0), [(.09, 11.0), (.14, 11.25), (.06, 11.6), (.09, 11.8)], 6, PALE)
w.slab(-.9, L+.9, 11.8, 11.95, PALE, 1.15)
for u in (.65, L-.65):                                                   # the giant order
    c = at(u, .65); d = w.d if hasattr(w, 'd') else (B-A)
    box(c, d, 11.0, 12.6, .95, .95, STONE)
    lathe(c, [(.46, 12.6), (.40, 12.9), (.39, 14.5), (.34, 18.8)], 14, PALE)
    lathe(c, [(.36, 18.8), (.42, 19.0), (.38, 19.2), (.52, 19.7), (.56, 19.95)], 10, STONE)
    box(c, d, 19.95, 20.15, 1.1, 1.1, PALE)
slab(20.15, 20.6, 1.15, PALE); w.slab(-.95, L+.95, 20.6, 21.5, STONE, 1.05)
w.slab(.4, L-.4, 20.8, 21.3, DARK, 1.08)                                 # the band with the insurer's name
slab(21.5, 21.75, 1.45); slab(21.75, 21.95, 1.65)
m, x0, x1, h0, h1 = L/2, -1.6, L+1.6, 21.95, 24.3
a, b, c = w(x0, h0, 1.2), w(x1, h0, 1.2), w(m, h1, 1.2)
quad(a, b, c, c, STONE, O)
for p, q in ((x0, m), (m, x1)):
    hp, hq = (h0, h1) if q == m else (h1, h0)
    quad(w(p, hp, 1.65), w(q, hq, 1.65), w(q, hq+.4, 1.65), w(p, hp+.4, 1.65), PALE, O)
    quad(w(p, hp+.4, 1.65), w(q, hq+.4, 1.65), w(q, hq+.4, -1.5), w(p, hp+.4, -1.5), DARK, (0, 1, 0))
    quad(w(p, hp, 1.2), w(q, hq, 1.2), w(q, hq, 1.65), w(p, hp, 1.65), STONE, (0, -1, 0))
# Mercury on a pedestal at the peak, a griffin at each end
c = at(m, 1.0); d = B-A
box(c, d, h1+.2, h1+1.1, .9, .9, PALE); lathe(c, [(0, h1+1.1), (.42, h1+1.35), (0, h1+1.6)], 10, GOLD)
statue(c, h1+1.55, 1.5, GOLD, 9)
box(at(m-.3, 1.0), d, h1+4.1, h1+5.0, .16, .16, GOLD); box(at(m-.3, 1.0), d, h1+4.9, h1+5.25, .3, .3, GOLD)      # the raised arm
box(at(m+.55, 1.0), d, h1+3.1, h1+3.22, 1.5, .08, GOLD)                                                          # the staff
for u, s in ((x0+.7, 1), (x1-.7, -1)):
    c = at(u, 1.2); base = h0+.75
    box(c, d, h0+.3, base, .9, .7, PALE); box(c, d, base, base+.45, .95, .35, GOLD)
    box(at(u+s*.42, 1.2), d, base+.35, base+1.0, .22, .24, GOLD); box(at(u+s*.55, 1.2), d, base+.8, base+1.05, .34, .2, GOLD)
    for e in (1.0, 1.4):
        p0, p1, p2 = w(u+s*.25, base+.4, e), w(u-s*.45, base+.45, e), w(u-s*.6, base+1.35, e)
        tri(p0, p1, p2, GOLD); tri(p0, p2, p1, GOLD)


def balustrade(a, b, o, h=24.0):
    q = wall(a, b, o, .1); n = int(q.L/.55)
    q.slab(0, q.L, h-.1, h+.2, PALE, .12); q.slab(0, q.L, h+.95, h+1.1, PALE, .12)
    for k in range(n+1):
        u = k*q.L/n; p = q(u, 0, .0)
        if k % 7 == 0: box((p[0], p[2]), np.subtract(b, a), h+.2, h+1.25, .4, .3, STONE)
        else: lathe((p[0], p[2]), [(.07, h+.2), (.12, h+.45), (.05, h+.8), (.08, h+.95)], 5, PALE)


mid = np.array((28.0, -310.0))
for a, b in (((8.4, -287.1), (9.2, -329.4)), ((9.2, -329.4), (30.3, -348.4)), ((56.6, -318.6), (20.1, -282.0))):
    a, b = np.array(a), np.array(b); balustrade(a, b, (a+b)/2-mid)

save('fonciere', [((-8, -240, 20), (12, -283, 19))], (20, -300))

"""The old Újpest tram depot on Váci út, after photographs: a long yellow stone hall in five barrel-roofed aisles,
round gables at both ends, tall arched windows between flat buttresses. Heights count from the pavement."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import jit, quad, P, save
import classical
from classical import wall, arch

random.seed(53)
STONE, BRICK, PALE, IRON = (.63, .55, .39), (.56, .40, .27), (.74, .70, .60), (.20, .22, .23)
GLASS, ZINC, GABLE = classical.GLASS, (.76, .78, .79), (.70, .71, .70)
AISLES = [[(1740.2, -6922.4), (1721.5, -6860.8), (1711.0, -6863.9), (1731.2, -6931.8)],
          [(1745.3, -6901.6), (1727.9, -6844.5), (1717.5, -6847.6), (1734.9, -6904.8)],
          [(1755.7, -6898.5), (1738.3, -6841.3), (1727.9, -6844.5), (1745.3, -6901.6)],
          [(1766.0, -6895.4), (1748.8, -6838.2), (1738.3, -6841.3), (1755.7, -6898.5)],
          [(1731.2, -6931.8), (1711.0, -6863.9), (1700.5, -6867.1), (1721.7, -6939.7)]]
EAVE, RISE, up = 6.4, 2.9, (0, 1, 0)

for q in AISLES:
    q = [np.array(p, float) for p in q]; mid = sum(q)/4
    for i in range(4):
        a, b = q[i], q[(i+1) % 4]; w = wall(a, b, (a+b)/2-mid, .3); L = w.L
        w.rect(-.3, L+.3, -2.0, EAVE, STONE, 0); w.slab(-.4, L+.4, -2.0, .9, BRICK, .12)
        w.slab(0, L, EAVE-.55, EAVE-.3, BRICK, .14); w.slab(0, L, EAVE-.2, EAVE+.1, PALE, .3)
        n = 3 if i % 2 else max(3, int(round(L/4.2))); p = L/n
        for k in range(n+1):
            u = min(max(k*p, .3), L-.3); w.slab(u-.28, u+.28, .9, EAVE-.55, jit(STONE, .07), .2)
        for k in range(n):
            u = (k+.5)*p; r = min(1.7, p-1.4)/2; spring = 4.5
            arch(w, u, 1.3, spring, r+.25, BRICK, .05); arch(w, u, 1.4, spring, r, IRON, .08); arch(w, u, 1.5, spring-.05, r-.1, GLASS, .1)
            for du in (-r/3, r/3): w.rect(u+du-.025, u+du+.025, 1.5, spring+r*.6, IRON, .12)
            for h in (2.3, 3.1, 3.9, 4.5): w.rect(u-r+.1, u+r-.1, h-.025, h+.025, IRON, .12)
            w.slab(u-r-.2, u+r+.2, 1.15, 1.35, PALE, .18)
    # the barrel roof from the north gable (3-0) to the south gable (2-1)
    N = 10; prev = None
    for k in range(N+1):
        t = k/N; h = EAVE+.1+RISE*math.sin(math.pi*t)**.8; s = .5-.5*math.cos(math.pi*t)
        a, b = q[3]+(q[0]-q[3])*s, q[2]+(q[1]-q[2])*s
        now = (P(a[0], h, a[1]), P(b[0], h, b[1]), a, b, h)
        if prev:
            quad(prev[0], now[0], now[1], prev[1], jit(ZINC, .03), up)
            for e, o in ((0, q[0]-q[1]), (1, q[1]-q[0])):               # gable ends
                c0, c1, h0 = prev[2+e], now[2+e], prev[4]; o = o/np.linalg.norm(o)
                quad(P(c0[0], EAVE, c0[1]), P(c1[0], EAVE, c1[1]), P(c1[0], h, c1[1]), P(c0[0], h0, c0[1]), GABLE, (o[0], 0, o[1]))
                d0, d1 = c0+o*.2, c1+o*.2
                quad(P(d0[0], h0-.25, d0[1]), P(d1[0], h-.25, d1[1]), P(d1[0], h+.08, d1[1]), P(d0[0], h0+.08, d0[1]), ZINC, (o[0], 0, o[1]))
        prev = now

save('kocsiszin', [((1680, -6800, 25), (1725, -6870, 4))], (1728, -6885))

"""Heroes' Temple in Wesselényi utca, after photographs: a travertine block with tall latticed round-headed windows, stepped
battlements and a dark ribbed dome with the star. monuments.py keeps a low core inside; jewish.py draws the arcades."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import quad, P, box, lathe, save
from classical import wall, arch, O

random.seed(53)
STONE, TRIM, DARK, IRON, DOME, RIB = (.80, .75, .65), (.86, .82, .73), (.10, .10, .11), (.30, .27, .22), (.17, .18, .19), (.29, .31, .32)
RING = [(434.5, 131.3), (420.3, 120.6), (433.4, 103.2), (447.6, 113.9)]
H = 13.5
C = np.mean(RING, axis=0)


def merlons(w, h, o, k=1.0):
    n = max(int(w.L/1.15*(1/k)), 1); s = w.L/n
    for i in range(n):
        u = (i+.5)*s
        for wd, h0, h1 in ((.78, 0, .35), (.54, .35, .65), (.28, .65, .95)): w.slab(u-wd*k/2, u+wd*k/2, h+h0*k, h+h1*k, TRIM, o)


for a, b in zip(RING, RING[1:]+RING[:1]):
    a, b = np.array(a), np.array(b); m = (a+b)/2; w = wall(a, b, m-C, .25); L = w.L
    # ashlar: courses of travertine, each stone a little different
    y = -1.5; row = 0
    while y < H-.01:
        y1 = min(y+.75, H); u = -.25; first = True
        while u < L+.25:
            s = 1.9 if not (first and row % 2) else .95
            u1 = min(u+s, L+.25); col = tuple(np.array(STONE)*random.uniform(.95, 1.04))
            w.rect(u, u1-.025, y, y1-.025, col, 0); u = u1; first = False
        y = y1; row += 1
    w.rect(-.25, L+.25, -1.5, H, tuple(np.array(STONE)*.86), -.03)      # the joints
    w.slab(-.3, L+.3, 1.0, 1.35, TRIM, .2); w.slab(-.3, L+.3, H-1.25, H-.95, TRIM, .18); w.slab(-.35, L+.35, H-.4, H, TRIM, .35)
    merlons(w, H, .2)
    front = w.o @ (-.6, .8) > .8
    back = w.o @ (-.6, .8) < -.8
    us = [L/2+u for u in (-3.2, 0, 3.2)] if front else ([] if back else [L/2-2.0, L/2+2.0])
    sill, top, r = (3.0, 10.4, .85) if front else (6.6, 11.0, .75)
    for u in us:
        sp = top-r
        arch(w, u, sill-.3, sp, r+.35, TRIM, .04); arch(w, u, sill, sp, r, DARK, .07)
        for x in np.linspace(-r, r, 5)[1:-1]: w.rect(u+x-.035, u+x+.035, sill, sp+math.sqrt(r*r-x*x), IRON, .1)
        for h in np.arange(sill+.6, sp+.01, .9): w.rect(u-r, u+r, h-.035, h+.035, IRON, .1)
        w.slab(u-r-.5, u+r+.5, sill-.55, sill-.3, TRIM, .25)
    if front:
        w.slab(L/2-6, L/2+6, -1.0, .35, TRIM, 2.4); w.slab(L/2-5.4, L/2+5.4, .35, .65, TRIM, 1.6)
    if back:      # the round window
        for i in range(24):
            t0, t1 = math.tau*i/24, math.tau*(i+1)/24; q = lambda rr, t: w(L/2+rr*math.cos(t), 8.8+rr*math.sin(t), .08)
            quad(q(1.5, t0), q(1.85, t0), q(1.85, t1), q(1.5, t1), TRIM, O(w)); quad(q(0, t0), q(1.5, t0), q(1.5, t1), q(0, t0), DARK, O(w))

c = (float(C[0]), float(C[1])); R = 6.6
lathe(c, [(R+.35, H-1.3), (R+.35, H+1.1), (R+.6, H+1.1), (R+.6, H+1.35), (R, H+1.35)], 32, TRIM, jitter=.02)
lathe(c, [(R*math.cos(v), H+1.3+R*math.sin(v)) for v in np.linspace(0, math.pi/2, 13)], 32, DOME, jitter=.035)
for j in range(16):
    t = j*math.tau/16; d = np.array((math.cos(t), math.sin(t))); s = np.array((-d[1], d[0]))*.11
    pts = [(C+d*(R+.14)*math.cos(v), H+1.3+(R+.14)*math.sin(v)) for v in np.linspace(0, math.pi/2*.96, 12)]
    for (p, h), (q, h1) in zip(pts, pts[1:]):
        quad(P(*(p-s)[:1], h, (p-s)[1]), P((p+s)[0], h, (p+s)[1]), P((q+s)[0], h1, (q+s)[1]), P((q-s)[0], h1, (q-s)[1]), RIB, (d[0], .5, d[1]))
top = H+1.3+R
lathe(c, [(.9, top-.2), (.9, top+.15), (.35, top+.45), (.45, top+.8), (.12, top+1.1), (.09, top+2.0)], 10, RIB)
d = np.array((.8, .6)); n = np.array((-.6, .8))      # the star, turned to the street
for turn in (0, math.pi):
    V = [(C+d*.95*math.cos(a), top+2.85+.95*math.sin(a)) for a in (math.pi/2+turn+math.tau*j/3 for j in range(3))]
    for (p, h), (q, h1) in zip(V, V[1:]+V[:1]):
        v = np.array((q-p) @ d), h1-h; e = np.array((-v[1], v[0]))/math.hypot(*v)*.08
        for side in (1, -1):
            A = lambda pp, hh, f: P(pp[0]+d[0]*e[0]*f+n[0]*.02*side, hh+e[1]*f, pp[1]+d[1]*e[0]*f+n[1]*.02*side)
            quad(A(p, h, 1), A(q, h1, 1), A(q, h1, -1), A(p, h, -1), IRON, (n[0]*side, 0, n[1]*side))

save('temple', [((405, 165, 25), (434, 117, 9)), ((380, 120, 12), (434, 117, 10))], (434, 117))

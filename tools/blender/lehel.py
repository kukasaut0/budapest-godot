"""Lehel Market Hall, after photographs: a red brick ship with yellow stepped balconies on white round columns, red steel
trusses along the roof edge, a mast with a flag at the southern prow, a leaning yellow pole with the name and a pitched
glass roof on blue steel. The walls are replaced; monuments.py keeps a low flat core inside."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import quad, P, save
import classical
from classical import wall

random.seed(52)
BRICK, BRICK2, CREAM, WHITE = (.60, .33, .26), (.50, .27, .22), (.80, .75, .63), (.84, .83, .80)
YEL, RED, BLUE, GLASS, DARK = (.82, .66, .22), (.66, .15, .13), (.16, .32, .58), classical.GLASS, (.14, .15, .17)
ROOF, ROOF2, GREEN = (.55, .62, .67), (.44, .51, .57), (.22, .36, .16)
up = (0, 1, 0)
RING = [(478.0, -2437.5), (528.3, -2397.6), (523.9, -2392.6), (529.7, -2387.8), (532.1, -2390.4), (535.0, -2387.1),
        (539.1, -2359.0), (526.6, -2344.1), (516.0, -2324.4), (507.4, -2313.6), (501.6, -2301.2), (497.3, -2301.6),
        (474.7, -2265.6), (466.2, -2250.2), (454.7, -2235.1), (450.7, -2231.8), (445.8, -2229.1), (419.1, -2236.8)]
H = 11.5


def inside(p):
    x, z = p; r = False
    for (ax, az), (bx, bz) in zip(RING, RING[1:]+RING[:1]):
        if (az > z) != (bz > z) and x < ax+(bx-ax)*(z-az)/(bz-az): r = not r
    return r


def beam(a, b, r, col, sides=4):
    """A round or square bar between two points (x, h, z)."""
    a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.linalg.norm(b-a)
    s = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); s /= np.linalg.norm(s); t = np.cross(d, s)
    ring = [math.cos(k)*s*r+math.sin(k)*t*r for k in np.linspace(0, 2*math.pi, sides, endpoint=False)+math.pi/4]
    for u, v in zip(ring, ring[1:]+ring[:1]):
        quad(*(P(q[0], q[1], q[2]) for q in (a+u, a+v, b+v, b+u)), col, tuple((u+v)/r))


def edge(a, b, k):
    a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.linalg.norm(b-a); n = np.array((d[1], -d[0]))
    if inside((a+b)/2+n*.3): n = -n
    w = wall(a, b, n, .25); L = w.L
    at = lambda u, h, o: (a[0]+d[0]*u+n[0]*o, h, a[1]+d[1]*u+n[1]*o)
    w.rect(-.1, L+.1, -2.0, H, BRICK, 0)
    w.slab(-.1, L+.1, 3.9, 4.25, CREAM, .25); w.slab(-.1, L+.1, 7.6, 7.9, CREAM, .2); w.slab(-.1, L+.1, H-.35, H, CREAM, .3)
    n_ = max(1, int(round(L/6.0))); p = L/n_
    for i in range(n_):
        u0, u1 = i*p, (i+1)*p; m = (u0+u1)/2
        if p > 2.5:
            w.rect(u0+.5, u1-.5, .15, 3.5, BLUE, .04); w.rect(u0+.65, u1-.65, .25, 3.35, GLASS, .06)
            for u in np.linspace(u0+.65, u1-.65, 4)[1:-1]: w.rect(u-.06, u+.06, .25, 3.35, BLUE, .08)
            w.rect(u0+.8, u1-.8, 5.0, 6.9, BLUE, .04); w.rect(u0+.9, u1-.9, 5.1, 6.8, GLASS, .06)
            w.rect(u0+.8, u1-.8, 8.6, 10.2, CREAM, .04); w.rect(u0+.9, u1-.9, 8.7, 10.1, GLASS, .06)
            w.rect(u0, u1, 10.5, 10.62, BRICK2, .03)
            if (i+k) % 2 == 0:                                                  # a yellow stepped balcony, plants on top
                for j, (h0, h1) in enumerate(((3.9, 4.35), (4.35, 4.8), (4.8, 5.45))):
                    w.slab(u0+.7-.2*j, u1-.7+.2*j, h0, h1, YEL, .7+.3*j)
                for u in np.linspace(u0+.8, u1-.8, 4):
                    w.slab(u-.35, u+.35, 5.45, 5.75+random.random()*.6, GREEN, 1.0)
            if (i+k) % 3 == 1:
                for j, (h0, h1) in enumerate(((7.7, 8.15), (8.15, 8.6))): w.slab(u0+.6-.2*j, u1-.6+.2*j, h0, h1, YEL, .6+.3*j)
        beam(at(u0, -1.0, 1.0), at(u0, 7.7, 1.0), .28, WHITE, 8)
    # the red trussed rail along the roof
    for h in (H+.15, H+1.35): beam(at(0, h, .35), at(L, h, .35), .09, RED)
    m_ = max(1, int(L/1.4))
    for i in range(m_):
        beam(at(i*L/m_, H+.15, .35), at((i+.5)*L/m_, H+1.35, .35), .06, RED)
        beam(at((i+.5)*L/m_, H+1.35, .35), at((i+1)*L/m_, H+.15, .35), .06, RED)


for k, (a, b) in enumerate(zip(RING, RING[1:]+RING[:1])): edge(a, b, k)


def span(z):
    xs = sorted(ax+(bx-ax)*(z-az)/(bz-az) for (ax, az), (bx, bz) in zip(RING, RING[1:]+RING[:1]) if (az > z) != (bz > z))
    return (xs[0], xs[-1]) if xs else None


z = -2420.0
while z < -2244:                                                                # ridged glass roof on blue steel
    s = [span(z+t) for t in (0, 3.5, 7)]
    if all(s):
        x0, x1 = max(q[0] for q in s)+4.0, min(q[1] for q in s)-4.0
        if x1-x0 > 6:
            A, B, C = (H-.3, z), (H+2.3, z+3.5), (H-.3, z+7)
            for (h0, z0), (h1, z1), col in ((A, B, ROOF), (B, C, ROOF2)):
                quad(P(x0, h0, z0), P(x1, h0, z0), P(x1, h1, z1), P(x0, h1, z1), col, up)
            for x in (x0, x1):
                quad(P(x, A[0], A[1]), P(x, B[0], B[1]), P(x, C[0], C[1]), P(x, C[0], C[1]), GLASS, (1 if x == x1 else -1, 0, 0))
            for x in np.linspace(x0, x1, int((x1-x0)/4)+1):
                beam((x, A[0]+.08, A[1]), (x, B[0]+.08, B[1]), .08, BLUE); beam((x, B[0]+.08, B[1]), (x, C[0]+.08, C[1]), .08, BLUE)
            beam((x0, B[0]+.1, B[1]), (x1, B[0]+.1, B[1]), .12, BLUE)
    z += 8.0

# the prow: a raking red mast with a flag, two red outriggers
px, pz = RING[-1]; cx, cz = 470.0, -2320.0
o = np.array((px-cx, pz-cz)); o /= np.linalg.norm(o)
foot, head = (px+o[0]*1.6, 3.8, pz+o[1]*1.6), (px+o[0]*3.4, 23.0, pz+o[1]*3.4)
beam(foot, head, .28, RED, 8)
for i, col in enumerate(((.70, .14, .15), (.88, .87, .84), (.20, .42, .24))):
    h = head[1]-.35*i
    quad(P(head[0], h, head[2]), P(head[0]+1.9, h-.1, head[2]+.6), P(head[0]+1.9, h-.45, head[2]+.6),
         P(head[0], h-.35, head[2]), col, (-.3, 0, 1))
for q in (RING[-2], RING[0]):
    d = np.array(q)-(px, pz); d /= np.linalg.norm(d)
    tip = (px+o[0]*2.6, H+2.6, pz+o[1]*2.6); back = (px+d[0]*11, H+1.3, pz+d[1]*11)
    beam(tip, back, .18, RED); beam((px, 8.0, pz), tip, .15, RED); beam((px+d[0]*5, H-2.5, pz+d[1]*5), tip, .1, RED)

# the leaning yellow pole with the name, on the Váci út side
a, b = np.array(RING[-1]), np.array(RING[0]); d = (b-a)/np.linalg.norm(b-a); n = np.array((-d[0]*0+d[1], -d[0]))
if inside(a+d*30+n*.5): n = -n
B0 = a+d*34+n*3.0
foot = (B0[0], -.5, B0[1]); head = (B0[0]-d[0]*7, 24.0, B0[1]-d[1]*7)
beam(foot, head, .32, YEL, 6)
for i, ch in enumerate('LEHEL'):
    t = .93-.11*i; c = np.array(foot)*(1-t)+np.array(head)*t
    u = d                                                                        # letter boxes run down the pole
    q = lambda x, y, lift: P(c[0]+n[0]*(.45+lift)+u[0]*(x-.9), c[1]+y, c[2]+n[1]*(.45+lift)+u[1]*(x-.9))
    nn = (n[0], 0, n[1])
    quad(q(-.8, -.9, 0), q(.8, -.9, 0), q(.8, .9, 0), q(-.8, .9, 0), BLUE, nn)
    quad(q(-.65, -.75, .03), q(.65, -.75, .03), q(.65, .75, .03), q(-.65, .75, .03), YEL, nn)
    def bar(x0, y0, x1, y1):
        v = np.array((x1-x0, y1-y0), float); s = np.array((-v[1], v[0]))/np.linalg.norm(v)*.09
        sx = 1 if u[0]*n[1]-u[1]*n[0] > 0 else -1                                # so the letters read from outside
        quad(q(sx*(x0+s[0]), y0+s[1], .06), q(sx*(x1+s[0]), y1+s[1], .06),
             q(sx*(x1-s[0]), y1-s[1], .06), q(sx*(x0-s[0]), y0-s[1], .06), BLUE, nn)
    bar(-.35, -.55, -.35, .55)
    if ch == 'L': bar(-.35, -.55, .35, -.55)
    if ch == 'E': bar(-.35, .55, .35, .55); bar(-.35, 0, .2, 0); bar(-.35, -.55, .35, -.55)
    if ch == 'H': bar(.35, -.55, .35, .55); bar(-.35, 0, .35, 0)

save('lehel', [((340, -2190, 40), (460, -2290, 6)), ((395, -2330, 8), (450, -2300, 6))], (480, -2330))

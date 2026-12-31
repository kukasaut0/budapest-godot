"""The Magyar Színház of 1966, after photographs: a front of warm stone carved all over with a relief, a long band of
windows over the gilded sign, a dark canopy and glass doors; behind, long sides ribbed with dark metal over a plinth of
black stone. The whole house is replaced; monuments.py keeps a low blank core inside."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import jit, quad, P, save
from classical import wall, O

random.seed(55)
TAN, TAN2, JOINT, DARK = (.76, .62, .40), (.70, .56, .36), (.55, .45, .30), (.11, .11, .11)
FIN, PANEL, GOLD, GLASS, ROOF, FRAME = (.22, .30, .24), (.34, .38, .27), (.72, .58, .28), (.06, .11, .13), (.36, .35, .34), (.20, .15, .10)
RING = np.array([(1317.83, -663.88), (1316.15, -662.9), (1312.35, -673.86), (1325.87, -681.33), (1332.67, -672.64),
                 (1330.91, -671.59), (1364.08, -629.34), (1340.02, -610.57)])
H = 24.12
x, z = RING[:, 0], RING[:, 1]; turn = np.sign((x*np.roll(z, -1)-np.roll(x, -1)*z).sum())


def side(i):
    a, b = RING[i], RING[(i+1) % len(RING)]; d = b-a; n = turn*np.array((d[1], -d[0]))/np.linalg.norm(d)
    if d @ np.array((n[1], -n[0])) < 0: a, b = b, a          # u runs to the right for whoever looks at the wall
    return wall(a, b, n, .25)


def stones(w, u0, u1, h0, h1, col, bh=.62, bw=1.1):
    w.rect(u0, u1, h0, h1, JOINT, -.02)
    for row, y in enumerate(np.arange(h0, h1-.01, bh)):
        u = u0-(bw/2 if row % 2 else 0)
        while u < u1:
            a, b = max(u, u0), min(u+bw, u1)
            if b-a > .1: w.rect(a, b-.03, y, min(y+bh, h1)-.03, jit(col, .06), 0)
            u += bw


FONT = {'M': [(0, 0, 0, 1), (0, 1, .5, .45), (.5, .45, 1, 1), (1, 1, 1, 0)], 'A': [(0, 0, .5, 1), (.5, 1, 1, 0), (.22, .4, .78, .4)],
        'G': [(1, .8, .75, 1), (.75, 1, 0, .8), (0, .8, 0, .2), (0, .2, .75, 0), (.75, 0, 1, .2), (1, .2, 1, .5), (1, .5, .55, .5)],
        'Y': [(0, 1, .5, .5), (1, 1, .5, .5), (.5, .5, .5, 0)], 'R': [(0, 0, 0, 1), (0, 1, 1, .85), (1, .85, 1, .6), (1, .6, 0, .48), (.35, .5, 1, 0)],
        'S': [(1, .85, .75, 1), (.75, 1, .15, .95), (.15, .95, 0, .72), (0, .72, 1, .3), (1, .3, .85, .05), (.85, .05, .2, 0), (.2, 0, 0, .15)],
        'Z': [(0, 1, 1, 1), (1, 1, 0, 0), (0, 0, 1, 0)], 'I': [(.5, 0, .5, 1)], 'N': [(0, 0, 0, 1), (0, 1, 1, 0), (1, 0, 1, 1)],
        'H': [(0, 0, 0, 1), (1, 0, 1, 1), (0, .5, 1, .5)]}


def sign(w, text, mid, h0, ht, e):
    step = ht*.92; u = mid-len(text)*step/2
    for ch in text:
        acute = ch in 'ÍÁ'; ch = {'Í': 'I', 'Á': 'A'}.get(ch, ch)
        strokes = FONT.get(ch, [])+([(.45, 1.12, .75, 1.32)] if acute else [])
        for x0, y0, x1, y1 in strokes:
            a = np.array((u+x0*step*.68, h0+y0*ht)); b = np.array((u+x1*step*.68, h0+y1*ht)); d = (b-a)/np.linalg.norm(b-a); s = np.array((-d[1], d[0]))*.055
            a, b = a-d*.04, b+d*.04
            quad(w(*(a+s), e), w(*(b+s), e), w(*(b-s), e), w(*(a-s), e), DARK, O(w))
        u += step


# the front of the block and its two cheeks
for i in (1, 2, 3):
    w = side(i); L = w.L
    stones(w, 0, L, 4.4, H, TAN)
    w.rect(0, L, -1.5, 4.4, DARK, .02)
    w.slab(-.1, L+.1, H-.25, H+.15, TAN2, .25)
    if i != 2: continue
    # the relief: figures and blocks standing out of the wall
    for u in np.arange(.35, L-.5, .72):
        y = 13.6+random.uniform(0, .6)
        while y < H-1.0:
            h = min(random.uniform(.5, 2.3), H-.6-y); wd = random.uniform(.18, .62); du = random.uniform(-.15, .15)
            e = random.uniform(.07, .26); col = jit(random.choice((TAN, TAN2, (.82, .69, .47))), .05)
            w.slab(u+du, u+du+wd, y, y+h, col, e)
            if h > 1.1 and random.random() < .55:      # a head and a raised arm
                c = u+du+wd/2; w.slab(c-.17, c+.17, y+h+.03, y+h+.37, col, e+.04)
                a, b = (c, y+h*.75), (c+random.choice((-.6, .6)), y+h+random.uniform(-.1, .45))
                quad(w(a[0], a[1], e+.06), w(b[0], b[1], e+.06), w(b[0], b[1]+.18, e+.06), w(a[0], a[1]+.18, e+.06), col, O(w))
            y += h+random.uniform(.15, .55)
    # the window band, the sign, the canopy and the doors
    w.rect(.7, L-.7, 9.7, 12.6, GLASS, .08)
    for u in np.linspace(.7, L-.7, 9): w.slab(u-.09, u+.09, 9.7, 12.6, FRAME, .2)
    for h in (9.6, 11.85, 12.6): w.slab(.6, L-.6, h, h+.12, FRAME, .24)
    w.slab(.4, L-.4, 7.9, 9.5, GOLD, .35)
    sign(w, 'MAGYAR SZÍNHÁZ', L/2, 8.3, .72, .37)
    w.rect(.6, L-.6, 6.0, 7.8, (.16, .13, .11), .1)
    for u in np.arange(1.0, L-1.6, 1.55): w.rect(u, u+1.25, 6.2, 7.65, jit(random.choice(((.45, .18, .14), (.62, .50, .36), (.18, .24, .38))), .15), .13)
    w.slab(-.2, L+.2, 4.6, 5.7, DARK, 2.3)
    w.rect(1.2, L-1.2, 0, 4.0, GLASS, .1)
    for u in np.linspace(1.2, L-1.2, 9): w.slab(u-.06, u+.06, 0, 4.0, GOLD, .18)
    w.slab(1.2, L-1.2, 3.0, 3.12, GOLD, .18)
    for u in (.55, L-.55): w.slab(u-.4, u+.4, -.2, 4.6, (.16, .15, .14), .4)

# the long sides and the back: windows between dark green fins over black stone
for i in (0, 4, 5, 6, 7):
    w = side(i); L = w.L; top = H-1.2
    w.rect(0, L, -1.5, 4.4, DARK, .02)
    for u in np.arange(.2, L-.6, 1.4):
        for h in np.arange(.2, 4.2, 1.05): w.rect(u, min(u+1.34, L), h, h+.99, jit((.13, .13, .14), .15), .05)
    w.rect(0, L, 4.4, top, PANEL, 0)
    n = max(1, round(L/1.5))
    for k in range(n):
        u0 = k*L/n
        for h in np.arange(4.9, top-2.2, 3.1): w.rect(u0+.2, u0+L/n-.2, h+.9, h+2.6, GLASS, .04)
        w.slab(u0, u0+.16, 4.4, top, FIN, .35)
    w.slab(0, L, 4.3, 4.6, DARK, .4)
    stones(w, 0, L, top, H, TAN2)

# the roof, a step below the parapet, and the stage tower
c = RING.mean(0)
for a, b in zip(RING, np.roll(RING, -1, 0)):
    quad(P(a[0], H-.3, a[1]), P(b[0], H-.3, b[1]), P(c[0], H-.3, c[1]), P(c[0], H-.3, c[1]), ROOF, (0, 1, 0))
w = side(7); d = side(5)
q = [np.array((1342.5, -640.0))+np.array(v) for v in ((-7.5, .5), (-.5, -8.5), (7.5, -2.0), (.5, 7.0))]
m = sum(q)/4
for a, b in zip(q, q[1:]+q[:1]):
    o = (a+b)/2-m; quad(P(a[0], H-.3, a[1]), P(b[0], H-.3, b[1]), P(b[0], H+6.5, b[1]), P(a[0], H+6.5, a[1]), (.42, .41, .40), (o[0], 0, o[1]))
quad(*[P(v[0], H+6.5, v[1]) for v in q], ROOF, (0, 1, 0))

w = side(2); a = np.array((w(w.L/2, 0, 0)[0], w(w.L/2, 0, 0)[2])); o = np.array((w.o[0], w.o[1]))
save('magyar', [((a[0]+o[0]*34, a[1]+o[1]*34, 10), (a[0], a[1], 11)), ((1270, -640, 45), (1340, -642, 10))], (a[0], a[1]))

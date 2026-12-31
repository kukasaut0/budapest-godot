"""Gül Baba's tomb and the colonnade round its garden, after photographs: an octagon of rough ashlar under a low lead dome,
slim white columns with turquoise capitals under a flat metal roof. Coordinates are relative to the tomb's centre, h above the ground there."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import TAU, jit, quad, P, box, lathe, save, Wall

C = np.array((-1509.75, -2057.05))
STONE, FRAME, MARBLE, TEAL = (.66, .62, .53), (.73, .69, .60), (.88, .87, .83), (.13, .52, .53)
LEAD, ZINC, IRON, GOLD, PAVE, GRASS = (.28, .30, .32), (.50, .52, .53), (.09, .09, .09), (.82, .66, .24), (.40, .38, .36), (.27, .38, .17)
random.seed(3)


def octagon(R): return [(R*math.cos(TAU*(i+.5)/8), R*math.sin(TAU*(i+.5)/8)) for i in range(8)]


def prism(R, h0, h1, col):
    K = octagon(R)
    for a, b in zip(K, K[1:]+K[:1]):
        w = Wall(a, b, np.add(a, b)); w.rect(0, w.L, h0, h1, col)
    for a, b in zip(K, K[1:]+K[:1]): quad(P(0, h1, 0), P(a[0], h1, a[1]), P(b[0], h1, b[1]), P(b[0], h1, b[1]), col, (0, 1, 0))


R, H = 4.2, 5.5
prism(R+.75, -2.0, .16, PAVE); prism(R+.4, .16, .34, FRAME)
K = octagon(R)
for i, (a, b) in enumerate(zip(K, K[1:]+K[:1])):
    w = Wall(a, b, np.add(a, b)); L = w.L
    h, row = .34, 0
    while h < H-.01:                                   # rough ashlar, every stone its own shade
        t = min(.46+random.random()*.12, H-h)
        if H-h-t < .25: t = H-h
        u = 0.0
        while u < L-.01:
            v = min(u+.55+random.random()*.8, L)
            if L-v < .3: v = L
            w.rect(u, v, h, h+t, jit((.58, .55, .47), .02)); w.rect(u+.012, v-.012, h+.012, h+t-.012, jit(STONE, .09), .008); u = v
        h += t; row += 1
    w.slab(0, .28, .34, H-.45, FRAME, .07); w.slab(L-.28, L, .34, H-.45, FRAME, .07); w.slab(.28, L-.28, H-.75, H-.45, FRAME, .07)
    w.slab(0, L, .34, .8, FRAME, .1); w.slab(0, L, H-.45, H-.2, FRAME, .14); w.slab(0, L, H-.2, H, LEAD, .28)
    if abs(math.atan2(w.o[1], w.o[0])) < .1:          # the door faces east
        m = L/2
        w.slab(m-.85, m+.85, .34, 2.95, FRAME, .11); w.rect(m-.55, m+.55, .34, 2.25, IRON, .125)
        arch = lambda mm, h0, r, col, e, tip=0.0: [quad(w(mm, h0, e), w(mm+r*math.cos(math.pi*k/12), h0+r*math.sin(math.pi*k/12)+tip*math.sin(math.pi*k/12)**6, e), w(mm+r*math.cos(math.pi*(k+1)/12), h0+r*math.sin(math.pi*(k+1)/12)+tip*math.sin(math.pi*(k+1)/12)**6, e), w(mm, h0, e), col, (w.o[0], 0, w.o[1])) for k in range(12)]
        arch(m, 2.25, .55, IRON, .125)
        arch(m, 3.2, .95, FRAME, .09, .35); arch(m, 3.2, .62, IRON, .1)
        for k in range(-3, 4): w.slab(m+k*.15-.012, m+k*.15+.012, .34, 2.25+math.sqrt(max(.3-(k*.15)**2, 0)), (.24, .22, .2), .15)
        for y in (.9, 1.45, 2.0): w.slab(m-.55, m+.55, y, y+.025, (.24, .22, .2), .15)
        w.slab(m-1.0, m+1.0, .16, .34, FRAME, .55); w.slab(m-1.25, m+1.25, -.02, .16, FRAME, .95)
    if i == 0: w.slab(.02, .12, .2, H-.2, LEAD, .2)     # the downpipe

# the dome: lead sheets with standing seams, a gilt finial with a crescent
prof = [(3.55, H), (3.52, H+.3), (3.3, H+.8), (2.9, H+1.3), (2.3, H+1.72), (1.55, H+2.02), (.75, H+2.18), (0, H+2.22)]
lathe((0, 0), prof, 40, LEAD, jitter=.04)
for k in range(20):
    t = TAU*k/20; c, s = math.cos(t), math.sin(t); n = np.array((-s, c))*.035
    for (r0, h0), (r1, h1) in zip(prof[:-2], prof[1:-1]):
        a, b = np.array((c, s))*(r0+.04), np.array((c, s))*(r1+.04)
        quad(P(*(a-n)[:1], h0+.04, (a-n)[1]), P((a+n)[0], h0+.04, (a+n)[1]), P((b+n)[0], h1+.04, (b+n)[1]), P((b-n)[0], h1+.04, (b-n)[1]), (.36, .38, .40), (c, .6, s))
T = H+2.2
lathe((0, 0), [(.12, T), (.1, T+.3), (.27, T+.5), (.27, T+.66), (.07, T+.85), (.17, T+1.0), (.17, T+1.1), (.05, T+1.22), (.04, T+1.55)], 12, GOLD, jitter=0)
m = [(math.cos(a)*.3, math.sin(a)*.3) for a in np.linspace(math.radians(125), math.radians(415), 14)]
for (u0, v0), (u1, v1) in zip(m, m[1:]):
    for z, o in ((.04, 1), (-.04, -1)): quad(P(u0, T+1.82+v0, z), P(u1, T+1.82+v1, z), P(u1*.72, T+1.86+v1*.72, z), P(u0*.72, T+1.86+v0*.72, z), GOLD, (0, 0, o))

# ---------------------------------------------------------------- the colonnade
OUT = [np.array(p)-C for p in ((-1524.3, -2073.7), (-1501.2, -2074.2), (-1500.4, -2034.3), (-1523.3, -2034.0), (-1524.0, -2044.0), (-1524.6, -2067.8))]
IN = [np.array(p)-C for p in ((-1520.0, -2067.4), (-1505.7, -2067.7), (-1505.0, -2044.2), (-1520.0, -2044.0), (-1520.0, -2044.0), (-1520.0, -2067.4))]
n = len(OUT)


def column(p, top=3.35):
    x, z = p
    box((x, z), (1, 0), -.3, .42, .42, .42, FRAME)
    lathe((x, z), [(.17, .42), (.165, 1.5), (.14, top-.42)], 10, MARBLE, jitter=.01)
    lathe((x, z), [(.15, top-.42), (.18, top-.34), (.17, top-.28), (.3, top-.05)], 8, TEAL, jitter=.02)
    box((x, z), (1, 0), top-.05, top+.08, .62, .62, MARBLE)


for i in range(n):
    a, b, c, d = OUT[i], OUT[(i+1) % n], IN[(i+1) % n], IN[i]
    quad(P(a[0], .06, a[1]), P(b[0], .06, b[1]), P(c[0], .06, c[1]), P(d[0], .06, d[1]), jit(FRAME, .03), (0, 1, 0))      # the floor
    mo, mi = (a+b)/2, (d+c)/2; ma, mb, mc, md = a+(a-d)*.04, b+(b-c)*.04, c+(c-b)*.06, d+(d-a)*.06
    ridge = lambda p, q: p*.5+q*.5
    for p0, p1, q1, q0 in ((ma, mb, ridge(b, c), ridge(a, d)), (ridge(a, d), ridge(b, c), mc, md)):      # a low ridged roof of metal
        hi = lambda p: 4.0 if any(np.allclose(p, r) for r in (ridge(a, d), ridge(b, c))) else 3.62
        quad(P(p0[0], hi(p0), p0[1]), P(p1[0], hi(p1), p1[1]), P(q1[0], hi(q1), q1[1]), P(q0[0], hi(q0), q0[1]), ZINC, (0, 1, 0))
        L = float(np.hypot(*(p1-p0)))
        for k in range(1, int(L/.9)):
            f = k/(L/.9); s0, s1 = p0+(p1-p0)*f, q0+(q1-q0)*f; t = (p1-p0)/max(L, 1e-6)*.03
            quad(P((s0-t)[0], hi(p0)+.03, (s0-t)[1]), P((s0+t)[0], hi(p0)+.03, (s0+t)[1]), P((s1+t)[0], hi(q0)+.03, (s1+t)[1]), P((s1-t)[0], hi(q0)+.03, (s1-t)[1]), LEAD, (0, 1, 0))
    for p, q, m in ((a, b, -1), (d, c, 1)):           # beams under the eaves, seen from both sides, and the ceiling
        if np.hypot(*(q-p)) < .5: continue
        for o in (-1, 1):
            e = (q-p)/np.hypot(*(q-p)); nn = np.array((-e[1], e[0]))*o*.14; w = Wall(p+nn, q+nn, nn); w.rect(0, w.L, 3.43, 3.66, MARBLE)
    quad(P(a[0], 3.55, a[1]), P(b[0], 3.55, b[1]), P(c[0], 3.55, c[1]), P(d[0], 3.55, d[1]), (.72, .70, .66), (0, -1, 0))
    for p, q, outer in ((a, b, True), (d, c, False)):
        L = float(np.hypot(*(q-p)))
        if L < 1: continue
        k = max(int(L/2.9+.5), 1)
        for j in range(k): column(p+(q-p)*j/k)
        if outer:                                    # the stone rail with pointed openings
            e = (q-p)/L; m_ = np.array((e[1], -e[0]))
            for o in (-1, 1):
                w = Wall(p+m_*.09*o, q+m_*.09*o, m_*o); w.rect(0, L, .06, .32, FRAME); w.rect(0, L, .88, 1.08, MARBLE)
                u = .1
                while u < L-.3: w.rect(u, u+.16, .32, .88, FRAME); quad(w(u+.16, .7), w(u+.29, .88), w(u+.16, .88), w(u+.16, .88), FRAME, (w.o[0], 0, w.o[1])); quad(w(u+.29, .88), w(u+.42, .7), w(u+.42, .88), w(u+.42, .88), FRAME, (w.o[0], 0, w.o[1])); u += .42
            box(tuple((p+q)/2), tuple(e), 1.08, 1.12, L, .26, MARBLE)
            box(tuple((p+q)/2), tuple(e), -2.6, .06, L, .5, (.58, .53, .45))      # the retaining wall
# the garden: cobbles round the tomb, beds of grass and roses
g = IN
quad(*[P(g[k][0], .05, g[k][1]) for k in (0, 1, 2, 3)], PAVE, (0, 1, 0))
for x0, x1, z0, z1 in ((-8.8, -5.8, -8.6, -1.6), (-8.8, -5.8, 1.6, 10.6), (-3.5, 2.8, 6.4, 10.6)):
    quad(P(x0, .12, z0), P(x1, .12, z0), P(x1, .12, z1), P(x0, .12, z1), GRASS, (0, 1, 0))
    for k in range(26):
        x, z = random.uniform(x0+.3, x1-.3), random.uniform(z0+.3, z1-.3)
        lathe((x, z), [(.05, .1), (.22, .3), (.14, .5), (0, .56)], 6, jit((.17, .3, .12), .12))
        for q in range(3): lathe((x+random.uniform(-.15, .15), z+random.uniform(-.15, .15)), [(0, .46), (.06, .52), (0, .58)], 5, (.70, .09, .12) if k % 3 else (.86, .42, .45))

save('gulbaba', views=[((26, -6, 7), (0, 0, 3)), ((30, 30, 24), (-6, 0, 1)), ((13, -10, 2), (0, 0, 2.6))], centre=(0, 0))

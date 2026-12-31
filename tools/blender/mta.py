"""The Hungarian Academy of Sciences on Széchenyi István tér (relation 11772), rebuilt after two photographs: the middle of the south front wears one of them (columns,
balcony and cornices standing out of it, its windows and doors let in), the three-storey wings and the other fronts repeat one photographed bay over a rusticated ground
floor, and the roofs ring the mapped courtyard. Heights in metres from the solved cameras."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import classical
classical.STONE = (1, 0, 1); classical.SHADE = (.54, .50, .40); classical.WHITE = (.70, .68, .58)
classical.BASE = (1, 0, 1); classical.FRAME = (.30, .24, .17)
from classical import arched, rusticated, entablature, balustrade, pier, wall
from stone import P, quad, jit, save
import sheets

SIDE, ROOF, ROOF2, GLASSROOF = (.60, .56, .44), (.20, .13, .12), (.23, .15, .13), (.30, .37, .46)


def face(w, L):
    """the same wall for the photographed sheets: from the left to the right as seen from outside"""
    p, q = (w(u, 0, 0) for u in (0, L)); p, q = (p[0], p[2]), (q[0], q[2]); d = np.subtract(q, p)/L
    return (sheets.wall(p, q), False) if np.dot((-d[1], d[0]), (w.o[0], w.o[1])) > 0 else (sheets.wall(q, p), True)


def prism(f, w, u0, u1, h0, h1, e, s0=None, s1=None):
    """a piece of the front standing e out of it: the photograph on its face, plain stone round it"""
    sheets.pane('front', f, u0, u1, h0, h1, u0 if s0 is None else s0, u1 if s1 is None else s1, h0, h1, e)
    for a, b in ((u0, u0), (u1, u1)): quad(f(a, h0, 0), f(a, h0, e), f(a, h1, e), f(a, h1, 0), SIDE, (f.d[0]*(1 if a == u1 else -1), 0, f.d[1]*(1 if a == u1 else -1)))
    quad(f(u0, h1, 0), f(u1, h1, 0), f(u1, h1, e), f(u0, h1, e), classical.WHITE, (0, 1, 0))
    quad(f(u0, h0, 0), f(u1, h0, 0), f(u1, h0, e), f(u0, h0, e), classical.SHADE, (0, -1, 0))


def length(a, b): return float(np.linalg.norm(np.subtract(b, a)))


def wing(a, b, o, door=()):
    w = wall(a, b, o); L = length(a, b); n = round((L-2.6)/3.6); bw = (L-2.6)/n; f, _ = face(w, L)
    rusticated(w, 0, L, 7.9)
    for i in range(n):
        u = 1.3+bw*(i+.5)
        if i in door: w.rect(u-.95, u+.95, 0, 5.0, classical.FRAME, .14); arched(w, u, 1.0, 5.6, 1.9, .12)
        else: arched(w, u, 3.5, 3.1, 1.55, .12)
        sheets.pane('wing', f, 1.3+bw*i, 1.3+bw*(i+1), 8.3, 19.6, 0, 3.6, 8.3, 19.6, 0,
                    holes=[(1.8, 1.85, (9.5, 12.1, 13.05), .3), (1.22, .86, (16.05, 18.2, 18.62), .25), (2.4, .86, (16.05, 18.2, 18.62), .25)])
    for u0 in (0, L-1.3):
        w.rect(u0, u0+1.3, 8.3, 19.6, classical.STONE, 0); w.slab(u0+.15, u0+1.15, 8.9, 14.45, classical.WHITE, .14); w.slab(u0+.15, u0+1.15, 15.0, 19.6, classical.WHITE, .14)
    w.slab(0, L, 7.9, 8.3, classical.WHITE, .4); w.slab(0, L, 14.45, 14.95, classical.WHITE, .3)
    entablature(w, 0, L, 19.6, 21.45)
    balustrade(w, 0, L, 21.45, 0, 1.55)
    for i in range(0, n+1, 2): pier(w, min(max(1.3+bw*i, .4), L-.4), 21.45, 0, 1.75)


# the middle of the south front
A, B = (-653.2, -387.1), (-621.8, -391.8)
w = wall(A, B, (0, 1), .6); L = length(A, B); f, flip = face(w, L); assert not flip
DOORS = (9.65, 15.8, 21.6)
holes = [(u, 2.4, (10.1, 14.75, 15.95), .35) for u in (4.45, 10.2, 15.95, 21.7, 27.45)]
holes += [(4.55+5.72*i+s, .86, (22.85, 25.3, 25.7), .3) for i in range(5) for s in (-.68, .68)]
holes += [(u, 2.55, (.02, 5.55, 6.8), .7) for u in DOORS]
sheets.pane('front', f, 0, L, 0, 30.4, 0, L, 0, 30.4, 0, holes=holes)
w.rect(0, L, -2.5, 0, classical.BASE, 0)
for u0, u1 in ((0, DOORS[0]-1.6), (DOORS[0]+1.6, DOORS[1]-1.6), (DOORS[1]+1.6, DOORS[2]-1.6), (DOORS[2]+1.6, L)): w.slab(u0, u1, -2.5, 1.0, classical.BASE, .22)
for c in (1.28, 7.04, 12.85, 18.8, 24.65, 30.3):
    for s in (-.83, .83):
        u = c+s
        prism(f, w, u-.55, u+.55, 9.8, 12.5, .65); prism(f, w, u-.45, u+.45, 12.5, 18.55, .5); prism(f, w, u-.58, u+.58, 18.55, 19.25, .65)
        prism(f, w, u-.45, u+.45, 21.75, 22.6, .55); prism(f, w, u-.36, u+.36, 22.6, 27.25, .45); prism(f, w, u-.48, u+.48, 27.25, 27.95, .55)
prism(f, w, -.1, L+.1, 8.2, 9.8, .85)                      # the balcony
prism(f, w, -.35, L+.35, 19.25, 21.2, .7); prism(f, w, -.6, L+.6, 21.2, 21.75, 1.0)      # the entablature with its letters
prism(f, w, -.35, L+.35, 27.95, 29.55, .7); prism(f, w, -.5, L+.5, 29.55, 30.4, 1.15)
balustrade(w, 0, L, 30.4, .5, 1.45)
for c in (1.43, 7.16, 12.9, 18.65, 24.4, 30.2): w.slab(max(c-.95, 0), min(c+.95, L), 30.4, 31.95, classical.WHITE, .9)

# the returns of the middle and the back of its top storey: the outer bay again
Q = [A, B, (-624.0, -406.0), (-655.3, -401.0)]
for a, b, o in ((Q[3], Q[0], (-1, 0)), (Q[1], Q[2], (1, 0)), (Q[2], Q[3], (0, -1))):
    s = wall(a, b, o, .55 if o[0] else 0); M = length(a, b); g, _ = face(s, M); n = max(1, round(M/5.75)); s.rect(0, M, -2, 8.0, classical.STONE, 0)
    for i in range(n): sheets.pane('front', g, M/n*i, M/n*(i+1), 8.0, 30.4, 1.4, 6.9, 8.0, 30.4)
    entablature(s, 0, M, 29.0, 30.4); balustrade(s, 0, M, 30.4, 0, 1.45)


def band(a, b, ha, hb, col):
    for i in range(len(a)):
        j = (i+1) % len(a)
        quad(P(a[i][0], ha, a[i][1]), P(a[j][0], ha, a[j][1]), P(b[j][0], hb, b[j][1]), P(b[i][0], hb, b[i][1]), jit(col, .02), (0, 1, 0))


def inset(q, d):
    c = np.mean(q, 0); return [tuple(np.array(p)+(c-p)/np.linalg.norm(c-p)*d) for p in q]


R0, R1 = inset(Q, 1.6), inset(Q, 8.0)
band(Q, R0, 30.4, 30.45, ROOF); band(R0, R1, 30.45, 33.5, ROOF)
band(R1, inset(R1, 2.5), 33.5, 34.3, GLASSROOF); quad(*[P(x, 34.3, z) for x, z in inset(R1, 2.5)], GLASSROOF, (0, 1, 0))

# the roof round the courtyard
O = [(-679.3, -441.3), (-669.6, -393.9), (-608.6, -403.4), (-624.6, -449.9)]
I = [(-659.9, -432.6), (-657.5, -414.6), (-628.1, -418.8), (-634.1, -436.1)]
M = [tuple((np.array(a)+b)/2) for a, b in zip(O, I)]
band(O, M, 21.6, 25.3, ROOF2); band(M, I, 25.3, 21.6, ROOF)
for i in range(4):
    a, b = I[i], I[(i+1) % 4]; s = wall(a, b, tuple(np.mean(I, 0)-(np.array(a)+b)/2), 0); K = length(a, b); s.rect(0, K, -1, 21.6, classical.STONE, 0)
    for k in range(int(K//3.6)):
        for h, hh in ((3.5, 3.0), (9.6, 3.4), (16.0, 2.6)): arched(s, 1.8+3.6*k, h, hh, 1.5, .03)

# the rounded hall that stands into the courtyard
H = [(-649.9, -415.6), (-649.9, -419.5), (-647.2, -423.5), (-642.9, -425.1), (-638.0, -423.6), (-635.7, -420.9), (-634.9, -417.4)]
for a, b in zip(H, H[1:]):
    s = wall(a, b, tuple((np.array(a)+b)/2-(-642.5, -417.0)), 0); K = length(a, b); s.rect(0, K, -1, 17, classical.STONE, 0); arched(s, K/2, 9.5, 4.5, 1.5, .05); s.slab(0, K, 16.5, 17, classical.WHITE, .25)
    quad(P(a[0], 17, a[1]), P(b[0], 17, b[1]), P(-642.5, 20, -416.0), P(-642.5, 20, -416.0), ROOF, (0, 1, 0))

wing((-670.3, -392.7), (-654.5, -395.1), (0, 1))
wing((-623.1, -399.9), (-607.2, -402.4), (0, 1))
wing((-680.3, -442.3), (-670.3, -392.7), (-1, 0), door=(6,))
wing((-607.2, -402.4), (-624.0, -451.0), (1, 0), door=(6,))
wing((-624.0, -451.0), (-680.3, -442.3), (0, -1), door=(7,))

save('mta_base', [((-630, -335, 14), (-640, -395, 15)), ((-655, -360, 4), (-640, -392, 16)), ((-725, -370, 30), (-660, -420, 12))], (-640, -415))
sheets.save_panels('mta')

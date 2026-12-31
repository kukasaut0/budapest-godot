"""One tower of the Chain Bridge, in its own frame: x along the bridge, h above the deck, z across. oldbridges.py
places it twice and stretches the height to the mapped one (nominal 29 m above the deck). Shape from photographs
(Commons), width and depth from the mapped footprint of the pylon."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import TAU, jit, quad, P, box, save

H, R, SPRING, SHAFT = 29.0, 3.75, 11.4, 20.6
STONE, JOINT, TRIM, ROUGH, SHADE = (.715, .69, .62), (.56, .54, .48), (.77, .745, .675), (.66, .63, .56), (.58, .55, .49)
CARVED, BRONZE, DARK = (.74, .715, .645), (.40, .47, .47), (.24, .22, .19)


def D(h): return 4.9-.95*min(max(h/SHAFT, 0), 1)      # half depth along the bridge: the walls lean in
def W(h): return 9.6-1.15*min(max(h/SHAFT, 0), 1)     # half width across


def face(sx, u, h, e=0.0): return P(sx*(D(h)+e), h, u)      # the two faces the road runs through
def side(sz, u, h, e=0.0): return P(u, h, sz*(W(h)+e))
def out_of(f, s): return (s, .06, 0) if f is face else (0, .06, s)


def hole(h):
    return R if h <= SPRING else math.sqrt(max(R*R-(h-SPRING)**2, 0))


def patch(f, s, a0, a1, h0, b0, b1, h1, col, e=0.0):
    """from a0..a1 at h0 to b0..b1 at h1"""
    quad(f(s, a0, h0, e), f(s, a1, h0, e), f(s, b1, h1, e), f(s, b0, h1, e), col, out_of(f, s))


def stud(f, s, a0, a1, h0, h1, col, e, chamfer=0.0):
    """a block standing e out of a wall, with sloped edges"""
    c = chamfer; A = [(a0, h0), (a1, h0), (a1, h1), (a0, h1)]; B = [(a0+c, h0+c), (a1-c, h0+c), (a1-c, h1-c), (a0+c, h1-c)]
    quad(*[f(s, u, h, e) for u, h in B], col, out_of(f, s))
    for i in range(4):
        j = (i+1) % 4; n = (0, -1 if i == 0 else 1 if i == 2 else .2, 0)
        o = out_of(f, s); quad(f(s, *A[i]), f(s, *A[j]), f(s, *B[j], e), f(s, *B[i], e), col, (o[0]+n[0]*.5, n[1], o[2]+n[2]*.5))


def ashlar(f, s, h0, h1, spans, step=.95, block=2.5):
    """smooth large stones with fine joints; spans(h) gives the solid intervals"""
    n = max(int((h1-h0)/step+.5), 1); step = (h1-h0)/n
    for i in range(n):
        y0, y1 = h0+step*i, h0+step*(i+1)
        for (p, q), (r, t) in zip(spans(y0), spans(y1)):
            patch(f, s, p, q, y0, r, t, y1, JOINT)
            u, k = p, 0
            while u < q-.05:
                e = min(u+(block*.55 if k == 0 and i % 2 else block), q)
                if q-e < .7: e = q
                a0, b0 = (p if u == p else u), (r if u == p else u); a1, b1 = (q if e == q else e), (t if e == q else e)
                if a1-a0 > .06 and b1-b0 > .06: patch(f, s, a0+.015, a1-.015, y0+.025, b0+.015, b1-.015, y1-.005, jit(STONE, .035), .012)
                u, k = e, k+1


for sx in (-1, 1):
    def spans(h, sx=sx): x = hole(h) if h < SPRING+R else 0; return [(-W(h), -x), (x, W(h))]
    ashlar(face, sx, -1.9, SPRING, spans); ashlar(face, sx, SPRING, SPRING+R, spans, .45); ashlar(face, sx, SPRING+R, SHAFT, lambda h: [(-W(h), 0), (0, W(h))])
    # the rough plinth
    for i in range(5):
        h0, h1 = -1.9+i*1.0, -1.9+(i+1)*1.0
        for sd in (-1, 1):
            u = R+(.0 if i % 2 else .0)
            L = [R, R+1.9, R+3.6, W(h1)] if i % 2 else [R, R+1.3, R+3.0, R+4.6, W(h1)]
            for a, b in zip(L, L[1:]): a0, a1 = sorted((sd*a, sd*b)); stud(face, sx, a0+.03, a1-.03, h0+.03, h1-.03, jit(ROUGH, .06), .34, .12)
    # rough blocks up the sides of the opening, long and short in turn
    h, i = 4.0, 0
    while h < SPRING-.05:
        h1 = min(h+.93, SPRING); w = 2.0 if i % 2 else 1.25
        for sd in (-1, 1): a0, a1 = sorted((sd*R, sd*(R+w))); stud(face, sx, a0, a1, h+.03, h1-.03, jit(ROUGH, .06), .24, .1)
        h, i = h1, i+1
    # the wedge stones
    n = 15
    for k in range(n):
        t0, t1 = math.pi*k/n+.01, math.pi*(k+1)/n-.01; r1 = R+(1.95 if k % 2 == 0 else 1.45); e = .3 if k % 2 == 0 else .2; col = jit(ROUGH, .05)
        def at(r, t, w): h = SPRING+r*math.sin(t); return face(sx, r*math.cos(t), h, w)
        quad(at(R, t0, e), at(r1, t0, e), at(r1, t1, e), at(R, t1, e), col, (sx, 0, 0))
        for r, sg in ((R, -1), (r1, 1)):
            tm = (t0+t1)/2; quad(at(r, t0, 0), at(r, t0, e), at(r, t1, e), at(r, t1, 0), col, (0, sg*math.sin(tm), sg*math.cos(tm)))
        for t, sg in ((t0, -1), (t1, 1)): quad(at(R, t, 0), at(R, t, e), at(r1, t, e), at(r1, t, 0), col, (0, sg*math.cos(t), -sg*math.sin(t)))
    # corner stones of the shaft
    h, i = 4.0, 0
    while h < SHAFT-.05:
        h1 = min(h+.95, SHAFT); w = 1.5 if i % 2 else 1.0
        for sd in (-1, 1): a0, a1 = sorted((sd*(W(h1)-w), sd*W(h1))); stud(face, sx, a0, a1, h+.02, h1-.02, jit(STONE, .03), .07, .03)
        h, i = h1, i+1

for sz in (-1, 1):
    ashlar(side, sz, -1.9, SHAFT, lambda h: [(-D(h), D(h))])
    for i in range(5):
        h0, h1 = -1.9+i*1.0, -1.9+(i+1)*1.0; L = [-D(h1), -2.4, .4, 2.9, D(h1)] if i % 2 else [-D(h1), -3.2, -1.0, 1.8, D(h1)]
        for a, b in zip(L, L[1:]): stud(side, sz, a+.03, b-.03, h0+.03, h1-.03, jit(ROUGH, .06), .34, .12)
    h, i = 4.0, 0
    while h < SHAFT-.05:
        h1 = min(h+.95, SHAFT); w = 1.5 if i % 2 else 1.0
        for sd in (-1, 1): a0, a1 = sorted((sd*(D(h1)-w), sd*D(h1))); stud(side, sz, a0, a1, h+.02, h1-.02, jit(STONE, .03), .07, .03)
        h, i = h1, i+1

# the passage: jambs and vault, as deep as the tower
rim = [(-R, -1.9), (-R, 3.2), (-R, 7.3)]+[(R*math.cos(math.pi-math.pi*i/20), SPRING+R*math.sin(math.pi-math.pi*i/20)) for i in range(21)]+[(R, 7.3), (R, 3.2), (R, -1.9)]
for (z0, h0), (z1, h1) in zip(rim, rim[1:]):
    zm, hm = (z0+z1)/2, (h0+h1)/2; out = (0, -(hm-SPRING) if hm > SPRING else 0, -zm); k = max(int(abs(h1-h0)/.95+.5), 1)
    for i in range(k):
        ya, yb = h0+(h1-h0)*i/k, h0+(h1-h0)*(i+1)/k; za, zb = z0+(z1-z0)*i/k, z0+(z1-z0)*(i+1)/k
        for j in range(4):
            f0, f1 = -1+j/2, -1+(j+1)/2
            quad(P(f0*D(ya), ya, za), P(f1*D(ya), ya, za), P(f1*D(yb), yb, zb), P(f0*D(yb), yb, zb), jit(STONE, .07), out)


def ring(h0, h1, e, col=TRIM, dd=None, ww=None):
    """a moulding all round at the size of the shaft's top (or dd, ww), e proud"""
    d = (D(h0) if dd is None else dd)+e; w = (W(h0) if ww is None else ww)+e
    box((0, 0), (1, 0), h0, h1, 2*d, 2*w, col); quad(P(-d, h0, -w), P(d, h0, -w), P(d, h0, w), P(-d, h0, w), col, (0, -1, 0))


def legs(h0, h1, e, col=TRIM):
    for s in (-1, 1):
        d, a, b = D(h0)+e, R, W(h0)+e; box((0, s*(a+b)/2), (1, 0), h0, h1, 2*d, b-a, col)
        quad(P(-d, h0, s*a), P(d, h0, s*a), P(d, h0, s*b), P(-d, h0, s*b), col, (0, -1, 0))


legs(3.1, 3.45, .5); legs(3.45, 3.85, .32); legs(3.85, 4.05, .14, SHADE)
legs(SPRING-.5, SPRING-.2, .3); legs(SPRING-.2, SPRING+.05, .45)


def rose(f, s, u, h, r=.38):
    for k in range(8):
        a0, a1 = TAU*k/8, TAU*(k+1)/8; am = (a0+a1)/2
        p = lambda rr, a, e: f(s, u+rr*math.cos(a), h+rr*math.sin(a), e)
        quad(p(0, 0, .22), p(r*.75, a0, .1), p(r, am, .12), p(r*.75, a1, .1), BRONZE, out_of(f, s))


# architrave, frieze with rosettes and little consoles, teeth, the great cornice
d1, w1 = D(SHAFT), W(SHAFT)
ring(SHAFT, SHAFT+.3, .18); ring(SHAFT+.3, SHAFT+.75, .08, STONE); ring(SHAFT+.75, SHAFT+1.0, .24)
ring(SHAFT+1.0, SHAFT+2.35, 0, STONE)
for sx in (-1, 1):
    for i in range(12):
        u = -w1+.75+i*(2*w1-1.5)/11; rose(face, sx, u, SHAFT+1.67)
    for i in range(11):
        u = -w1+.75+(i+.5)*(2*w1-1.5)/11; box((sx*(d1+.12), u), (1, 0), SHAFT+1.15, SHAFT+2.35, .24, .26, CARVED)
for sz in (-1, 1):
    for i in range(6): rose(side, sz, -d1+.7+i*(2*d1-1.4)/5, SHAFT+1.67)
    for i in range(5): box((-d1+.7+(i+.5)*(2*d1-1.4)/5, sz*(w1+.12)), (1, 0), SHAFT+1.15, SHAFT+2.35, .26, .24, CARVED)
ring(SHAFT+2.35, SHAFT+2.6, .22)
for s in (-1, 1):
    for i in range(30): box((s*(d1+.4), -w1+.1+i*(2*w1-.2)/29), (1, 0), SHAFT+2.6, SHAFT+2.95, .42, .3, CARVED, False)
    for i in range(14): box((-d1+.1+i*(2*d1-.2)/13, s*(w1+.4)), (1, 0), SHAFT+2.6, SHAFT+2.95, .3, .42, CARVED, False)
ring(SHAFT+2.6, SHAFT+2.95, .2, SHADE)
ring(SHAFT+2.95, SHAFT+3.25, .85); ring(SHAFT+3.25, SHAFT+3.75, 1.25); ring(SHAFT+3.75, SHAFT+3.95, 1.4, CARVED)
# the attic: plain, a step back, with its own small cornice and flat top
A = SHAFT+3.95
ring(A, A+.6, .05, TRIM, d1-.1, w1-.15); ring(A+.6, H-1.15, -.15, STONE, d1-.1, w1-.15)
for sx in (-1, 1):
    x = sx*(d1-.25+.04)
    for z0, z1, h0, h1 in ((-6.2, 6.2, A+.9, A+1.0), (-6.2, 6.2, H-1.55, H-1.45), (-6.2, -6.1, A+1.0, H-1.55), (6.1, 6.2, A+1.0, H-1.55)): box((x, (z0+z1)/2), (1, 0), h0, h1, .08, z1-z0, TRIM)
ring(H-1.15, H-.9, .12, TRIM, d1-.1, w1-.15); ring(H-.9, H-.45, .55, TRIM, d1-.1, w1-.15); ring(H-.45, H, .05, CARVED, d1-.2, w1-.3)


def blob(c, r, col, n=8, m=5):
    """an egg round c = (x, h, z) with half sizes r"""
    pt = lambda i, j: P(c[0]+r[0]*math.sin(math.pi*j/m)*math.cos(TAU*i/n), c[1]-r[1]*math.cos(math.pi*j/m), c[2]+r[2]*math.sin(math.pi*j/m)*math.sin(TAU*i/n))
    cl = jit(col, .03)
    for j in range(m):
        for i in range(n):
            a, b, e, f = pt(i, j), pt(i+1, j), pt(i+1, j+1), pt(i, j+1); q = np.mean([a, b, e, f], 0)-c
            quad(a, b, e, f, cl, tuple(q))


def leaf(sx, x, h, z, ang, L, w, col):
    """a flat leaf on the face, pointing at ang from the upright"""
    d = np.array((math.sin(ang), math.cos(ang))); n = np.array((d[1], -d[0])); o = np.array((z, h))
    p = lambda a, b, e=0: P(sx*(x+e), (o+d*a+n*b)[1], (o+d*a+n*b)[0])
    quad(p(0, 0), p(L*.55, w/2), p(L, 0, .05), p(L*.55, 0, .14), col, (sx, 0, 0)); quad(p(0, 0), p(L*.55, 0, .14), p(L, 0, .05), p(L*.55, -w/2), col, (sx, 0, 0))


random.seed(11)
top = SPRING+R
for sx in (-1, 1):
    xo = D(top)+.3
    box((sx*(D(top)+.2), 0), (1, 0), top-.45, top+1.75, .5, 1.35, ROUGH)      # the keystone behind the head
    X = D(top)+.75; h = top+.5
    blob((sx*(X-.15), h+.05, 0), (.5, 1.05, .95), CARVED)      # mane
    for k in range(22):
        a = TAU*k/22; rr = 1.0 if k % 2 else .82
        blob((sx*(X+.02+random.random()*.14), h+.02+math.cos(a)*rr*.95, math.sin(a)*rr*.82), (.2, .3, .24), STONE if k % 3 else CARVED, 6, 3)
    blob((sx*(X+.3), h+.18, 0), (.42, .55, .5), CARVED)      # skull and brow
    blob((sx*(X+.62), h-.14, 0), (.34, .27, .34), TRIM)      # muzzle
    blob((sx*(X+.92), h+.02, 0), (.09, .1, .16), DARK, 6, 3); blob((sx*(X+.6), h-.48, 0), (.2, .18, .22), DARK, 6, 3); blob((sx*(X+.6), h-.68, 0), (.26, .13, .28), CARVED, 6, 3)
    for z in (-.22, .22): blob((sx*(X+.68), h+.36, z), (.07, .075, .09), DARK, 6, 3); blob((sx*(X+.66), h+.47, z), (.12, .07, .17), TRIM, 6, 3); blob((sx*(X+.2), h+.68, z*1.9), (.12, .17, .13), TRIM, 6, 3)
    # ledge, and on it the arms with their crown among leaves
    b = top+1.75
    box((sx*(D(b)+.55), 0), (1, 0), b, b+.2, .95, 2.3, TRIM); box((sx*(D(b)+.65), 0), (1, 0), b+.2, b+.38, 1.2, 2.7, CARVED)
    b += .38; x = D(b)+.45
    f = lambda u, v, e=0.0: P(sx*(x+e), b+v, u)
    outline = [(0, 0), (.95, .35), (1.05, 1.0), (1.05, 2.0), (-1.05, 2.0), (-1.05, 1.0), (-.95, .35)]
    for p, q in zip(outline, outline[1:]+outline[:1]):
        quad(f(0, 1.1), f(*p), f(*q), f(*q), CARVED, (sx, 0, 0)); quad(f(*p, -.5), f(*q, -.5), f(*q), f(*p), SHADE, (0, (p[1]+q[1])/2-1.1, (p[0]+q[0])/2))
    for i in range(4): box((sx*(x+.05), sx*.5), (1, 0), b+.4+i*.4, b+.6+i*.4, .1, .82, TRIM)      # the four bars
    z0 = -sx*.5
    for dz, w, v0, v1 in ((0, .14, .7, 1.85), (0, .62, 1.5, 1.65), (0, .42, 1.22, 1.36), (0, .7, .35, .7)): box((sx*(x+.07), z0+dz), (1, 0), b+v0, b+v1, .14, w, TRIM)
    for i in (-1, 0, 1): box((sx*(x+.02), i*.55), (1, 0), b+2.0, b+2.5, .24, .34, CARVED)      # crown
    box((sx*(x+.02), 0), (1, 0), b+2.0, b+2.2, .34, 1.6, TRIM); box((sx*(x+.02), 0), (1, 0), b+2.5, b+2.62, .2, 1.3, TRIM); box((sx*(x+.02), 0), (1, 0), b+2.62, b+3.0, .12, .12, TRIM); box((sx*(x+.02), 0), (1, 0), b+2.78, b+2.88, .12, .34, TRIM)
    for sd in (-1, 1):
        for k, (ang, L) in enumerate(((.35, 1.7), (.75, 2.0), (1.15, 2.1), (1.55, 1.9), (1.95, 1.5))): leaf(sx, D(b)+.12+k*.02, b+.5, sd*1.05, sd*ang, L, .65, CARVED if k % 2 else TRIM)
# where the chains go in: iron housings on the legs
for sx in (-1, 1):
    for z in (-5.0, 5.0):
        box((sx*(D(19.4)+.12), z), (1, 0), 18.7, 20.3, .3, 1.5, BRONZE); box((sx*(D(19.4)+.05), z), (1, 0), 18.45, 18.7, .5, 1.9, TRIM)

save('chainbridge', views=[((55, -30, 6), (0, 0, 13)), ((55, 0, 15), (0, 0, 15)), ((21, -8, 9), (0, 0, 17))], centre=(0, 0))

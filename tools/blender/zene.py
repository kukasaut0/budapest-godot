"""The Academy of Music's front on Liszt Ferenc tér, faced with a straightened photograph (tools/hybrid/zene_flat.py): the middle part
with its great door under the glass canopy, balconies, Liszt in his chair, six giant columns and the attic, and the two wings set back.
Sheet coordinates are (u, h): metres from the left end seen from the square, and from the ground."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import save, quad, jit
import sheets

A, B = np.array((684.9, -656.2)), np.array((723.9, -609.6))
D = (B-A)/np.linalg.norm(B-A); OUT = np.array((-D[1], D[0])); L = float(np.linalg.norm(B-A)); M = L/2
C0, C1 = M-12.9, M+12.9
TILE, FOOT, TRIM, ZINC = (1, 0, 1), (.44, .43, .40), (.76, .69, .55), (.42, .46, .50)
O, UP, DOWN, S = (OUT[0], 0, OUT[1]), (0, 1, 0), (0, -1, 0), (D[0], 0, D[1])
wing = sheets.wall(A+OUT*.45, B+OUT*.45); mid = sheets.wall(A+OUT*1.9, B+OUT*1.9)
sheet = lambda u, h: (u, h)


def pane(f, u0, u1, h0, h1, e=0., holes=()): sheets.pane('front', f, u0, u1, h0, h1, u0, u1, h0, h1, e, holes)


def side(f, u, h0, h1, e0, e1, way, col=TILE): quad(f(u, h0, e0), f(u, h0, e1), f(u, h1, e1), f(u, h1, e0), col, (D[0]*way, 0, D[1]*way))


def flat(f, u0, u1, h, e0, e1, n, col): quad(f(u0, h, e0), f(u1, h, e0), f(u1, h, e1), f(u0, h, e1), col, n)


def ledge(f, u0, u1, h0, h1, e, back=0., col=TRIM):
    """a projecting band showing its own strip of the photograph, with its underside, top and ends"""
    pane(f, u0, u1, h0, h1, e); flat(f, u0, u1, h0, back, e, DOWN, col); flat(f, u0, u1, h1, back, e, UP, col)
    side(f, u0, h0, h1, back, e, -1, col); side(f, u1, h0, h1, back, e, 1, col)


# the wings
W = 2.2
for u0, u1, cs in ((0, C0, (2.95, 7.4, 11.85, 16.3)), (C1, L, (44.45, 48.9, 53.35, 57.8))):
    holes = []
    for c in cs: holes += [(c, 1.9, (1.75, 3.5, 4.5), .45), (c, 1.8, (6.0, 8.4), .3), (c, W, (10.1, 12.7), .35), (c, W, (14.0, 16.25), .35)]
    pane(wing, u0, u1, -1, 19.0, 0, holes)
    ledge(wing, u0, u1, 19.0, 19.85, .5)
    ledge(wing, u0, u1, 9.0, 9.9, .25)
    quad(wing(u0, -2.5), wing(u1, -2.5), wing(u1, -1), wing(u0, -1), FOOT, O)
    flat(wing, u0, u1, 19.75, -2.5, 0, UP, ZINC)
side(wing, 0, -2.5, 19.75, -2.5, 0, -1); side(wing, L, -2.5, 19.75, -2.5, 0, 1)

# the middle part
holes = [(M, 7.8, (-.1, 2.3, 5.9), 1.3)]
for k, w in ((-9.9, 1.3), (9.95, 1.3)): holes += [(M+k, w, (11.3, 13.25), .3), (M+k+(.5 if k < 0 else -.5), w, (15.7, 17.35), .3), (M+k, 1.5, (6.25, 8.65), .3), (M+k*1.02, 1.8, (.05, 2.75), .4)]
for k in (-5.85, 5.85): holes += [(M+k, 1.8, (15.4, 17.65), .35), (M+k, 1.8, (10.9, 13.55), .35), (M+k, 1.8, (6.25, 8.6), .35), (M+k*1.04, 1.45, (1.45, 2.8), .25)]
holes += [(M, 5.2, (15.4, 17.7), .35)]
pane(mid, C0, C1, -1, 20.5, 0, holes)
quad(mid(C0, -2.5), mid(C1, -2.5), mid(C1, -1), mid(C0, -1), FOOT, O)
side(mid, C0, -2.5, 22.3, -3.9, 0, -1); side(mid, C1, -2.5, 22.3, -3.9, 0, 1)
ledge(mid, C0-.6, C1+.6, 20.5, 22.35, 1.0)
ledge(mid, M-5.2, M+5.2, 9.85, 11.1, 1.0)                    # the balcony under Liszt
for k in (-10.1, 10.1): ledge(mid, M+k-2.0, M+k+2.0, 9.85, 11.0, .8)

# columns: half rounds standing out, each carrying its own photograph
for k in (-11.25, -8.1, -3.95, 3.95, 8.1, 11.25):
    c = M+k
    for h0, h1, r in ((11.3, 11.9, .75), (11.9, 18.4, .56), (18.4, 19.2, .74), (19.2, 20.5, .9)):
        n = 8 if h0 < 19 else 4
        pts = [(c-r*math.cos(math.pi*i/n), .15+r*math.sin(math.pi*i/n)) for i in range(n+1)]
        for (a, ea), (b, eb) in zip(pts, pts[1:]):
            q = [(a, h0, ea), (b, h0, eb), (b, h1, eb), (a, h1, ea)]
            for t in ((0, 1, 2), (0, 2, 3)):
                sheets.V.append([mid(*q[i]) for i in t]); sheets.UV.append([(q[i][0], q[i][1]) for i in t]); sheets.K.append(sheets.NAMES.index('front'))
        for h, n_ in ((h0, DOWN), (h1, UP)):
            for (a, ea), (b, eb) in zip(pts, pts[1:]): quad(mid(c, h, 0), mid(a, h, ea), mid(b, h, eb), mid(c, h, 0), TRIM, n_)

# figures cut from the photograph and stood before the wall: Liszt, the bearing men
def cut(ring, e): sheets.poly('front', mid, ring, sheet, e)
cut([(M+x, h) for x, h in ((-1.3, 11.1), (1.3, 11.1), (1.1, 12.0), (.75, 12.5), (.5, 13.3), (.15, 13.75), (-.25, 13.7), (-.55, 13.1), (-1.0, 12.3))], 1.02)
for k in (-3.8, 3.9): cut([(M+k+x, h) for x, h in ((-.85, 7.35), (.85, 7.35), (.8, 8.8), (.45, 9.75), (-.45, 9.75), (-.8, 8.8))], .55)

# the attic, its outline cut out, with a little depth and a zinc roof behind
half = [(-11.8, 22.35), (-11.8, 24.55), (-10.9, 24.35), (-10.3, 24.75), (-9.1, 24.75), (-8.5, 24.2), (-7.9, 24.7), (-7.7, 23.65), (-5.0, 23.65), (-4.95, 25.6), (-3.4, 25.6), (-3.3, 24.3), (-1.7, 25.0), (-.85, 25.55), (-.5, 26.4)]
ring = [(M+x, h) for x, h in half]+[(M-x, h) for x, h in half[::-1]]
sheets.poly('front', mid, ring, sheet, .15)
sheets.poly('front', mid, ring, sheet, -.25)
for (a, ha), (b, hb) in zip(ring[1:], ring[2:]):
    if ha > 22.4 or hb > 22.4: quad(mid(a, ha, .15), mid(b, hb, .15), mid(b, hb, -.25), mid(a, ha, -.25), TRIM, (0, 1, 0))
quad(mid(C0, 22.35, .9), mid(C1, 22.35, .9), mid(C1, 23.5, -2.4), mid(C0, 23.5, -2.4), ZINC, (OUT[0], 1, OUT[1]))
for u, way in ((C0, -1), (C1, 1)): quad(mid(u, 22.35, -3.9), mid(u, 22.35, .9), mid(u, 23.5, -2.4), mid(u, 23.5, -3.9), ZINC, (D[0]*way, 0, D[1]*way))

# the glass canopy, a fan before the door
for i in range(16):
    a, b = math.pi*i/16, math.pi*(i+1)/16
    q = lambda t, e, up: mid(M-3.95*math.cos(t), 5.5+1.7*math.sin(t)+up, e)
    quad(q(a, .1, 0), q(b, .1, 0), q(b, 2.2, .2), q(a, 2.2, .2), (.55, .65, .68) if i % 2 else (.63, .72, .74), UP)
    quad(q(a, .1, -.04), q(b, .1, -.04), q(b, 2.2, .16), q(a, 2.2, .16), (.48, .56, .58) if i % 2 else (.56, .63, .65), DOWN)
    quad(q(a, 2.2, .15), q(b, 2.2, .15), q(b, 2.2, .45), q(a, 2.2, .45), (.12, .13, .12), O)

eye = A+D*M+OUT*48
save('zene_base', [((eye[0], eye[1], 14), (*(A+D*M), 12))], tuple(A+D*M))
sheets.save_panels('zene')

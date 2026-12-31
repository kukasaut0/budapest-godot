"""The Ministry of the Interior, built as the Pest Hungarian Commercial Bank (1918), after photographs: a pink granite
plinth, a dark ground floor, arched floors over a balcony, giant columns and a pediment on Széchenyi tér, the round
corner with its drum and dome on József Attila utca."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import jit, quad, P, box, lathe, save
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.75, .71, .62), (.54, .50, .44), (.82, .79, .70), (.57, .53, .47)
classical.FRAME = (.70, .70, .66)
from classical import *

random.seed(11)
PINK, LEAD = (.50, .33, .29), (.25, .27, .30)


def storeys(w, u, wd):
    """one bay from the pavement to the main cornice"""
    w.rect(u-wd/2, u+wd/2, .6, 1.5, GLASS, .12)
    square(w, u, 2.9, 2.6, wd, 0, hood=False)
    arched(w, u, 6.4, 2.9, wd, 0)
    arched(w, u, 11.1, 2.9, wd, 0)
    square(w, u, 14.9, 2.5, wd*.92, 0, hood=False)
    square(w, u, 18.5, 2.3, wd*.92, 0, hood=False)


def shell(w, u0, u1):
    w.rect(u0, u1, -2.5, 2.2, PINK, 0); w.slab(u0, u1, .3, .6, PINK, .15)
    w.slab(u0, u1, 2.2, 2.45, classical.WHITE, .25)
    w.rect(u0, u1, 2.45, 9.8, classical.SHADE, 0)
    for h in np.arange(2.55, 9.4, .7): w.slab(u0, u1, h, h+.6, jit(classical.BASE, .04), .05)
    w.rect(u0, u1, 9.8, 23.0, classical.STONE, 0)
    w.slab(u0, u1, 14.1, 14.45, classical.WHITE, .25)
    entablature(w, u0, u1, 21.3, 23.2)


def balcony(w, u0, u1):
    w.slab(u0, u1, 9.55, 10.15, classical.WHITE, 1.0)
    balustrade(w, u0, u1, 10.15, .6, .95)
    for u in np.arange(u0+1.2, u1-.6, 2.4): w.slab(u-.22, u+.22, 8.9, 9.55, classical.WHITE, .7)


def attic(w, u0, u1):
    w.rect(u0, u1, 23.2, 26.0, classical.STONE, -.6)
    for u in np.arange(u0+1.6, u1-1.0, 2.6): square(w, u, 23.7, 1.6, 1.1, -.6, hood=False)
    w.slab(u0, u1, 26.0, 26.4, classical.WHITE, -.3)


# the front on Széchenyi István tér, north to south
w = wall((-522.0, -205.3), (-503.1, -146.2), (-.95, .3), .35); L = w.L; n = 13; s = L/n
shell(w, 0, L)
for k in range(n): storeys(w, (k+.5)*s, 2.3 if k in (5, 6, 7) else 2.0)
balcony(w, 0, L)
attic(w, 0, 5*s); attic(w, 8*s, L)
for k in (0, 2, 3, 4, 9, 10, 11):      # flat pilasters between the upper windows
    u = (k+1)*s; w.slab(u-.32, u+.32, 14.45, 21.3, classical.WHITE, .2); w.slab(u-.45, u+.45, 20.6, 21.3, classical.WHITE, .34)
# the middle: four giant columns, the pediment with its group and two figures, a rounded metal roof behind
u0, u1 = 5*s, 8*s; c = L/2
for k in range(4):
    u = u0+k*s; column(w, u, 14.45, 21.4, .55, 1.0)
entablature(w, u0-.9, u1+.9, 21.35, 23.3, .7)
top, e = 27.3, 1.45
quad(w(u0-.9, 23.3, e), w(u1+.9, 23.3, e), w(c, top, e), w(c, top, e), classical.STONE, O(w))
for a, b in ((u0-1.3, c), (u1+1.3, c)):
    ha, hb = 23.3, top
    quad(w(a, ha, e+.5), w(b, hb, e+.5), w(b, hb+.45, e+.5), w(a, ha+.45, e+.5), classical.WHITE, O(w))
    quad(w(a, ha+.45, e+.5), w(b, hb+.45, e+.5), w(b, hb+.45, -.3), w(a, ha+.45, -.3), classical.WHITE, (0, 1, 0))
statue(xz(w, c, e+.3), 23.35, 1.35)
for i, du in enumerate((1.3, 2.5, 3.7, 4.9, 6.0)):
    for sg in (-1, 1): statue(xz(w, c+sg*du, e+.2), 23.35, max(1.2-.19*i, .35))
for u in (u0-1.6, u1+1.6): box(xz(w, u, .4), w.d, 23.2, 25.0, 1.2, 1.2, classical.WHITE); statue(xz(w, u, .4), 25.0, 1.5)
for i in range(10):
    a0, a1 = math.pi/2*i/10, math.pi/2*(i+1)/10
    at = lambda t: (26.0+4.2*math.sin(t), -6.0+4.8*math.cos(t))
    (h0, e0), (h1, e1) = at(a0), at(a1)
    quad(w(u0-1, h0, e0), w(u1+1, h0, e0), w(u1+1, h1, e1), w(u0-1, h1, e1), jit(LEAD, .05), (w.o[0], 1, w.o[1]))
    for u, sg in ((u0-1, -1), (u1+1, 1)): quad(w(u, 23.0, e0), w(u, 23.0, e1), w(u, h1, e1), w(u, h0, e0), LEAD, (sg*w.d[0], 0, sg*w.d[1]))
w.rect(u0-1, u1+1, 23.2, 26.0, classical.SHADE, -1.2)
balustrade(w, u0+1, u1-1, 30.2, -6.0, .8)

# the front on József Attila utca
w = wall((-489.4, -139.0), (-404.6, -152.1), (.15, .99), .35); L = w.L; n = 17; s = L/n
shell(w, 0, L)
for k in range(n): storeys(w, (k+.5)*s, 2.0)
balcony(w, 0, L); attic(w, 0, L)
for k in range(1, n, 2):
    u = k*s; w.slab(u-.32, u+.32, 14.45, 21.3, classical.WHITE, .2); w.slab(u-.45, u+.45, 20.6, 21.3, classical.WHITE, .34)
w.slab(s*8.5-1.6, s*8.5+1.6, 0, 6.0, PINK, .2); arch(w, s*8.5, 0, 4.0, 1.2, DOOR, .24)

# the round corner
pts = [(-503.1, -146.2), (-501.1, -142.4), (-498.6, -139.8), (-496.7, -138.8), (-493.4, -138.4), (-489.4, -139.0)]
centre = np.array((-494.3, -147.6))
walls = []
for a, b in zip(pts, pts[1:]):
    w = wall(a, b, (np.array(a)+b)/2-centre, .35); walls.append(w)
    shell(w, -.12, w.L+.12); balcony(w, -.2, w.L+.2); attic(w, -.1, w.L+.1)
for w, u, wd in ((walls[0], walls[0].L/2, 1.9), (walls[2], walls[2].L, 1.7), (walls[4], walls[4].L/2, 1.9)): storeys(w, u, wd)
for w, u in ((walls[1], walls[1].L*.5), (walls[3], walls[3].L*.6)): column(w, u, 10.2, 21.4, .55, .9)
# drum, sculpture and dome
d = np.array((-.55, .83)); dc = tuple(centre+d*3.2)
lathe(dc, [(5.0, 23.0), (5.0, 26.6), (5.35, 26.6), (5.35, 27.0), (4.6, 27.0), (4.6, 30.2), (5.1, 30.4), (5.1, 30.8), (4.6, 30.8)], 32, classical.WHITE)
for i in range(12):
    t = math.tau*(i+.5)/12; o = np.array((math.cos(t), math.sin(t))); q = np.array(dc)+o*4.66; dd = np.array((-o[1], o[0]))
    ww = wall(q-dd*.55, q+dd*.55, o, 0); arched(ww, ww.L/2, 27.6, 2.0, .9)
lathe(dc, [(4.6*math.cos(t), 30.8+4.4*math.sin(t)) for t in np.linspace(0, 1.45, 10)], 32, LEAD)
lathe(dc, [(.7, 35.1), (.7, 35.9), (.3, 36.3), (.1, 36.5), (.08, 38.0), (0, 38.2)], 10, LEAD)
face = np.array(dc)+d*5.3
box(tuple(face), (-d[1], d[0]), 23.2, 25.4, 4.2, 1.2, classical.WHITE)
statue(tuple(face+d*.2), 25.4, 1.6)
for sg in (-1, 1): statue(tuple(face+np.array((-d[1], d[0]))*sg*1.5+d*.3), 25.4, 1.15)

save('ministry', [((-590, -110, 30), (-500, -170, 13)), ((-525, -100, 22), (-488, -148, 20)), ((-440, -60, 30), (-455, -145, 12))], (-465, -160))

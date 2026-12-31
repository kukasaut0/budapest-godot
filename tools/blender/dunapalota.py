"""The Duna Palota on the corner of Zrínyi utca and Nádor utca, after photographs: the yellow palace of the old
casino, rusticated arches below, tall windows with pediments above, and the rounded corner with its balcony,
giants and little dome."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import save, quad, box, lathe
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.87, .73, .46), (.70, .58, .36), (.90, .83, .66), (.78, .67, .45)
classical.FRAME, classical.DOOR = (.30, .20, .12), (.22, .13, .08)
from classical import *

YEL, TRIM, SHADEC = classical.STONE, classical.WHITE, classical.SHADE
ROOF, IRON = (.33, .36, .38), (.14, .14, .13)
A, B = np.array((-461.7, -304.6)), np.array((-431.7, -309.2))
C, Dd = np.array((-427.4, -306.0)), np.array((-424.1, -281.6))
TOP = 17.0


def bay(w, u, wd, door=False):
    """one bay from the pavement to the eaves"""
    if door: arched(w, u, -.1, 5.0, 2.4, .12); w.rect(u-1.1, u+1.1, -.1, 3.7, classical.DOOR, .2)
    else: arched(w, u, 1.0, 3.9, min(wd*.55, 2.2), .12)
    w.slab(u-.2, u+.2, 5.0, 5.6, TRIM, .42)
    arched(w, u, 7.2, 3.9, 1.6, .05)
    w.slab(u-1.15, u+1.15, 11.35, 11.55, TRIM, .4)
    for s in (-1, 1): quad(w(u+s*1.2, 11.55, .38), w(u, 12.1, .38), w(u, 11.9, .38), w(u+s*.9, 11.55, .38), TRIM, O(w))
    square(w, u, 12.8, 2.5, 1.4, .05)


def front(w, L, bays, door):
    w.rect(0, L, -2.5, TOP, YEL, 0.0)
    rusticated(w, 0, L, 6.0, .02)
    w.slab(0, L, 6.0, 6.6, TRIM, .4)
    bw = L/bays
    for k in range(bays): bay(w, bw*(k+.5), bw, k == door)
    for k in range(bays+1):
        u = min(max(bw*k, .32), L-.32)
        w.slab(u-.26, u+.26, 6.6, 15.8, TRIM, .14); w.slab(u-.38, u+.38, 6.6, 7.3, TRIM, .24); w.slab(u-.38, u+.38, 15.3, 15.8, TRIM, .24)
    entablature(w, 0, L, 15.8, TOP, -.2)
    balustrade(w, 0, L, TOP, .2, 1.0)
    for k in range(bays+1): u = min(max(bw*k, .4), L-.4); pier(w, u, TOP, .2, 1.15); urn(xz(w, u, .25), TOP+1.15, .8)


n1 = wall(A, B, (-.15, -1), .5); front(n1, float(np.linalg.norm(B-A)), 7, 3)
n2 = wall(C, Dd, (1, -.13), .5); front(n2, float(np.linalg.norm(Dd-C)), 6, -1)

# the rounded corner
def normal(a, b): d = (b-a)/np.linalg.norm(b-a); return np.array((d[1], -d[0]))
a, b = np.array(n1(float(np.linalg.norm(B-A)), 0)), np.array(n2(0, 0))
a, b = a[[0, 2]], b[[0, 2]]
mid = (a+b)/2; out = normal(a, b); out = out if out @ (1, -1) > 0 else -out
ctrl = mid+out*4.2
PTS = [a*(1-t)**2+ctrl*2*t*(1-t)+b*t**2 for t in np.linspace(0, 1, 7)]
segs = []
for p, q in zip(PTS, PTS[1:]):
    o = normal(p, q); o = o if o @ out > 0 else -o
    segs.append((Wall(p, q, o), float(np.linalg.norm(q-p))))
for k, (w, L) in enumerate(segs):
    w.rect(0, L, -2.5, TOP, YEL, 0.0); rusticated(w, 0, L, 6.0, .02); w.slab(0, L, 6.0, 6.6, TRIM, .4)
    if k % 2 == 1 or k == 2:
        pass
    if k in (1, 4): arched(w, L/2, 1.0, 3.9, min(L*.7, 1.6), .12); arched(w, L/2, 7.3, 3.8, min(L*.62, 1.4), .05); square(w, L/2, 12.8, 2.5, min(L*.6, 1.2), .05)
    entablature(w, 0, L, 15.8, TOP, -.2); balustrade(w, 0, L, TOP, .2, 1.0)
    w.slab(0, L, 6.6, 6.85, TRIM, 1.25); w.slab(0, L, 6.3, 6.6, SHADEC, .9)                  # the balcony
    w.slab(0, L, 7.75, 7.87, IRON, 1.22)
    for u in np.arange(.15, L, .28): box(xz(w, u, 1.18), w.d, 6.85, 7.78, .07, .07, IRON)
# the middle of the corner: door below, the tall window between columns above, and two giants over it
w, L = segs[2]; w2, L2 = segs[3]
p, q = PTS[2], PTS[4]; o = normal(p, q); o = o if o @ out > 0 else -o
m = Wall(p+o*.35, q+o*.35, o); M = float(np.linalg.norm(q-p))/2
arched(m, M, -.1, 5.2, 2.4, .1); m.rect(M-1.1, M+1.1, -.1, 3.8, classical.DOOR, .18)
arched(m, M, 7.0, 4.8, 2.1, .05)
for s in (-1, 1):
    column(m, M+s*1.75, 7.0, 11.9, .27, .5)
    statue(xz(m, M+s*1.55, .75), 12.55, 1.15); statue(xz(m, M+s*2.05, .6), 12.5, 1.0)
m.slab(M-2.6, M+2.6, 11.9, 12.55, TRIM, .85)
square(m, M, 12.8, 2.5, 1.5, .05)
for s in (-1, 1):                                                              # the consoles under the balcony
    for du in (1.5, 2.1): m.slab(M+s*du-.18, M+s*du+.18, 5.1, 6.3, TRIM, .85); m.slab(M+s*du-.14, M+s*du+.14, 4.4, 5.1, TRIM, .45)
# the dome on the corner
c = tuple(mid-out*.6); R = float(np.linalg.norm(b-a))/2+.5
lathe(c, [(R*.82, TOP), (R*.82, TOP+2.3), (R*.95, TOP+2.45), (R*.95, TOP+2.8)], 16, YEL)
for i in range(8):
    t = 2*math.pi*i/8; o = np.array((math.cos(t), math.sin(t))); d = np.array((-o[1], o[0])); e = np.array(c)+o*R*.83
    wi = Wall(e-d*.6, e+d*.6, o); arched(wi, .6, TOP+.5, 1.6, .7, .04)
lathe(c, [(R*.86, TOP+2.8), (R*.83, TOP+3.8), (R*.68, TOP+4.9), (R*.44, TOP+5.7), (R*.2, TOP+6.1), (.45, TOP+6.2)], 16, ROOF, jitter=.04)
lathe(c, [(.5, TOP+6.2), (.5, TOP+7.0), (.7, TOP+7.15), (.3, TOP+7.6), (.08, TOP+7.9), (.06, TOP+9.0), (0, TOP+9.1)], 10, TRIM)
# the ends against the neighbours
for wl, u, s in ((n1, 0, -1), (n2, float(np.linalg.norm(Dd-C)), 1)):
    quad(wl(u, -2.5, -.7), wl(u, -2.5), wl(u, TOP), wl(u, TOP, -.7), YEL, (wl.d[0]*s, 0, wl.d[1]*s))

E = mid+out*30
save('dunapalota', [((*E, 10), (*mid, 10)), ((*(mid+np.array((-24., -20.))), 8), (*(mid+np.array((-10., 0))), 9)), ((*(mid+out*17), 3), (*mid, 11))], tuple(mid))

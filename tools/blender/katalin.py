"""St Catherine's church in the Taban, after photographs: the yellow baroque front with its niches and scrolled gable,
the tower on the left with the copper onion spire, the long sides and the red roof over the round apse."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import save, quad, box, lathe, tri, P
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.91, .84, .58), (.76, .69, .47), (.93, .90, .80), (.66, .60, .45)
classical.FRAME, classical.DOOR = (.86, .84, .78), (.20, .11, .06)
from classical import *

PLASTER, TRIM, ROUGH = classical.STONE, classical.WHITE, classical.BASE
ROOF, COPPER, COPPERD, GILT, FIG = (.62, .27, .16), (.30, .52, .43), (.21, .40, .33), (.83, .66, .28), (.80, .77, .68)
EAVE, RIDGE = 13.5, 21.0
F0, F1 = np.array((-830.0, 605.1)), np.array((-816.2, 590.8))          # the front, its left and right ends
W = float(np.linalg.norm(F1-F0)); D = (F1-F0)/W
OUT = np.array((-D[1], D[0]))
if np.dot(OUT, (1, 1)) < 0: OUT = -OUT
SIDE = 6.8                                                             # the tower's width


def cross(p, h, s=1.0, col=GILT):
    box(p, D, h, h+1.7*s, .16*s, .16*s, col); box(p, D, h+1.05*s, h+1.22*s, .9*s, .16*s, col)


def pilaster(w, u, h0, h1, e=0.0, wd=.8):
    w.slab(u-wd/2, u+wd/2, h0, h1, PLASTER, e+.2); w.slab(u-wd/2-.12, u+wd/2+.12, h0, h0+.5, TRIM, e+.26)
    w.slab(u-wd/2-.15, u+wd/2+.15, h1-.55, h1, TRIM, e+.3)


def cornice(w, u0, u1, h, e=0.0):
    w.slab(u0, u1, h, h+.3, TRIM, e+.22); w.slab(u0, u1, h+.3, h+.7, PLASTER, e+.45); w.slab(u0, u1, h+.7, h+.85, COPPERD, e+.5)


def niche(w, u, sill, e=0.0):
    arch(w, u, sill, sill+1.7, .6, classical.SHADE, e+.04); archivolt(w, u, sill+1.7, .6, .18, e+.14)
    for s in (-1, 1): w.slab(u+s*.6, u+s*.82, sill, sill+1.7, TRIM, e+.12)
    w.slab(u-.9, u+.9, sill-.25, sill, TRIM, e+.35)
    statue(xz(w, u, e+.3), sill, .85, FIG)
    a, b, c = w(u-1.0, sill+2.55, e+.3), w(u+1.0, sill+2.55, e+.3), w(u, sill+3.15, e+.3)
    quad(a, b, c, c, TRIM, O(w))


# the body round the footprint, without the front
RING = [(-830.0, 605.1), (-834.6, 600.3), (-831.0, 596.6), (-850.3, 578.3), (-855.9, 570.8), (-856.2, 569.1),
        (-856.0, 567.4), (-855.3, 565.5), (-854.0, 563.9), (-852.2, 562.7), (-850.7, 562.2), (-848.7, 562.0),
        (-847.0, 562.4), (-845.5, 563.8), (-839.7, 567.9), (-830.0, 577.2), (-822.2, 584.7), (-816.2, 590.8)]
ring = [np.array(p) for p in RING]
AXR, AXC = (F0+F1)/2, np.array((-846.0, 572.0))                        # the roof's ridge, front to apse
ax = AXR-AXC; LEN = float(np.linalg.norm(ax)); ax /= LEN
for a, b in zip(ring, ring[1:]):
    d = b-a; n = np.array((d[1], -d[0])); n /= np.linalg.norm(n)
    m = (a+b)/2; foot = AXC+ax*float(np.clip(np.dot(m-AXC, ax), 0, LEN))
    if np.dot(n, m-foot) < 0: n = -n
    w = wall(a, b, n, .1); L = w.L
    w.rect(-.1, L+.1, -2.5, EAVE, PLASTER); w.slab(-.1, L+.1, -2.5, 1.3, ROUGH, .12)
    cornice(w, -.05, L+.05, EAVE-.85)
    if L > 3.5:
        k = max(1, int(L/5.5)); step = L/k
        for i in range(k):
            u = (i+.5)*step
            arched(w, u, 2.2, 2.4, 1.3); arched(w, u, 7.0, 3.6, 1.6)
        for i in range(k+1): pilaster(w, min(max(i*step, .4), L-.4), 1.3, EAVE-.85, 0, .65)
    # the roof over this piece
    fa = AXC+ax*float(np.clip(np.dot(a-AXC, ax), 0, LEN)); fb = AXC+ax*float(np.clip(np.dot(b-AXC, ax), 0, LEN))
    ea, eb = [q+.6*(q-f)/np.linalg.norm(q-f) for q, f in ((a, fa), (b, fb))]   # shared by neighbours
    pa, pb = P(ea[0], EAVE, ea[1]), P(eb[0], EAVE, eb[1])
    ra, rb = P(fa[0], RIDGE, fa[1]), P(fb[0], RIDGE, fb[1])
    up = (n[0], 1.0, n[1])
    quad(pa, pb, rb, rb, ROOF, up); quad(pa, rb, ra, ra, ROOF, up)

# the front
w = wall(F0, F1, OUT, .2)
w.rect(-.2, W+.2, -2.5, EAVE, PLASTER); w.slab(-.2, W+.2, -2.5, 1.3, ROUGH, .15)
for u in (.5, SIDE-.4, SIDE+3.9, W-4.2, W-.5): pilaster(w, u, 1.3, EAVE-.85)
cornice(w, -.1, W+.1, EAVE-.85)
# three windows and two niches, the door and a low window, the crucifix between them
m = SIDE+(W-SIDE)/2                                                    # the middle of the gabled part
arched(w, SIDE/2, 6.3, 3.6, 1.5); arched(w, SIDE/2, 2.0, 1.1, 1.3)
arched(w, m+.0, 6.3, 3.6, 1.4)
niche(w, m-3.3, 6.5); niche(w, m+3.3, 6.5)
arch(w, m+1.6, 0, 2.7, .95, classical.DOOR, .06); archivolt(w, m+1.6, 2.7, .95, .28, .18)
p = xz(w, m-2.0, .5)
box(p, D, 0, 1.6, 1.0, .7, TRIM); box(p, D, 1.6, 4.4, .16, .16, FIG); box(p, D, 3.5, 3.7, 1.3, .16, FIG)
statue(xz(w, m-2.0, .65), 1.9, .75, FIG)

# the scrolled gable
top, half = EAVE+5.2, 2.8
w.rect(m-half, m+half, EAVE, top, PLASTER)
for u in (m-half+.35, m-1.2, m+1.2, m+half-.35): pilaster(w, u, EAVE+.1, top-.6, 0, .5)
cornice(w, m-half-.2, m+half+.2, top-.6)
niche(w, m, EAVE+1.0, .1)
right, lft = W-m, m-(SIDE+.1)
for s, reach in ((-1, lft), (1, right)):
    pts = [(m+s*(half+(reach-half)*k/10), EAVE+.5+3.6*(1-k/10)**2.0+.3*math.sin(math.pi*k/10)) for k in range(11)]
    for (u0, h0), (u1, h1) in zip(pts, pts[1:]):
        quad(w(u0, EAVE, 0), w(u1, EAVE, 0), w(u1, h1, 0), w(u0, h0, 0), PLASTER, O(w))
        quad(w(u0, h0, .35), w(u1, h1, .35), w(u1, h1+.3, .35), w(u0, h0+.3, .35), TRIM, O(w))
        quad(w(u0, h0+.3, .35), w(u1, h1+.3, .35), w(u1, h1+.3, -.3), w(u0, h0+.3, -.3), TRIM, (0, 1, 0))
    for u, h in (pts[0], pts[-2]):                                     # the volutes' curls
        for k in range(12):
            a0, a1 = math.tau*k/12, math.tau*(k+1)/12
            q = lambda r, t: w(u+r*math.cos(t), h-.25+r*math.sin(t), .42)
            quad(q(.3, a0), q(.3, a1), q(.55, a1), q(.55, a0), TRIM, O(w))
peak = top+1.7
for k in range(10):                                                    # the curved pediment
    u0, u1 = -half+2*half*k/10, -half+2*half*(k+1)/10
    h0, h1 = [top+(peak-top)*math.cos(u/half*math.pi/2) for u in (u0, u1)]
    quad(w(m+u0, top, .25), w(m+u1, top, .25), w(m+u1, h1, .25), w(m+u0, h0, .25), PLASTER, O(w))
    quad(w(m+u0, h0, .55), w(m+u1, h1, .55), w(m+u1, h1+.3, .55), w(m+u0, h0+.3, .55), TRIM, O(w))
    quad(w(m+u0, h0+.3, .55), w(m+u1, h1+.3, .55), w(m+u1, h1+.3, -.2), w(m+u0, h0+.3, -.2), COPPERD, (0, 1, 0))
cross(xz(w, m, .1), peak+.3, 1.0, FIG)
# the roof's end behind the gable
a, b = F0+D*SIDE, F1
r = AXR
quad(P(a[0], EAVE, a[1]), P(b[0], EAVE, b[1]), P(r[0], RIDGE, r[1]), P(r[0], RIDGE, r[1]), ROOF, (OUT[0], .5, OUT[1]))

# the left slope beside the tower
a, q = F0+D*SIDE, np.array((-831.0, 596.6))
fq = AXC+ax*float(np.clip(np.dot(q-AXC, ax), 0, LEN))
q = q+.6*(q-fq)/np.linalg.norm(q-fq)
quad(P(a[0], EAVE, a[1]), P(q[0], EAVE, q[1]), P(fq[0], RIDGE, fq[1]), P(r[0], RIDGE, r[1]), ROOF, (-D[0], .8, -D[1]))

# the tower over the left end of the front
C = F0+D*(SIDE/2)-OUT*(SIDE/2-.1)


def stage(h0, h1, hf, faces):
    box(C, D, h0, h1, hf*2, hf*2, PLASTER)
    for o_, d_ in ((OUT, D), (-OUT, D), (D, OUT), (-D, OUT)):
        a = C+o_*hf-d_*hf; b = C+o_*hf+d_*hf
        s = wall(a, b, o_, .02)
        faces(s, hf)
        for u in (.4, hf*2-.4): pilaster(s, u, h0, h1-.6, 0, .6)
        cornice(s, -.25, hf*2+.25, h1-.7)


def second(s, hf):
    square(s, hf, 15.6, 2.8, 1.4, 0, hood=True)


def third(s, hf):
    arched(s, hf, 22.6, 3.0, 1.4)
    for k in range(-3, 4): s.slab(hf+k*.25-.06, hf+k*.25+.06, 21.6, 22.4, TRIM, .2)
    s.slab(hf-1.0, hf+1.0, 22.4, 22.55, TRIM, .3)
    for r, col, e in ((.95, TRIM, .2), (.78, (.95, .95, .92), .24)):  # the clock
        for k in range(16):
            a0, a1 = math.tau*k/16, math.tau*(k+1)/16
            tri_o = [s(hf+r*math.cos(t), 27.6+r*math.sin(t), e) for t in (a0, a1)]
            quad(s(hf, 27.6, e), tri_o[0], tri_o[1], tri_o[1], col, O(s))
    s.rect(hf-.04, hf+.04, 27.6, 28.2, (.08, .08, .08), .28); s.rect(hf, hf+.45, 27.56, 27.64, (.08, .08, .08), .28)


stage(EAVE, 20.8, SIDE/2-.15, second)
stage(20.8, 29.2, SIDE/2-.5, third)
c = tuple(C)
lathe(c, [(3.0, 29.2), (2.1, 30.2), (2.0, 30.8), (2.75, 31.7), (2.8, 32.5), (2.2, 33.5), (1.35, 34.2), (1.25, 34.6)], 12, COPPER)
lathe(c, [(1.25, 34.6), (1.25, 37.2)], 8, COPPERD)
for k in range(8):
    t = math.tau*(k+.5)/8; q = C+np.array((math.cos(t), math.sin(t)))*1.18
    box(q, D, 35.0, 36.7, .3, .3, (.08, .09, .08))
lathe(c, [(1.6, 37.2), (1.5, 37.6), (.9, 38.6), (.75, 39.2), (.35, 41.5), (.12, 44.0), (.08, 44.6)], 8, COPPER)
lathe(c, [(0, 44.4), (.38, 44.8), (0, 45.2)], 10, GILT)
cross(c, 45.1, .9)

mid = (AXR+AXC)/2
front = (AXR[0]+OUT[0]*55, AXR[1]+OUT[1]*55)
save('katalin', [((front[0], front[1], 14), (AXR[0], AXR[1], 18)), ((-785, 640, 35), (-832, 590, 18)),
                 ((-900, 615, 45), (-840, 580, 14))], centre=tuple(mid))

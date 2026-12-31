"""The parish church of Terézváros on Nagymező and Király utca (way 25215160): the yellow baroque front with its pilasters,
stone portal and balustraded attic, the tower with its iron gallery, clocks and copper helm, the long sides with their
ochre frames and stuccoed windows, the tiled roof."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import classical
classical.STONE = (.93, .74, .30); classical.SHADE = (.78, .60, .26); classical.WHITE = (.94, .83, .50)
classical.FRAME = (.55, .55, .50); classical.BASE = (.62, .59, .52)
from classical import GLASS, DOOR, O, xz, arch, archivolt, arched, column, statue, urn, balustrade, pier
from stone import P, quad, box, lathe, jit, Wall, save, TAU

WALL, TRIM, OCHRE, PALE = (.93, .74, .30), (.95, .82, .45), (.80, .57, .18), (.93, .80, .45)
STUC, PORTAL, PLINTH = (.80, .76, .64), (.66, .60, .48), (.62, .59, .52)
TILE, COPPER, DARK, IRON, GOLD = (.50, .27, .19), (.20, .27, .25), (.15, .17, .18), (.08, .08, .09), (.82, .65, .25)
GREEN = (.27, .36, .28)

F0 = np.array((552.7, -517.4)); E = np.array((.663, .749)); D = np.array((.749, -.663))
def at(u, s): return F0+E*u+D*s
def p(u, s, h): q = at(u, s); return P(q[0], h, q[1])
def v3(d, up=0): return (d[0], up, d[1])
W, M, EAVE = 21.4, 10.7, 15.6


def stucco(w, u, h, wd, e):
    """a cartouche: a shield with scrolls"""
    q = xz(w, u, e)
    for k, (du, dh, r) in enumerate(((0, 0, .42), (-.55, .18, .27), (.55, .18, .27), (-.3, -.42, .22), (.3, -.42, .22), (0, .5, .25), (0, -.75, .17))):
        a, b = u+du*wd, h+dh*wd; n = 8
        for i in range(n):
            t0, t1 = TAU*i/n, TAU*(i+1)/n
            c = w(a, b, e+.14+.01*k); q0 = w(a+r*wd*math.cos(t0), b+r*wd*math.sin(t0), e); q1 = w(a+r*wd*math.cos(t1), b+r*wd*math.sin(t1), e)
            quad(c, q0, q1, c, jit(STUC, .05), O(w))


def cornice(w, u0, u1, h, e=0.0):
    w.slab(u0, u1, h, h+.3, TRIM, e+.2); w.slab(u0, u1, h+.3, h+.55, WALL, e+.45); w.slab(u0, u1, h+.55, h+.75, TRIM, e+.7)


def capital(w, u, h, e):
    w.slab(u-.55, u+.55, h-.75, h-.45, GREEN, e+.14); w.slab(u-.65, u+.65, h-.45, h-.1, GREEN, e+.22); w.slab(u-.75, u+.75, h-.1, h+.08, TRIM, e+.3)


def pilaster(w, u, h0, h1, wd=.9, e=.2):
    w.slab(u-wd/2, u+wd/2, h0, h1-.7, TRIM, e); w.slab(u-wd/2-.15, u+wd/2+.15, h0, h0+.45, PLINTH, e+.15)
    capital(w, u, h1, e)


# --- the front -----------------------------------------------------------------------------------
front = Wall(at(0, 0), at(W, 0), -D)
front.rect(0, W, 0, EAVE+.8, WALL, .05)
front.slab(0, W, 0, 1.5, PLINTH, .3)
for u in (.6, 2.0, 5.6, 7.0, W-7.0, W-5.6, W-2.0, W-.6):
    pilaster(front, u, 1.5, 6.6, .95, .35); pilaster(front, u, 7.4, EAVE-.1, .85, .3)
cornice(front, 0, W, 6.6, .05); cornice(front, 0, W, EAVE, .05)
front.slab(M-3.4, M+3.4, 6.6, 7.35, WALL, .5)
# side bays: a tablet below, a niche frame and a sunk panel above
for u in (3.8, W-3.8):
    front.slab(u-1.0, u+1.0, 3.0, 5.0, PORTAL, .2); front.slab(u-.75, u+.75, 3.25, 4.75, STUC, .28)
    arch(front, u, 8.4, 11.6, .95, TRIM, .12); arch(front, u, 8.6, 11.6, .72, OCHRE, .16)
    stucco(front, u, 12.9, .9, .2)
# the portal: columns, broken pediment, arched door
arch(front, M, 0, 4.1, 2.0, PORTAL, .2); arch(front, M, 0, 4.0, 1.5, DOOR, .26); archivolt(front, M, 4.0, 1.5, .4, .42, PORTAL)
front.slab(M-.05, M+.05, 0, 4.0, IRON, .32); front.slab(M-1.5, M+1.5, 3.9, 4.1, PORTAL, .36)
for k in (-1, 1):
    front.slab(M+k*2.75-.6, M+k*2.75+.6, 0, 1.4, PLINTH, 1.0)
    column(front, M+k*2.75, 1.4, 5.4, .3, .85, PORTAL)
    front.slab(M+k*2.75-.7, M+k*2.75+.7, 5.4, 6.0, PORTAL, 1.25)
    quad(front(M+k*3.5, 6.0, 1.1), front(M+k*1.3, 7.1, 1.1), front(M+k*1.3, 7.55, 1.1), front(M+k*3.5, 6.45, 1.1), PORTAL, O(front))
    urn(xz(front, M+k*3.2, .9), 6.45, .8)
stucco(front, M, 6.1, 1.3, .55)
# the great window with its crown
arched(front, M, 8.2, 5.2, 2.2, .1)
for h in np.arange(9.0, 12.2, .75): front.slab(M-1.1, M+1.1, h, h+.06, classical.FRAME, .2)
for k in (-1, 1): quad(front(M+k*1.9, 13.6, .55), front(M+k*.55, 14.3, .55), front(M+k*.55, 14.65, .55), front(M+k*1.9, 13.95, .55), STUC, O(front))
stucco(front, M, 14.2, 1.1, .4)
# the attic: balustrades at the sides, the pedestal of the tower between them
balustrade(front, .2, M-4.6, EAVE+.75, .1, 1.3); balustrade(front, M+4.6, W-.2, EAVE+.75, .1, 1.3)
for u in (.4, M-4.6, M+4.6, W-.4): pier(front, u, EAVE+.75, .1, 1.6); urn(xz(front, u, .15), EAVE+2.35, .7)
att = Wall(at(M-4.4, .25), at(M+4.4, .25), -D); A = 4.4
att.rect(0, 2*A, EAVE+.7, 19.6, WALL, .05)
for u in (.45, 2.3, 2*A-2.3, 2*A-.45): pilaster(att, u, EAVE+.75, 19.4, .7, .25)
cornice(att, 0, 2*A, 19.3, 0)

# --- the tower -----------------------------------------------------------------------------------
TS = 4.0
NORM = (-D, E, D, -E)
def square(half): return [at(M-half, TS-half), at(M+half, TS-half), at(M+half, TS+half), at(M-half, TS+half)]
def faces(half):
    K = square(half)
    return [Wall(K[i], K[(i+1) % 4], NORM[i]) for i in range(4)]
TW = 3.5
for i, w in enumerate(faces(TW)):
    L = 2*TW; c = L/2
    w.rect(0, L, 15.0, 24.6, WALL)
    for u in (.4, 1.5, L-1.5, L-.4): pilaster(w, u, 19.9, 24.3, .6, .18)
    cornice(w, -.1, L+.1, 24.2, 0)
    if i == 0:                                                      # the saint in the niche
        arch(w, c, 17.2, 20.4, .95, TRIM, .2); arch(w, c, 17.4, 20.4, .72, OCHRE, .24); statue(xz(w, c, .55), 17.4, 1.35, STUC)
        stucco(w, c, 22.1, 1.0, .1)
        for k in (-1, 1): quad(w(c+k*3.4, 19.9, .3), w(c+k*1.3, 19.9, .3), w(c+k*1.3, 22.3, .3), w(c+k*2.3, 20.6, .3), TRIM, O(w))
    else:
        arched(w, c, 20.0, 2.6, 1.0, .05)
for i, w in enumerate(faces(TW-.35)):                               # the belfry
    L = 2*(TW-.35); c = L/2
    w.rect(0, L, 24.6, 34.6, WALL)
    for u in (.35, 1.35, L-1.35, L-.35): pilaster(w, u, 25.2, 33.6, .55, .15)
    arch(w, c, 26.0, 29.0, 1.05, TRIM, .1); arch(w, c, 26.2, 29.0, .82, DARK, .14)
    for h in np.arange(26.5, 29.2, .45): w.slab(c-.8, c+.8, h, h+.13, COPPER, .2)
    w.slab(c-1.3, c+1.3, 30.1, 30.3, TRIM, .25)
    for r, col, e in ((1.15, TRIM, .2), (.95, IRON, .24), (.82, (.90, .88, .80), .27)):
        for j in range(20):
            a, b = TAU*j/20, TAU*(j+1)/20; m = w(c, 32.0, e)
            quad(m, w(c+r*math.cos(a), 32.0+r*math.sin(a), e), w(c+r*math.cos(b), 32.0+r*math.sin(b), e), w(c+r*math.cos(b), 32.0+r*math.sin(b), e), col, O(w))
    w.slab(c-.05, c+.05, 32.0, 32.65, IRON, .3); w.slab(c-.04, c+.45, 31.96, 32.04, IRON, .3)
    archivolt(w, c, 32.0, 1.2, .25, .35, TRIM)
    cornice(w, -.1, L+.1, 33.5, 0)
# the iron gallery
for w in faces(TW+.55):
    L = 2*(TW+.55)
    w.slab(-.1, L+.1, 24.75, 25.05, PORTAL, 0)
    w.slab(0, L, 26.15, 26.25, IRON, 0); w.slab(0, L, 25.45, 25.52, IRON, -.02)
    for u in np.arange(.1, L, .32): w.slab(u-.025, u+.025, 25.05, 26.2, IRON, -.01)
    for u in (0, L/2, L): lathe(xz(w, u, 0), [(.09, 25.0), (.07, 26.4), (.14, 26.55), (0, 26.75)], 6, IRON)
K = square(TW+.6)
quad(*(P(q[0], 25.0, q[1]) for q in K), PORTAL, (0, 1, 0))
T = tuple(at(M, TS))
def turn(r): return r*math.sqrt(2)                                  # a lathe of four sides as wide as a square of half r
a0 = math.atan2(D[1], D[0])+math.pi/4
lathe(T, [(turn(3.35), 34.6), (turn(3.3), 35.2), (turn(2.9), 36.0), (turn(2.05), 37.4), (turn(1.55), 39.0), (turn(1.45), 40.2), (turn(1.7), 40.6)], 4, COPPER, a0, a0+TAU)
lathe(T, [(1.7, 40.6), (1.4, 40.9), (1.4, 43.6), (1.75, 43.9), (1.6, 44.3), (.95, 45.4), (.75, 46.2)], 8, COPPER, math.pi/8, TAU+math.pi/8)
for i in range(8):                                                  # the lantern's openings
    t = TAU*i/8+a0; o = np.array((math.cos(t), math.sin(t))); d = np.array((-o[1], o[0])); c = np.array(T)+o*1.36
    w = Wall(c-d*.4, c+d*.4, o); arch(w, .4, 41.3, 42.9, .3, DARK, .04)
lathe(T, [(.75, 46.2), (.45, 50.0), (.08, 54.8)], 8, COPPER, math.pi/8, TAU+math.pi/8)
lathe(T, [(.1, 54.7), (.45, 55.2), (.45, 55.45), (.08, 55.9)], 10, GOLD)
box(T, E, 55.8, 57.9, .13, .13, GOLD); box(T, E, 57.0, 57.14, 1.0, .13, GOLD)

# --- the long sides ------------------------------------------------------------------------------
PTS = [(0, 0), (0, 15.6), (-1.9, 15.6), (-1.9, 36.5), (.4, 36.5), (.3, 52.9), (1.3, 54.9), (3.3, 55.9), (17.9, 56.0), (20.0, 55.2), (20.9, 53.4), (20.9, 36.8),
       (23.3, 36.8), (23.2, 16.3), (21.4, 16.3), (21.4, 0)]
Q = [at(u, s) for u, s in PTS]
area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(Q, Q[1:]+Q[:1]))
for a, b in zip(Q[:-1], Q[1:]):
    L = np.linalg.norm(b-a); d = (b-a)/L
    o = np.array((d[1], -d[0]))*(1 if area > 0 else -1)
    w = Wall(a, b, o)
    w.rect(0, L, 0, EAVE+.3, PALE, .04); w.slab(0, L, 0, 1.6, PLINTH, .2); cornice(w, -.1, L+.1, EAVE-.45, 0)
    if L < 2.6:
        continue
    n = max(int(round(L/6.6)), 1); step = L/n
    for i in range(n):
        c = step*(i+.5); half = step/2-.55
        # an ochre frame round each bay
        for k in (-1, 1): w.slab(c+k*half-.28, c+k*half+.28, 2.2, EAVE-1.0, OCHRE, .1)
        w.slab(c-half, c+half, 2.2, 2.65, OCHRE, .1); w.slab(c-half, c+half, EAVE-1.45, EAVE-1.0, OCHRE, .1)
        transept = 20 < L and i == n//2
        if i % 2 == 0 or transept:
            wd = min(2.2 if transept else 1.9, half*1.3)
            arched(w, c, 9.0, 4.3, wd, .1); stucco(w, c, 13.9, wd*.62, .14); stucco(w, c, 7.8, wd*.75, .14)
for i in range(3):                                                  # both ends of the corners
    for u, s in ((0, .5), (W, .5), (-1.9, 16.1), (23.3, 36.3)):
        break
for u, k in ((0, -1), (W, 1)):                                      # the front's corners turned onto the sides
    w = Wall(at(u, 0), at(u, 6.0), E*k)
    for x in (.6, 2.0, 5.3): pilaster(w, x, 1.5, 6.6, .95, .3); pilaster(w, x, 7.4, EAVE-.1, .85, .26)
    cornice(w, 0, 6.0, 6.6, 0); cornice(w, 0, 6.0, EAVE, 0)
    balustrade(w, .2, 5.8, EAVE+.75, .1, 1.3)
    arched(w, 3.65, 8.6, 3.4, 1.2, .1); arched(w, 3.65, 3.0, 2.4, 1.0, .1)

# --- the roofs -------------------------------------------------------------------------------------
def slope(a, b, c, d, out, col=TILE): quad(a, b, c, d, jit(col, .03), out)
def hip(u0, u1, s0, s1, eave, ridge, gable0=False, gable1=False):
    m = (u0+u1)/2; half = (u1-u0)/2; r0 = s0 if gable0 else s0+half*.8; r1 = s1 if gable1 else s1-half*.8
    slope(p(u0, s0, eave), p(u0, s1, eave), p(m, r1, ridge), p(m, r0, ridge), v3(-E, 1))
    slope(p(u1, s0, eave), p(u1, s1, eave), p(m, r1, ridge), p(m, r0, ridge), v3(E, 1))
    for s, r, o, g in ((s0, r0, -D, gable0), (s1, r1, D, gable1)):
        x = p(m, r, ridge); quad(p(u0, s, eave), p(u1, s, eave), x, x, WALL if g else TILE, v3(o, 0 if g else 1))
hip(0, W, .4, 37.0, EAVE+.3, 23.5, gable0=True)
hip(.4, 20.9, 34.0, 56.0, EAVE+.3, 21.5, gable0=True)
for u0, u1, k in ((-1.9, M, -1), (M, 23.3, 1)):                     # the side arms
    m = 26.2; a, b = 16.0, 36.4; end = u0 if k < 0 else u1
    ridge = 21.0; x = p(M, m, ridge); y = p(end-k*3.0, m, ridge)
    slope(p(end, a, EAVE+.3), y, x, p(M, a, EAVE+.3), v3(-D, 1))
    slope(p(end, b, EAVE+.3), y, x, p(M, b, EAVE+.3), v3(D, 1))
    quad(p(end, a, EAVE+.3), p(end, b, EAVE+.3), y, y, TILE, v3(E*k, 1))
lathe(tuple(at(M, 46.0)), [(.12, 21.0), (.5, 21.8), (.1, 22.4), (0, 23.6)], 8, COPPER)

C = at(M, 14.0); C0 = at(M, 0)
save('terezvaros', [((*(C0-D*52+E*-14), 10), (*C0, 22)), ((*(at(64, -16)), 14), (*at(14, 22), 14)), ((*(at(60, 50)), 40), (*C, 14))], tuple(C))

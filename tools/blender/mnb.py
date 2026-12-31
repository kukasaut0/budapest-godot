"""The National Bank, Szabadság tér (Alpár Ignác, 1905), after photographs: a dark granite plinth, two rusticated floors
with grilled windows, arched windows with carved heads, carved reliefs on the projecting bays, flat and giant Ionic
columns, a carved frieze, balustrade, gables on the corners and the two little towers over the square."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import jit, quad, P, box, lathe, save
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.76, .68, .54), (.62, .55, .43), (.83, .76, .62), (.60, .52, .41)
classical.FRAME, classical.DOOR = (.74, .71, .64), (.12, .09, .06)
from classical import *

random.seed(23)
LIME, PALE, GRANITE, IRON, BZ = classical.STONE, classical.WHITE, (.34, .32, .30), (.07, .07, .08), (.20, .25, .21)
CARVE = (.71, .62, .48)
# the mapped outline; the first edge is the front on Szabadság tér
ring = [(-257.26, -642.25), (-264.39, -706.96), (-186.9, -717.12), (-182.15, -677.16), (-200.71, -650.16)]
mid = np.mean(ring, 0)


def edge(i, F=.45):
    a, b = np.array(ring[i]), np.array(ring[(i+1) % len(ring)])
    return wall(a, b, (a+b)/2-mid, F)


FRONT, BAYS = [None], []     # the front on the square, and the corner bays, take photographs


def relief(w, u, h, wd, hh, e):
    """a carved panel: figures and leaves standing out of a sunk field; on the front the photograph has them"""
    if w is FRONT[0]: return
    w.rect(u-wd/2, u+wd/2, h, h+hh, classical.SHADE, e+.04)
    n = max(2, int(wd/.55))
    for k in range(n):
        x = u-wd/2+(k+.5)*wd/n; s = hh/2.5*random.uniform(.62, .95)
        statue(xz(w, x, e+.12), h+.05, s, jit(CARVE, .06))
        for _ in range(2):
            a, c = x+random.uniform(-.3, .3), h+random.uniform(.3, hh-.3)
            w.slab(a-.18, a+.18, c-.14, c+.14, jit(CARVE, .08), e+.16+random.uniform(0, .1))
    w.slab(u-wd/2-.12, u+wd/2+.12, h+hh, h+hh+.16, PALE, e+.3); w.slab(u-wd/2-.12, u+wd/2+.12, h-.16, h, PALE, e+.3)


def head(w, u, h, e): box(xz(w, u, e+.2), w.d, h, h+.62, .48, .4, CARVE); statue(xz(w, u, e+.34), h+.05, .24, PALE)


def base(w, u0, u1, e, bays, p):
    """plinth and the two rusticated floors with their tall grilled windows"""
    w.rect(u0, u1, -2.5, 8.0, classical.SHADE, e)
    w.slab(u0, u1, -2.5, 1.7, GRANITE, e+.3)
    h = 1.75
    while h < 7.7: w.slab(u0, u1, h+.08, min(h+.55, 8.0), jit(classical.BASE, .05), e+.16); h += .62
    for i in range(bays):
        u = u0+(i+.5)*p; wd = min(1.6, p-1.1)
        w.rect(u-wd/2, u+wd/2, .35, 1.15, IRON, e+.34)
        w.rect(u-wd/2-.15, u+wd/2+.15, 2.3, 6.2, PALE, e+.2); w.rect(u-wd/2, u+wd/2, 2.45, 6.05, GLASS, e+.23)
        for x in np.arange(u-wd/2+.18, u+wd/2-.05, .28): w.rect(x-.025, x+.025, 2.45, 6.05, IRON, e+.3)
        for y in (3.5, 4.8): w.rect(u-wd/2, u+wd/2, y, y+.06, IRON, e+.31)
        w.slab(u-wd/2-.25, u+wd/2+.25, 6.25, 6.6, PALE, e+.34)
    w.slab(u0, u1, 8.0, 8.55, PALE, e+.55)


def crown(w, u0, u1, e):
    entablature(w, u0, u1, 21.6, 23.2, e)
    balustrade(w, u0+.1, u1-.1, 23.2, e+.15, 1.15)
    for u in np.arange(u0+.4, u1, 4.2): pier(w, u, 23.2, e+.15, 1.3)


def plain(w, u0, u1, e=0.0, giant=False):
    """a run of like bays between the projections"""
    n = max(1, int(round((u1-u0)/3.4))); p = (u1-u0)/n
    base(w, u0, u1, e, n, p)
    w.rect(u0, u1, 8.0, 23.2, LIME, e)
    for i in range(n):
        u = u0+(i+.5)*p; wd = min(1.7, p-1.15)
        arched(w, u, 9.3, 3.5, wd, e); head(w, u, 12.85, e)
        balustrade(w, u-wd/2-.3, u+wd/2+.3, 13.6, e+.15, .8)
        square(w, u, 14.3, 2.6, wd, e, True)
        if w is not FRONT[0]: square(w, u, 18.4, 2.0, wd*.92, e, False)
    for i in range(n+1):
        u = min(max(u0+i*p, u0+.3), u1-.3)
        w.slab(u-.34, u+.34, 8.55, 13.3, classical.SHADE, e+.12)
        w.slab(u-.3, u+.3, 13.6, 17.2, PALE, e+.2); w.slab(u-.46, u+.46, 17.2, 17.6, PALE, e+.34)
        for s in (-1, 1): lathe(xz(w, u+s*.34, e+.34), [(.14, 17.1), (.2, 17.27), (.1, 17.43)], 8, PALE)
    w.slab(u0, u1, 17.6, 18.05, PALE, e+.45)
    w.slab(u0, u1, 13.3, 13.62, PALE, e+.4)
    for i in range(n): relief(w, u0+(i+.5)*p, 20.65, min(1.6, p-1.3), .85, e)
    crown(w, u0, u1, e)


def pavilion(w, u0, u1, e=.9, gable=True, group=False):
    """the projecting bay at a corner: a great arch between reliefs, a little pediment on columns over it"""
    c = (u0+u1)/2; L = u1-u0
    for u in (u0, u1): quad(w(u, -2.5, 0), w(u, -2.5, e), w(u, 23.2, e), w(u, 23.2, 0), classical.SHADE, (w.d[0]*(1 if u == u1 else -1), 0, w.d[1]*(1 if u == u1 else -1)))
    base(w, u0, u1, e, 3, L/3)
    w.rect(u0, u1, 8.0, 23.2, LIME, e)
    arched(w, c, 9.2, 4.4, 2.5, e); archivolt(w, c, 12.35, 1.65, .4, e+.2, PALE)
    BAYS.append((w, c, L/2, e))
    square(w, c, 16.2, 1.6, 1.5, e, False)
    w.slab(u0, u1, 17.6, 18.05, PALE, e+.45)
    if w is not FRONT[0]:
        for u in (c-(L/2-1.4), c, c+(L/2-1.4)): square(w, u, 18.4, 2.0, 1.15, e, False)
    if w is FRONT[0]: entablature(w, u0, u1, 21.6, 23.2, e)
    else: crown(w, u0, u1, e)
    if gable:
        w.rect(c-L*.3, c+L*.3, 23.2, 25.9, LIME, e-.1); relief(w, c, 23.9, L*.34, 1.3, e-.1)
        w.slab(c-L*.32, c+L*.32, 25.9, 26.3, PALE, e+.3)
        for a, b, ha, hb in ((c-L*.24, c, 26.3, 27.7), (c, c+L*.24, 27.7, 26.3)):
            quad(w(a, 26.3, e-.1), w(b, 26.3, e-.1), w(b, hb, e-.1), w(a, ha, e-.1), LIME, O(w))
            quad(w(a, ha, e+.2), w(b, hb, e+.2), w(b, hb+.3, e+.2), w(a, ha+.3, e+.2), PALE, O(w))
        for s in (-1, 1): urn(xz(w, c+s*(L*.3), e), 26.3, 1.3)
        if group:
            statue(xz(w, c, e), 27.8, 1.5, BZ)
            for s in (-1, 1): statue(xz(w, c+s*.9, e), 27.4, 1.0, BZ)


def turret(w, u):
    """one of the two little towers over the middle of the square's front"""
    for h0, h1, r, col in ((23.2, 27.6, 1.7, LIME), (27.6, 28.1, 2.0, PALE), (28.1, 29.7, 1.35, LIME), (29.7, 30.1, 1.6, PALE)):
        box(xz(w, u, -.3), w.d, h0, h1, 2*r, 2*r, col)
    square(w, u, 24.6, 2.1, 1.1, 1.42, False)
    for s in (-1, 1): urn(xz(w, u+s*1.45, 1.1), 28.1, .8); urn(xz(w, u+s*1.0, .7), 30.1, .7)


def middle(w, u0, u1, e=.7):
    """the square's centre: three bays between four giant Ionic columns, the gable with two figures, the towers"""
    c = (u0+u1)/2; p = (u1-u0)/3
    for u in (u0, u1): quad(w(u, -2.5, 0), w(u, -2.5, e), w(u, 23.2, e), w(u, 23.2, 0), classical.SHADE, (w.d[0]*(1 if u == u1 else -1), 0, w.d[1]*(1 if u == u1 else -1)))
    base(w, u0, u1, e, 3, p)
    w.rect(u0, u1, 8.0, 23.2, LIME, e)
    for i in range(3):
        u = u0+(i+.5)*p
        arched(w, u, 9.3, 3.6, 2.2, e); head(w, u, 13.0, e)
        balustrade(w, u-1.4, u+1.4, 13.75, e+.3, .85)
        square(w, u, 14.8, 2.7, 1.9, e, False)
    w.slab(u0-.4, u1+.4, 13.35, 13.75, PALE, e+1.2)
    for i in range(4): column(w, u0+i*p, 13.75, 17.6, .55, e+.75, PALE, 14)
    w.slab(u0-.5, u1+.5, 17.6, 18.05, PALE, e+1.3)
    entablature(w, u0-.8, u1+.8, 21.6, 23.2, e+.6)
    w.rect(u0, u1, 23.2, 25.6, LIME, e)
    for i in range(3): relief(w, u0+(i+.5)*p, 23.6, p-1.0, 1.4, e)
    w.slab(u0-.3, u1+.3, 25.6, 26.0, PALE, e+.5)
    for a, b, ha, hb in ((c-p, c, 26.0, 28.0), (c, c+p, 28.0, 26.0)):
        quad(w(a, 26.0, e), w(b, 26.0, e), w(b, hb, e), w(a, ha, e), LIME, O(w))
        quad(w(a, ha, e+.4), w(b, hb, e+.4), w(b, hb+.35, e+.4), w(a, ha+.35, e+.4), PALE, O(w))
    relief(w, c, 26.15, 1.8, 1.1, e)
    for s in (-1, 1): statue(xz(w, c+s*1.9, e+.6), 26.0, 1.25, BZ); turret(w, c+s*(p*1.5+1.0))


# the front on Szabadság tér
w = FRONT[0] = edge(0); L = w.L; C = L/2; P0, M = 11.0, 6.0
pavilion(w, 0, P0, group=False); pavilion(w, L-P0, L, group=True)
plain(w, P0, C-M-1.5); middle(w, C-M, C+M); plain(w, C+M+1.5, L-P0)
for a in (C-M-1.5, C+M):               # blind strips beside the middle
    w.rect(a, a+1.5, -2.5, 23.2, LIME, 0); w.slab(a, a+1.5, -2.5, 1.7, GRANITE, .3); w.slab(a, a+1.5, 1.75, 8.0, classical.BASE, .16); w.slab(a, a+1.5, 8.0, 8.55, PALE, .55); crown(w, a, a+1.5, 0)
# Bank utca, Hold utca, the slanting corner and the south front
for i, ends in ((1, (True, True)), (2, (True, False)), (3, (False, False)), (4, (False, True))):
    w = edge(i); L = w.L; a = 10.5 if ends[0] else 0; b = L-(10.5 if ends[1] else 0)
    if ends[0]: pavilion(w, 0, a, .7, True, i == 1)
    if ends[1]: pavilion(w, b, L, .7, True, False)
    plain(w, a, b)
# the corners, where the fronts meet
for i, (x, z) in enumerate(ring):
    n = np.array((x, z))-mid; n /= np.linalg.norm(n); q = (x+n[0]*.3, z+n[1]*.3)
    for h0, h1, t, col in ((-2.5, 1.7, 1.6, GRANITE), (1.7, 8.0, 1.35, classical.BASE), (8.0, 8.55, 1.9, PALE), (8.55, 23.2, 1.1, LIME), (23.2, 24.7, .9, PALE)):
        box(q, n, h0, h1, t, t, col)
    urn(q, 24.7, 1.2)

def photograph():
    """what faces the viewer goes to two sheets (tools/hybrid/mnb_flat.py): the front above 18 m, s to the viewer's right from its middle,
    and the corner bays from 8.55 to 16 m, s from the bay's middle"""
    import stone, sheets
    V_, C_ = stone.V[:], stone.C[:]; stone.V.clear(); stone.C.clear(); sheets.NAMES.extend(('front', 'bay'))
    f = FRONT[0]
    faces = [(f, f.L/2, f.L/2+.6, 0., -.45, 1.75, 18.0, 31.0, 0)]+[(w, c, half, e, e-.3, e+1.0, 8.55, 16.0, 1) for w, c, half, e in BAYS]

    def cut(P, h, keep):
        """the part of a polygon of (point, s) above (keep=1) or below (keep=-1) height h"""
        out = []
        for i, a in enumerate(P):
            b = P[(i+1) % len(P)]; da, db = keep*(a[0][1]-h), keep*(b[0][1]-h)
            if da >= 0: out.append(a)
            if da*db < 0: t = da/(da-db); out.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t))
        return out

    queue = [(np.array(V_[3*i:3*i+3], float), col) for i, col in enumerate(C_)]
    while queue:
        t, col = queue.pop(); n = np.cross(t[2]-t[0], t[1]-t[0]); ar = np.linalg.norm(n); n = n/max(ar, 1e-9)
        for w, c, half, e0, lo, hi, h0, h1, k in faces:
            if ar <= .02 or n[0]*w.o[0]+n[2]*w.o[1] <= .9: continue
            right = np.array((w.o[1], -w.o[0])); p0, p1 = np.array(w(c, 0, 0)), np.array(w(c, 0, 1))
            q = t[:, [0, 2]]-p0[[0, 2]]; s = q@right; e = q@(p1-p0)[[0, 2]]
            if np.abs(s).max() > half+.05 or e.min() < lo or e.max() > hi or t[:, 1].max() <= h0+.02 or t[:, 1].min() >= h1-.02: continue
            P = list(zip(t, s)); mid_ = cut(cut(P, h0, 1), h1, -1)
            for R in (cut(P, h0, -1), cut(P, h1, 1)):     # what is left over may belong to another sheet
                queue.extend((np.array((R[0][0], R[j][0], R[j+1][0])), col) for j in range(1, len(R)-1))
            for j in range(1, len(mid_)-1):
                tri = (mid_[0], mid_[j], mid_[j+1])
                sheets.V.append([p for p, _ in tri]); sheets.UV.append([(x, p[1]) for p, x in tri]); sheets.K.append(k)
            break
        else:
            stone.V.extend(t); stone.C.append(col)
    sheets.save_panels('mnb')


photograph()
save('mnb_base', [((-330, -640, 30), (-240, -675, 16)), ((-310, -760, 26), (-250, -705, 15)), ((-300, -676, 8), (-258, -676, 15))], (-222, -680))

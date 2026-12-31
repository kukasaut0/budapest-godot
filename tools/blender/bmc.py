"""The Ligeti György utca and Mátyás utca fronts of the Budapest Music Center (BMC) at Mátyás utca 8, after photographs:
a cream plastered classical house of two storeys under a corbelled cornice (no attic; about 10.4 m, not the 17 m of the
map), arched ground-floor windows, and at the corner of the Ligeti György utca front (edge 0) the dark louvred
entrance with its glass box and pointed louvred prow. Mátyás utca (edge 3) is the long front with the arched portal."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import jit, quad, P, lathe, save
from classical import wall, O, GLASS, arch

random.seed(58)
DOORW = (.33, .24, .16)
WALL, ATTIC, TRIM, BASE, DARK, DARKSTONE, FRAME, IRON = (.84, .82, .75), (.74, .72, .66), (.92, .91, .86), (.66, .64, .59), (.055, .055, .062), (.035, .035, .04), (.80, .79, .74), (.08, .08, .08)
H = 10.4       # top of the cornice, measured on the photograph (eye height); the city data's 17.06 m is wrong


def front(A, B, n, corner):
    """one street front; corner is the city point where it meets the other street"""
    A, B, n, corner = np.array(A, float), np.array(B, float), np.array(n, float), np.array(corner, float)
    if (B-A) @ np.array((n[1], -n[0])) < 0: A, B = B, A
    w = wall(A, B, n, .25); L = w.L; o = O(w)
    cu = 0.0 if np.linalg.norm(A-corner) < np.linalg.norm(B-corner) else L
    def at(d): return cu+d if cu == 0 else cu-d          # u for a distance d from the corner

    def flat(pts, e, col):
        for i in range(1, len(pts)-1): quad(w(*pts[0], e), w(*pts[i], e), w(*pts[i+1], e), w(*pts[i+1], e), col, o)

    def span(d0, d1): return sorted((at(d0), at(d1)))         # u range between two distances from the corner

    def band(d0, d1, h0, h1, col, e): w.slab(*span(d0, d1), h0, h1, col, e)

    def upper(d):
        u = at(d)
        w.slab(u-.72, u+.72, 6.0, 8.45, TRIM, .09)
        w.rect(u-.5, u+.5, 6.15, 8.3, GLASS, .11)
        w.rect(u-.035, u+.035, 6.15, 8.3, FRAME, .13)
        for h in (6.85, 7.6): w.rect(u-.5, u+.5, h-.025, h+.025, FRAME, .13)
        w.slab(u-.82, u+.82, 5.82, 6.0, TRIM, .2)                      # sill
        w.slab(u-.72, u+.72, 8.45, 8.72, TRIM, .12)                    # frieze and hood
        w.slab(u-.88, u+.88, 8.72, 8.92, TRIM, .28)

    def arched_window(d, wd=1.15, sill=1.25, spring=3.9):
        u = at(d); r = wd/2
        arch(w, u, sill-.1, spring, r+.17, TRIM, .09, seg=10)
        arch(w, u, sill, spring, r, GLASS, .11, seg=10)
        w.rect(u-.035, u+.035, sill, spring+r-.04, FRAME, .13)
        w.rect(u-r, u+r, spring-.03, spring+.03, FRAME, .135)
        if wd < 1.5: w.slab(u-r-.22, u+r+.22, sill-.22, sill-.08, TRIM, .18)

    # wall (carried round the corner to meet the other front), stone plinth, string courses, cornice
    u0, u1 = span(-.25, L)
    w.rect(u0, u1, -1.5, H, WALL, 0)
    pav = abs(L-33) < 1                                             # Ligeti György utca carries the entrance
    spans = [(-.25, 1.3), (6.9, L)] if pav else [(-.25, L)]
    for d0, d1 in spans:
        band(d0, d1, -1.5, 1.05, BASE, .14)
        band(d0, d1, .5, .54, DARKSTONE if False else TRIM, .16)
        band(d0, d1, 4.95, 5.12, TRIM, .16)
        band(d0, d1, 5.55, 5.82, TRIM, .1)
        band(d0, d1, H-1.0, H-.8, TRIM, .1)
        band(d0, d1, H-.5, H-.22, TRIM, .42)
        band(d0, d1, H-.22, H, TRIM, .55)
        for d in np.arange(d0+.3, d1-.15, .55): band(d-.09, d+.09, H-.8, H-.5, TRIM, .34)   # corbels

    if pav:
        bays = [8.4+2.85*i for i in range(9) if 8.4+2.85*i < L-1.2]
        for d in bays: upper(d); arched_window(d)
    else:
        bays = [1.9+2.85*i for i in range(13)]
        for i, d in enumerate(bays):
            upper(d)
            if i == 6:                                                  # the arched portal
                arched_window(d, 1.7, .25, 3.45); w.slab(at(d)-1.0, at(d)+1.0, -.6, .25, BASE, .24)
                w.rect(at(d)-.85, at(d)+.85, .25, 3.45, DOORW, .17)
                w.rect(at(d)-.03, at(d)+.03, .25, 3.45, FRAME, .19)
            else: arched_window(d)
            if i in (5, 6, 7):
                u = at(d)
                flat([(u-.88, 8.92), (u+.88, 8.92), (u, 9.35)], .26, TRIM)

    if pav:
        # black stone and glass entrance, set between the corner pier and the louvred wall
        band(1.3, 4.2, .25, 4.6, DARKSTONE, .06)
        a0, a1 = span(1.5, 4.05)
        w.rect(a0, a1, .25, 4.3, GLASS, .09)
        for d in (1.5, 2.35, 2.9, 3.45, 4.05): band(d-.03, d+.03, .25, 4.3, IRON, .11)
        band(1.5, 4.05, 3.05, 3.13, IRON, .115)
        band(4.2, 6.9, -1.5, 4.6, DARKSTONE, .5)
        for h in np.arange(1.2, 4.4, .8): band(4.2, 6.9, h, h+.025, DARK, .515)
        band(1.3, 4.5, -.6, .08, BASE, 1.0)                        # two steps
        band(1.0, 4.9, -.6, -.1, BASE, 1.35)
        # zigzag louvres above, reaching further toward the glass box lower down
        band(3.3, 6.9, 4.6, 8.7, DARKSTONE, .45)
        for k, h in enumerate(np.arange(4.65, 8.6, .44)):
            band(3.3-.45*(k % 2), 6.9, h, h+.3, DARK, .8)
        # glass box on the corner side
        band(1.0, 3.3, 4.6, 5.0, TRIM, .9)
        band(1.1, 3.3, 5.0, 8.9, GLASS, .75)
        for d in (1.12, 2.2, 3.28): band(d-.025, d+.025, 5.0, 8.9, IRON, .77)
        band(1.1, 3.3, 5.85, 5.95, IRON, .775)
        # the pointed louvred prow: left eave at 6.9 m from the corner, peak near the corner side
        prow = [(7.0, 8.7), (.95, 8.9), (.3, 10.45), (2.0, 14.2), (7.0, 10.45)]
        front_e = .95
        pts = [(at(d), h) for d, h in prow]
        flat(pts, front_e, DARKSTONE)
        cu_, hu_ = sum(p[0] for p in pts)/5, sum(p[1] for p in pts)/5
        for i in range(5):
            (ua, ha), (ub, hb) = pts[i], pts[(i+1) % 5]
            mu, mh = (ua+ub)/2-cu_, (ha+hb)/2-hu_
            out = (w.d[0]*mu, mh, w.d[1]*mu)
            quad(w(ua, ha, -.2), w(ub, hb, -.2), w(ub, hb, front_e), w(ua, ha, front_e), DARK, out)
        for h in np.arange(9.0, 14.0, .3):
            ds_ = []
            for i in range(5):
                (da, ha), (db, hb) = prow[i], prow[(i+1) % 5]
                for hh in (h, h+.15):
                    if ha != hb and min(ha, hb) <= hh <= max(ha, hb): ds_.append((hh, da+(db-da)*(hh-ha)/(hb-ha)))
            lo = [d for hh, d in ds_ if hh == h]; hi = [d for hh, d in ds_ if hh == h+.15]
            if len(lo) < 2 or len(hi) < 2: continue
            d0, d1 = max(min(lo), min(hi)), min(max(lo), max(hi))
            if d1-d0 > .15: band(d0, d1, h, h+.15, DARK, front_e+.08)
    return w, o


# Mátyás utca: the long front (edge 3), starting at the corner
Am, Bm, nm = (483.1, 1319.4), (450.5, 1338.8), (0.513, 0.858)
corner = (450.5, 1338.8)
wm, om = front(Am, Bm, nm, corner)

# Ligeti György utca: the short front (edge 0), ending at the same corner
Al, Bl, nl = (450.5, 1338.8), (436.2, 1309.2), (-0.901, 0.434)
wl, ol = front(Al, Bl, nl, corner)

mm = (np.array(Am)+np.array(Bm))/2+np.array(nm)*.25
ml = (np.array(Al)+np.array(Bl))/2+np.array(nl)*.25
dm = (np.array(Bm)-np.array(Am)); dm = dm/np.linalg.norm(dm)
dl = (np.array(Bl)-np.array(Al)); dl = dl/np.linalg.norm(dl)
cp = np.array(corner)
save('bmc', [
    ((mm[0]+nm[0]*30, mm[1]+nm[1]*30, 7), (mm[0], mm[1], 6)),
    ((cp[0]-23, cp[1]+17, 1.6), (cp[0]+3.0, cp[1]-2.0, 6.0)),
    ((ml[0]+nl[0]*30, ml[1]+nl[1]*30, 7), (ml[0], ml[1], 6)),
], (452.9, 1315.5))

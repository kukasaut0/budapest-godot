"""The Sophianum of Pázmány Péter Catholic University, Bölcsészkar (1 Mikszáth Kálmán tér, Budapest), after photographs taken at the
south-east corner (best2) and from the square (best1). Edge 3 is Reviczky utca (south-facing, 29.4 m, 11 bays); edge 2 is
Szentkirályi utca / Mikszáth tér (east-facing, 51.3 m): the corner part (first 15 m) and the far part (38 to 51.3 m) end at a cornice
at 20.9 m, the middle part (15 to 38 m) stands .35 m forward and rises to 22.1 m with a low attic row of windows.
Five rows of windows (ground floor and four above) over small basement windows; a stone ground storey with courses up to a band at
5.6 m; ochre plaster above; balconies on curved consoles at the first floor next to the corner (both fronts) and above the main
entrance in the middle part. Both fronts run on past the corner until they meet. Banners, flags, signs and lamps are left out."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import quad, P, box, lathe, save
from classical import GLASS

OCHRE, TRIM, STONE, GROOVE, BASE = (.71, .61, .47), (.80, .73, .60), (.60, .54, .45), (.58, .53, .45), (.52, .47, .39)
PANEL, RED, GRILLE, WOOD, WOOD2, SLATE = (.84, .76, .62), (.42, .13, .12), (.22, .20, .17), (.34, .18, .09), (.44, .26, .14), (.62, .57, .48)
GE = .03                      # glass, set just behind the face of the wall
FR = GE+.12                   # sash bars and frames stand .12 m in front of the glass
PITCH = 2.6
LOW, HIGH = 20.9, 22.1        # cornice of the corner and far parts, cornice of the middle part
FLOORS = [(2.2, 2.1), (6.6, 2.6), (10.6, 2.4), (14.2, 2.3), (17.9, 2.0)]   # (sill, height): ground .. top storey
C = np.array((843.1, 856.1))                               # the corner
D3, N3 = np.array((-.98, .197)), np.array((.196, .981))    # edge 3, west from the corner; outward normal (south)
D2, N2 = np.array((-.196, -.98)), np.array((.979, -.202))  # edge 2, north from the corner; outward normal (east)


class Plane:
    """a wall face: u runs along it from its base point, h up, e out of the face"""
    def __init__(s, base, D, N): s.b, s.D, s.N = np.asarray(base, float), np.asarray(D, float), np.asarray(N, float)
    def p(s, u, h, e=0.0): q = s.b+s.D*u+s.N*e; return P(q[0], h, q[1])
    def xz(s, u, e=0.0): q = s.b+s.D*u+s.N*e; return q
    def rect(s, u0, u1, h0, h1, col, e=0.0):
        quad(s.p(u0, h0, e), s.p(u1, h0, e), s.p(u1, h1, e), s.p(u0, h1, e), col, (s.N[0], 0, s.N[1]))
    def slab(s, u0, u1, h0, h1, col, e):
        """a band standing e out of the face"""
        s.rect(u0, u1, h0, h1, col, e)
        for h, sg in ((h0, -1), (h1, 1)): quad(s.p(u0, h), s.p(u1, h), s.p(u1, h, e), s.p(u0, h, e), col, (0, sg, 0))
        for u, sg in ((u0, -1), (u1, 1)): quad(s.p(u, h0), s.p(u, h0, e), s.p(u, h1, e), s.p(u, h1), col, (sg*s.D[0], 0, sg*s.D[1]))


def bays(s0, s1):
    n = round((s1-s0)/PITCH); p = (s1-s0)/n
    return [s0+(k+.5)*p for k in range(n)]


def win(z, c, sill, h, wd=1.15, hood=True):
    """glass set back, frame and sash bars .12 m in front of it, one thin sill and a hood"""
    z.rect(c-wd/2, c+wd/2, sill, sill+h, GLASS, GE)
    z.rect(c-.035, c+.035, sill, sill+h, RED, FR)                                    # mullion
    z.rect(c-wd/2, c+wd/2, sill+h*.55, sill+h*.55+.06, RED, FR)                      # transom
    for a, b in ((c-wd/2-.08, c-wd/2), (c+wd/2, c+wd/2+.08)): z.rect(a, b, sill-.04, sill+h+.08, RED, FR)
    z.rect(c-wd/2-.08, c+wd/2+.08, sill+h, sill+h+.08, RED, FR)                      # head
    z.slab(c-wd/2-.18, c+wd/2+.18, sill-.06, sill, TRIM, GE+.14)                     # thin sill
    if hood: z.slab(c-wd/2-.14, c+wd/2+.14, sill+h+.12, sill+h+.2, TRIM, GE+.16)     # hood


def door(z, c, y0, y1, wd, entrance=False):
    """a glazed balcony door, or the main entrance with two wooden leaves and panels"""
    if entrance:
        z.rect(c-wd/2, c+wd/2, y0, y1, WOOD, GE)
        for side in (-1, 1):
            a = c+side*wd/4
            z.rect(a-wd/5, a+wd/5, y0+.3, y1-.4, WOOD2, GE+.03)
            z.rect(a-wd/5+.1, a+wd/5-.1, y0+.5, y1-.8, WOOD, GE+.06)
    else:
        z.rect(c-wd/2, c+wd/2, y0, y1, GLASS, GE)
        z.rect(c-.03, c+.03, y0, y1, RED, FR)
    for a, b in ((c-wd/2-.08, c-wd/2), (c+wd/2, c+wd/2+.08)): z.rect(a, b, y0, y1+.08, RED if not entrance else TRIM, FR)
    z.rect(c-wd/2-.08, c+wd/2+.08, y1, y1+.08, RED if not entrance else TRIM, FR)
    z.slab(c-wd/2-.25, c+wd/2+.25, y1+.08, y1+.22, TRIM, FR+.02)                     # lintel


def balcony(z, c, y=6.0, half=1.1, dep=.9):
    """a stone floor on two big curved consoles, a balustrade with balusters and a rail"""
    z.slab(c-half, c+half, y-.25, y, TRIM, dep)
    for sc in (c-half+.42, c+half-.42):
        for k in range(10):                                # the console is a curve: deep at the floor, a scroll at its foot
            frac = (k+.5)/10; e = .12+(dep-.12)*(1-frac)**2
            z.slab(sc-.2-.12*frac, sc+.2+.12*frac, y-.25-(k+1)*.095, y-.25-k*.095, TRIM, e)
    for u in np.arange(c-half+.12, c+half-.05, .27):
        lathe(z.xz(u, dep-.15), [(.06, y), (.1, y+.35), (.04, y+.6), (.09, y+.9), (.07, y+.95)], 5, TRIM, jitter=0)
    z.slab(c-half, c+half, y+.95, y+1.05, TRIM, dep)


def cornice(z, s0, s1, t, e):
    z.slab(s0, s1, t-.6, t-.38, TRIM, e)                              # bracket band
    z.slab(s0, s1, t-.38, t-.2, TRIM, e*.6)                           # frieze
    for u in np.arange(s0+.6, s1-.3, 1.2): z.slab(u-.08, u+.08, t-.8, t-.6, TRIM, e+.02)   # brackets
    z.slab(s0, s1, t-.2, t, TRIM, e+.1)                               # top band


def front(z, ws0, ws1, bs0, bs1, top, balc=(), entr=None, attic=False, corner=False, mid=False):
    """one wall face: stone ground storey, five window rows (the top one carved), balustrade band, cornice"""
    z.rect(ws0, ws1, -1.5, 1.0, BASE, 0)                             # base, 1 m
    z.rect(ws0, ws1, 1.0, 5.6, STONE, 0)                             # stone ground storey
    z.slab(ws0, ws1, 0.95, 1.05, TRIM, .1)
    z.slab(ws0, ws1, 5.6, 5.85, TRIM, .12)                           # strong band at 5.6
    z.rect(ws0, ws1, 5.85, top, OCHRE, 0)                            # plaster above
    cs = bays(bs0, bs1)
    gaps, a = [], ws0                                                 # courses: grooves between the window columns
    for c in cs:
        w = 1.3 if cs.index(c) == entr else .95
        gaps.append((a, c-w)); a = c+w
    gaps.append((a, ws1))
    for h in np.arange(1.4, 5.6, .4):
        for a, b in gaps:
            if b > a: z.rect(a, b, h, h+.07, GROOVE, .02)
    if corner:
        z.slab(ws0, ws0+.75, 0, top, TRIM, .14)                      # corner pilaster
        if len(cs) > 3:                                              # a second strip between bays 2 and 3, up the upper storeys
            m = (cs[2]+cs[3])/2; z.slab(m-.2, m+.2, 5.85, top, TRIM, .12)
    if mid:
        z.slab(ws0, ws0+.6, 0, top, TRIM, .14); z.slab(ws1-.6, ws1, 0, top, TRIM, .14)
    balusters = np.arange(ws0+.2, ws1-.2, .42)
    z.slab(ws0, ws1, 17.0, 17.25, TRIM, .12)                         # band under the top row
    for u in balusters: z.rect(u-.06, u+.06, 17.25, 17.75, TRIM, .18)
    for k, c in enumerate(cs):
        z.rect(c-.35, c+.35, .15, .75, GRILLE, GE)                   # small basement window
        for i, (sill, h) in enumerate(FLOORS):
            if i == 0 and k == entr:
                door(z, c, 0.0, 3.4, 2.0, entrance=True); z.slab(c-1.3, c+1.3, 0, .2, TRIM, .7); continue
            if i == 1 and k in balc:
                door(z, c, 6.0, 9.2, 1.2); continue
            win(z, c, sill, h)
            if i+1 < len(FLOORS):
                nxt = FLOORS[i+1][0]
                z.rect(c-.62, c+.62, sill+h+.45, nxt-.25, PANEL, .02)   # panel between the rows
            if i == 4 and corner:                                    # carved ornaments beside and above the top windows
                z.slab(c-.9, c+.9, sill+h+.1, sill+h+.36, TRIM, GE+.2)   # a heavier head over each top window
                q = z.xz(c, .12); box((q[0], q[1]), z.D, 20.12, 20.62, 1.0, .3, TRIM)
                for side in (-1, 1):
                    q = z.xz(c+side*1.05, .12); box((q[0], q[1]), z.D, 18.2, 18.9, .3, .22, TRIM)
        if attic: win(z, c, 20.5, .7, wd=.9, hood=False)
        if k in balc: balcony(z, c)
    cornice(z, ws0-.45 if corner else ws0, ws1, top, .7)
    if top == LOW:                                                  # steep roof behind the cornice, to the wall top at HIGH
        quad(z.p(ws0, LOW, .6), z.p(ws1, LOW, .6), z.p(ws1, HIGH, 0), z.p(ws0, HIGH, 0), SLATE, (z.N[0], 1.0, z.N[1]))


def side(a, b, s, sign):
    """the side of the middle part, from the corner-part face a to the middle face b"""
    quad(a.p(s, -1.5), b.p(s, -1.5), b.p(s, HIGH), a.p(s, HIGH), OCHRE, (sign*a.D[0], 0, sign*a.D[1]))


def build():
    z3 = Plane(C+N3*.25, D3, N3)                 # edge 3 and the corner part of edge 2 share the .25 m plane
    z2 = Plane(C+N2*.25, D2, N2)
    m2 = Plane(C+N2*.6, D2, N2)                  # the middle part of edge 2 stands .35 m forward
    front(z3, -.25, 29.4, 0, 29.4, LOW, balc=[0], corner=True)
    front(z2, -.25, 15, 0, 15, LOW, balc=[0], corner=True)
    entr = min(range(len(bays(15, 38))), key=lambda k: abs(bays(15, 38)[k]-26.5))
    front(m2, 15, 38, 15, 38, HIGH, balc=[entr], entr=entr, attic=True, mid=True)
    front(z2, 38, 51.3, 38, 51.3, LOW)
    side(z2, m2, 15, -1); side(z2, m2, 38, 1)


build()

# the views: first from the photo's standpoint (south-east, 3 m high, about 22 m from the corner), then straight at each front
n3, n2 = N3, N2
se = (C+22*(n2+n3)/np.linalg.norm(n2+n3))
m3, m2p = np.array((828.7, 859.0)), np.array((838.0, 831.0))
views = [((se[0], se[1], 3.0), (C[0], C[1], 10.0)),
         ((m3[0]+n3[0]*45, m3[1]+n3[1]*45, 6.0), (m3[0], m3[1], 10.0)),
         ((m2p[0]+n2[0]*34, m2p[1]+n2[1]*34, 6.0), (m2p[0], m2p[1], 9.0))]
save('ppke', views, (838.0, 835.0))

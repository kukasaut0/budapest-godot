"""Nyugati's two pavilions with their domed towers and the iron arcade before the glass:
blender -b --factory-startup -P tools/blender/termini.py [-- preview_folder]
x and z are the city's own, heights count from the ground at the head of the hall (stations.py keeps the halls
themselves). Places and widths are the mapped ones; heights, ornament and colours from photographs on Wikimedia
Commons. Statues are only shapes. keleti.py builds the eastern station with the pieces here."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
from museum import F, rect, slab, figure, cornice, window, beam3
from classic import frame, up, column, balustrade, arch
import sheets as S

A = lambda p: np.array(p, float)


def spandrel(f, c, spring, r, y1, col, e=0., n=24):
    """the wall between a round arch and the line y1 over it"""
    for k in range(n):
        t0, t1 = math.pi*k/n, math.pi*(k+1)/n; u0, u1 = c-r*math.cos(t0), c-r*math.cos(t1)
        quad(f(u0, spring+r*math.sin(t0), e), f(u1, spring+r*math.sin(t1), e), f(u1, y1, e), f(u0, y1, e), jit(col, .02), up(f))


def ring(f, c, spring, r0, r1, col, e, n=24, depth=.2):
    """a band round an arch, standing e out of the wall"""
    for k in range(n):
        t0, t1 = math.pi*k/n, math.pi*(k+1)/n; p = lambda t, R, ee: f(c-R*math.cos(t), spring+R*math.sin(t), ee)
        quad(p(t0, r0, e), p(t0, r1, e), p(t1, r1, e), p(t1, r0, e), jit(col, .03), up(f))
        for R, s in ((r0, -1), (r1, 1)):
            tm = (t0+t1)/2; d = f.d*(-math.cos(tm)*s); quad(p(t0, R, e-depth), p(t0, R, e), p(t1, R, e), p(t1, R, e-depth), jit(col, .02), (d[0], math.sin(tm)*s, d[1]))


def disc(f, u, y, r, col, e, n=20):
    for k in range(n):
        t0, t1 = TAU*k/n, TAU*(k+1)/n
        quad(f(u, y, e), f(u+r*math.cos(t0), y+r*math.sin(t0), e), f(u+r*math.cos(t1), y+r*math.sin(t1), e), f(u, y, e), col, up(f))


def rustic(f, u0, u1, y0, y1, col, e=.12, course=.62):
    """a wall of deep-jointed courses"""
    n = max(round((y1-y0)/course), 1); h = (y1-y0)/n
    rect(f, u0, u1, y0, y1, tuple(c*.8 for c in col), .01)
    for i in range(n): slab(f, u0, u1, y0+i*h+.07, y0+(i+1)*h, 0, e, jit(col, .02))


def dentils(f, u0, u1, y, out, col):
    slab(f, u0, u1, y, y+.3, 0, out*.5, col); slab(f, u0, u1, y+.3, y+.62, 0, out, col); slab(f, u0, u1, y+.62, y+.8, 0, out*.8, tuple(c*.9 for c in col))
    n = max(int((u1-u0)/.6), 1)
    for i in range(n): u = u0+(u1-u0)*(i+.5)/n; slab(f, u-.14, u+.14, y-.28, y, 0, out*.45, col)


def mansard(c, a, b, ha, hb, y0, h, inset, col, steps=4, crest=(.14, .17, .18)):
    """a curved roof over the rectangle ha by hb round c (a, b its axes), drawn in by inset at the top"""
    c, a, b = A(c), A(a), A(b)
    def rim(k):
        f = k/steps; d = inset*(1-math.cos(f*math.pi/2)); y = y0+h*math.sin(f*math.pi/2)
        q = [c+a*s*(ha-d)+b*t*(hb-d) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; return [P(p[0], y, p[1]) for p in q]
    for k in range(steps):
        lo, hi = rim(k), rim(k+1)
        for i in range(4):
            m = (A(lo[i])+A(lo[(i+1) % 4]))/2-P(c[0], y0, c[1]); quad(lo[i], lo[(i+1) % 4], hi[(i+1) % 4], hi[i], jit(col, .04), (m[0], 2, m[2]))
    top = rim(steps); quad(*top, jit(col, .03), (0, 1, 0))
    for i in range(4):
        p, q = A(top[i]), A(top[(i+1) % 4]); L = np.linalg.norm(q-p)
        beam3(p+(0, .55, 0), q+(0, .55, 0), .1, .1, crest)
        for k in range(int(L/.7)+1): m = p+(q-p)*k/max(int(L/.7), 1); beam3(m, m+(0, .95, 0), .08, .08, crest)


def urn(x, z, y, s, col):
    lathe((x, z), [(.28*s, y), (.14*s, y+.22*s), (.38*s, y+.5*s), (.4*s, y+.75*s), (.16*s, y+.92*s), (.2*s, y+1.02*s), (.0, y+1.35*s)], 8, col)


# ---- Keleti
ASH, ASH2, SHADOW = (.86, .84, .76), (.78, .75, .67), (.56, .53, .46)
OCHRE, BASE, CREAM = (.85, .70, .42), (.76, .64, .41), (.90, .86, .73)
SLATE, LEAD, PALE = (.27, .30, .34), (.36, .38, .40), (.55, .56, .52)
T, AR, Y, Z = 23.1, 14.6, 12.6, -326.55


def bays(f, width, high):
    """a yellow wall of a wing: arched windows on two floors, cream columns between, a balustrade on the cornice"""
    top = 17.0 if high else 13.6; first = 7.6; n = max(round(width/4.6), 1); w = width/n; r = min(w*.27, 1.25)
    rect(f, 0, width, 0, top, OCHRE)
    rustic(f, 0, width, 0, 1.1, SHADOW, .24); rustic(f, 0, width, 1.1, first-.8, BASE, .1)
    dentils(f, 0, width, first-.8, .45, CREAM)
    for i in range(n):
        u = w*(i+.5); arch(f, u, 1.7, 4.3, r, CREAM, BASE, .18); slab(f, u-.22, u+.22, 4.3+r+.3, 4.3+r+.85, 0, .34, CREAM)
        spring = top-3.6-r*.2; arch(f, u, first+1.2, spring, r, CREAM, CREAM, .14)
        slab(f, u-.2, u+.2, spring+r+.3, spring+r+.9, 0, .3, CREAM); balustrade(f, u-r-.45, u+r+.45, first, 1.15, CREAM, .34)
    for i in range(n+1):
        u = min(max(w*i, .55), width-.55)
        slab(f, u-.55, u+.55, first, first+1.5, 0, .55, CREAM); column(f, u, .34, first+1.5, top-1.0, .3, CREAM, CREAM)
        slab(f, u-.5, u+.5, top-1.0, top, 0, .5, CREAM)
        rustic(f, u-.45, u+.45, 1.1, first-.8, BASE, .26)
    slab(f, 0, width, top-.9, top-.55, 0, .25, CREAM); dentils(f, 0, width, top, .8, CREAM)
    balustrade(f, 0, width, top+.8, 1.3, CREAM, .55)
    for i in range(n+1): q = f.p(min(max(w*i, .4), width-.4), .4); urn(q[0], q[1], top+2.1, .8, CREAM)
    return n, w, top


def wing(x0, x1, z0, z1, high, sides):
    """a piece of the wings; sides: n, s, w, e, the faces that are seen"""
    cx, cz = (x0+x1)/2, (z0+z1)/2; top = 17.0 if high else 13.6
    faces = {'n': ((cx, z0), (0, -1), x1-x0), 's': ((cx, z1), (0, 1), x1-x0), 'w': ((x0, cz), (-1, 0), z1-z0), 'e': ((x1, cz), (1, 0), z1-z0)}
    for key, (p, o, width) in faces.items():
        f = frame(p, o, -width/2, width/2)
        if key in sides: bays(f, width, high)
        else: rect(f, 0, width, 0, top+.9, OCHRE)
    h = 6.2 if high else 3.8
    mansard((cx, cz), (1, 0), (0, 1), (x1-x0)/2-.5, (z1-z0)/2-.5, top+.9, h, 4.2 if high else 3.0, SLATE)
    # round windows in the roof
    for key in sides:
        p, o, width = faces[key]; f = frame(p, o, -width/2, width/2, -1.0); n = max(round((width-6)/4.6), 1); y = top+.9+h*.4
        for i in range(n):
            u = 3+(width-6)*(i+.5)/n; slab(f, u-.8, u+.8, y-.8, y+.6, -1.4, .0, LEAD)
            disc(f, u, y, .72, CREAM, .03); disc(f, u, y, .48, GLASS, .06); ring(f, u, y+.55, .5, .95, LEAD, .08, 10)


# ---- Nyugati
BRICK, GOLD, SAND = (.63, .36, .25), (.84, .69, .45), (.82, .75, .61)
DARK, TIN, IRONG = (.16, .11, .09), (.34, .37, .39), (.33, .41, .40)
O, AX = A((129.1, -1421.95)), A((.7587, -.6515))/np.hypot(.7587, .6515)
BX = A((-AX[1], AX[0]))
PAVILIONS = ([(127.3, -1448.5), (114.5, -1463.2), (97.6, -1451.0), (116.6, -1436.4), (118.2, -1437.8)],
             [(155.8, -1415.3), (138.8, -1403.1), (154.2, -1385.4), (168.6, -1400.6)])
TOWERS = ((103.0, -1450.0), (113.5, -1438.7), (144.5, -1403.0), (154.7, -1391.0))


def brickwork(f, width, y0, y1):
    """red brick with yellow courses"""
    rect(f, 0, width, y0, y1, BRICK)
    for y in np.arange(y0+.7, y1-.3, 1.15): rect(f, 0, width, y, y+.34, GOLD, .015)


def flat_window(f, u, y, w, h, e=.06):
    window(f, u, y, w, h, 0, e); slab(f, u-w/2-.32, u+w/2+.32, y+h+.2, y+h+.62, 0, e+.2, SAND); slab(f, u-w/2-.28, u+w/2+.28, y-.55, y-.18, 0, e+.14, SAND)


def quoin(f, u, y0, y1, w=.62):
    for k, y in enumerate(np.arange(y0, y1-.1, .55)): slab(f, u-(w if k % 2 else w*.72)/2, u+(w if k % 2 else w*.72)/2, y, min(y+.48, y1), 0, .14, SAND)


def crest(f, width, y):
    """the pierced parapet with its little posts"""
    slab(f, 0, width, y, y+.22, -.2, .3, SAND); slab(f, 0, width, y+1.0, y+1.18, -.14, .22, SAND)
    for i in range(int(width/.55)): u = (i+.5)*width/int(width/.55); slab(f, u-.09, u+.09, y+.22, y+1.0, -.08, .14, TIN); disc(f, u, y+1.34, .15, TIN, .1, 6)
    for i in range(int(width/3.5)+1): u = min(max(i*width/max(int(width/3.5), 1), .3), width-.3); q = f.p(u, .02); box(q, f.d, y, y+1.5, .45, .45, SAND); urn(q[0], q[1], y+1.5, .7, SAND)


def octagon(c, r, turn, y0, y1, col):
    lathe(c, [(r, y0), (r, y1)], 8, col, turn, turn+TAU, .03)


# the pavilions as measured on the straightened photograph (tools/hybrid/termini_nyugati_flat.py): u from the middle of the front, h from the pavement
YELLOW, BAND, STONEC = (.80, .65, .40), (.63, .37, .27), (.83, .77, .62)
SLATEB, ZINC, ROOF, WOOD = (.30, .38, .47), (.66, .68, .69), (.25, .26, .29), (.22, .14, .09)
TILE = (1, 0, 1)      # the photographed piece of wall
INNER, OUTER, MID_U = (-6.2, 6.05), (-11.1, 10.75), -.17
PLINTH = (.66, .60, .48)
TOP = 18.65


def windows(c):
    """the four windows of a corner bay round u = c, on the drawing"""
    return [(c, 1.08, (13.9, 15.75, 16.3), .3), (c, 1.08, (10.4, 12.6), .25), (c, 1.08, (6.35, 8.2), .25), (c, 1.08, (2.6, 4.8), .25)]


def colonette(f, u, e, y0=0., y1=TOP):
    column(f, u, e, y0, y1, .13, SLATEB, SLATEB)
    for y in (2.0, 6.0, 10.2, 14.5, 17.4): slab(f, u-.22, u+.22, y, y+.38, e-.2, e+.2, SLATEB)


def tower(c):
    turn = math.atan2(AX[1], AX[0])+math.pi/8; R = 2.75; ap = R*math.cos(math.pi/8); side = 2*R*math.sin(math.pi/8)
    octagon(c, R, turn, 0, TOP, TILE)
    octagon(c, R-.1, turn, TOP, 26.6, TILE)
    for y, o in ((9.4, .25), (17.9, .4), (26.6, .6)): lathe(c, [(R-.1, y), (R+o*.5, y+.2), (R+o, y+.45), (R+o, y+.65), (R-.2, y+.85)], 8, STONEC, turn, turn+TAU)
    for y in (20.0, 25.6): octagon(c, R-.06, turn, y, y+.35, BAND)
    for k in range(8):
        t = turn+TAU*(k+.5)/8; o = A((math.cos(t), math.sin(t)))
        f = frame(A(c)+o*(ap-.09), o, -side/2, side/2); arch(f, side/2, 22.3, 24.35, .55, STONEC, BAND, .08)
        v = turn+TAU*k/8; q = (c[0]+math.cos(v)*R, c[1]+math.sin(v)*R); box(q, (1, 0), TOP, 27.5, .3, .3, STONEC); urn(q[0], q[1], 27.5, .65, ZINC)
    # the bulbous zinc dome with its round windows, the lantern and the spire
    prof = [(R-.05, 27.4), (R+.12, 28.3), (R+.2, 29.2), (R, 30.2), (R-.5, 31.1), (R-1.25, 32.0), (.75, 32.7), (.55, 33.0)]
    lathe(c, prof, 8, (.53, .56, .59), turn, turn+TAU, .05)
    for k in range(8):
        v = turn+TAU*k/8
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            beam3((c[0]+math.cos(v)*r0, y0, c[1]+math.sin(v)*r0), (c[0]+math.cos(v)*r1, y1, c[1]+math.sin(v)*r1), .18, .18, ZINC)
        t = turn+TAU*(k+.5)/8; o = A((math.cos(t), math.sin(t))); f = frame(A(c)+o*(ap+.04), o, -.6, .6)
        disc(f, .6, 28.9, .42, ZINC, .14); disc(f, .6, 28.9, .24, GLASS, .17)
        slab(f, .1, 1.1, 28.3, 28.55, -.3, .16, ZINC)
    lathe(c, [(.55, 33.0), (.75, 33.5), (.75, 34.5), (.95, 34.6), (.5, 35.4), (.14, 36.2), (.3, 36.6), (.09, 36.9), (.05, 38.7), (.0, 38.9)], 8, ZINC)


def pavilion(pts):
    st = [((A(p)-O) @ AX, (A(p)-O) @ BX) for p in pts]
    s0, s1 = min(s for s, t in st)+.6, max(s for s, t in st)-.6; t0, t1 = min(t for s, t in st)+.6, max(t for s, t in st)-.6
    c = O+AX*(s0+s1)/2+BX*(t0+t1)/2; ds, dt = s1-s0, t1-t0
    front = frame(O+AX*s0+BX*(t0+t1)/2, -AX, -dt/2, dt/2)
    k = dt/(OUTER[1]-OUTER[0]); U = lambda u: (u-OUTER[0])*k      # place on the front of a place on the drawing
    for (a, b), w in (((OUTER[0], INNER[0]), -8.65), ((INNER[1], OUTER[1]), 8.38)):
        S.pane('side', front, U(a), U(b), 0, TOP, a, b, 0, TOP, 0, windows(w))
        S.pane('side', front, U(a), U(b), TOP, 20.1, a, b, TOP, 20.1, -.15)
    # the middle stands back, with the doors and the gallery's three arches let into it
    a, b = INNER
    holes = [(u, 2.4, (.5, 8.0), .35) for u in (-3.78, -.05, 3.7)]+[(u, 2.9, (10.0, 14.5, 15.45), .7) for u in (-3.78, -.05, 3.7)]
    S.pane('mid', front, U(a), U(b), 0, TOP, a, b, 0, TOP, -.8, holes)
    S.pane('mid', front, U(a), U(b), TOP, 20.1, a, b, TOP, 20.1, -.9)
    for u, to in ((a, 1), (b, -1)): quad(front(U(u), 0, 0), front(U(u), 0, -.8), front(U(u), TOP, -.8), front(U(u), TOP, 0), jit(YELLOW, .03), (front.d[0]*to, 0, front.d[1]*to))
    for u in OUTER+INNER: colonette(front, min(max(U(u), .15), dt-.15), .16)
    slab(front, U(a), U(b), 9.8, 10.15, -.8, -.45, STONEC); slab(front, U(a), U(b), TOP-.1, TOP+.12, -.8, -.4, STONEC)
    for x0, x1 in ((0, U(a)), (U(b), dt)): slab(front, x0, x1, TOP-.1, TOP+.12, 0, .4, STONEC)
    for u in OUTER+INNER: q = front.p(min(max(U(u), .3), dt-.3), 0); box(q, front.d, TOP, 20.8, .42, .42, STONEC); urn(q[0], q[1], 20.8, .8, ZINC)
    for x0, x1, e in ((0, U(a), 0), (U(b), dt, 0)): rustic(front, x0, x1, 0, 1.9, PLINTH, e+.2, .48); slab(front, x0, x1, 1.9, 2.1, e, e+.3, SLATEB)
    # the gable with its round window
    ring_ = [(-1.6, TOP), (1.6, TOP), (1.6, 23.5), (0, 25.65), (-1.6, 23.5)]
    S.poly('mid', front, [(U(u+MID_U), h) for u, h in ring_], lambda x, h: (x/k+OUTER[0], h), -.5)
    g = lambda u, h, e: front(U(u+MID_U), h, e)
    for (p, ph), (q, qh) in zip(ring_[1:], ring_[2:]+ring_[:1]):
        quad(g(p, ph, -.5), g(q, qh, -.5), g(q, qh, -1.4), g(p, ph, -1.4), jit(STONEC, .03), (front.d[0]*(p+q), 1, front.d[1]*(p+q)))
    for tri in ((0, 1, 2, 4), (4, 2, 3, 3)): quad(*(g(*ring_[i], -1.4) for i in tri), jit(YELLOW, .03), (-front.o[0], 0, -front.o[1]))
    q = front.p(U(MID_U), -.95); urn(q[0], q[1], 25.65, 1.1, ZINC)
    # the other three faces wear the left corner bay over and over
    for o, mid, width in ((AX, O+AX*s1+BX*(t0+t1)/2, dt), (BX, c+BX*dt/2, ds), (-BX, c-BX*dt/2, ds)):
        f = frame(mid, o, -width/2, width/2); n = max(round(width/4.85), 1); w = width/n; a, b = OUTER[0], INNER[0]
        for i in range(n):
            S.pane('side', f, w*i, w*(i+1), 0, TOP, a, b, 0, TOP, 0, windows(-8.65))
            S.pane('side', f, w*i, w*(i+1), TOP, 20.1, a, b, TOP, 20.1, -.15)
        for i in range(n+1): colonette(f, min(max(w*i, .15), width-.15), .14)
        slab(f, 0, width, TOP-.1, TOP+.12, 0, .35, STONEC); rustic(f, 0, width, 0, 1.9, PLINTH, .2, .48); slab(f, 0, width, 1.9, 2.1, 0, .3, SLATEB)
    mansard(c, AX, BX, ds/2-.8, dt/2-.8, TOP, 8.4, min(ds, dt)*.3, ROOF, 6)
    for u in (-3.6, 3.6):      # zinc dormers beside the gable
        f = frame(O+AX*(s0+1.2)+BX*(t0+t1)/2, -AX, -5, 5); v = 5+u
        slab(f, v-.7, v+.7, 20.0, 21.6, -1.6, 0, ZINC); disc(f, v, 20.8, .42, GLASS, .03); ring(f, v, 21.4, .4, .85, ZINC, .06, 10)
    for e in (-1, 1): q = c+AX*ds*.16+BX*dt*.14*e; box(q, AX, 25.0, 30.5, 1.2, 1.7, BAND); box(q, AX, 30.5, 31.0, 1.6, 2.1, STONEC)


def glass_front():
    """the iron arcade before the glass and the ornaments of the gable"""
    f = frame(O-AX*4.6, -AX, -15.4, 15.4); n = 9; w = 30.8/n
    for i in range(n+1):
        u = w*i
        for e in (0, -4.4): column(f, u, e, 0, 4.0, .17, IRONG, IRONG)
        beam3(f(u, 5.6, 0), f(u, 5.6, -4.5), .25, .5, IRONG)
    for i in range(n):
        u = w*(i+.5); r = w/2-.16; ring(f, u, 3.9, r-.16, r, IRONG, .1, 16, .14); spandrel(f, u, 3.9, r, 5.7, (.27, .34, .34), .02, 16)
        for s in (-1, 1): ring(f, u+s*(r-.42), 5.0, .22, .32, IRONG, .1, 10, .06)
        ring(f, u, 4.95, .2, .3, IRONG, .1, 10, .06)
    slab(f, -.2, 31.0, 5.7, 6.0, -.1, .3, IRONG); slab(f, -.2, 31.0, 6.3, 6.55, -.1, .34, IRONG)
    slab(f, 0, 30.8, 6.0, 6.3, -4.55, .05, (.42, .46, .45))
    for i in range(62): u = (i+.5)*30.8/62; slab(f, u-.05, u+.05, 6.55, 7.05, -.02, .1, IRONG)
    slope = lambda t: 25-11*abs(t)/21.3
    at = lambda t, y: (lambda q: (q[0], y, q[1]))(O+BX*t-AX*.5)
    for k in range(-22, 23):
        t = k*.7; y = slope(t)+.4
        beam3(at(t, y), at(t, y+.75), .12, .12, TIN)
        if k % 4 == 0: q = O+BX*t-AX*.5; urn(q[0], q[1], y+.6, .55, TIN)
    for t0, t1 in ((-15.6, 0), (0, 15.6)): beam3(at(t0, slope(t0)+.55), at(t1, slope(t1)+.55), .3, .3, TIN)
    q = O-AX*.5; box(q, AX, 25.2, 27.0, 1.0, 1.4, TIN); urn(q[0], q[1], 27.0, 1.8, TIN)
    for t in (-15.6, 15.6): q = O+BX*t-AX*.5; box(q, AX, slope(t)-.2, slope(t)+1.6, .9, .9, SAND); urn(q[0], q[1], slope(t)+1.6, 1.3, SAND)


if __name__ == '__main__':
    for p in PAVILIONS: pavilion(p)
    for c in TOWERS: tower(c)
    glass_front()
    m = O-AX*85; save('termini_nyugati_base', [((m[0], m[1], 18), (129, -1422, 19)), ((105, -1395, 14), (108, -1445, 18)), ((62, -1470, 30), (112, -1445, 18))], (129, -1422))
    S.save_panels('termini_nyugati')

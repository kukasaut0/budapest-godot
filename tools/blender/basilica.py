"""St Stephen's Basilica: set out on its mapped parts and dressed after photographs.
  Blender -b --factory-startup -P tools/blender/basilica.py [-- preview_folder]
writes tools/budapest/models/basilica.npz, which landmarks.py puts into the city. a runs from the west front into the church,
s to the south; h is the height above the square."""
import math, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
import stone

stone.STONE, stone.TRIM, stone.SHADE = (.76, .69, .56), (.84, .79, .67), (.63, .56, .45)
STONE, TRIM, SHADE, GLASS = stone.STONE, stone.TRIM, stone.SHADE, stone.GLASS
BASE, COPPER, SEAM, LEAD = (.64, .55, .49), (.27, .35, .31), (.18, .25, .23), (.30, .32, .31)
DARKC = (.23, .27, .27)
GOLD, FRIEZE, DEEP, WHITE = (.74, .57, .20), (.46, .27, .22), (.20, .17, .14), (.86, .83, .76)
MID = np.array((-110.06, -363.18)); A = np.array((.9892, -.1467)); S = np.array((.1467, .9892))
rng = random.Random(4)


def at(a, s): return MID+A*a+S*s


def V3(a, s, h): q = at(a, s); return P(q[0], h, q[1])


def D(a, s): v = A*a+S*s; return (v[0], 0, v[1])


def rect(a0, s0, a1, s1, h0, h1, col, out):
    """an upright face from (a0,s0) to (a1,s1); out as (a, s)"""
    quad(V3(a0, s0, h0), V3(a1, s1, h0), V3(a1, s1, h1), V3(a0, s0, h1), col, D(*out))


def slab(a0, a1, s0, s1, h0, h1, col=TRIM):
    box(at((a0+a1)/2, (s0+s1)/2), A, h0, h1, a1-a0, s1-s0, col)


def statue(p, h, H, col=WHITE):
    lathe((p[0], p[1]), [(H*.17, h), (H*.11, h+H*.45), (H*.15, h+H*.68), (H*.15, h+H*.74), (H*.05, h+H*.8), (H*.09, h+H*.86), (H*.085, h+H*.95), (0, h+H)], 7, col)


def disc(p, d, o, h, r0, r1, col, proud, n=20):
    for i in range(n):
        t0, t1 = TAU*i/n, TAU*(i+1)/n
        def pt(r, t): q = p+d*r*math.cos(t)+o*proud; return P(q[0], h+r*math.sin(t), q[1])
        quad(pt(r0, t0), pt(r1, t0), pt(r1, t1), pt(r0, t1), col, (o[0], 0, o[1]))


def pediment(p, d, o, w, h, rise, depth=.5, fill=STONE, roof=None):
    """a gable over a span w round p; the raking and level mouldings stand out by depth"""
    def pt(x, y, e): q = p+d*x+o*e; return P(q[0], y, q[1])
    f = (o[0], 0, o[1]); W2 = w/2
    quad(pt(-W2, h, .05), pt(W2, h, .05), pt(0, h+rise, .05), pt(0, h+rise, .05), fill, f)
    box(p+o*depth/2, d, h-rise*.09, h, w+.3, depth, TRIM)
    th = max(rise*.11, .18)
    for x in (-1, 1):
        quad(pt(x*W2, h, depth), pt(0, h+rise, depth), pt(0, h+rise+th, depth), pt(x*(W2+th), h, depth), TRIM, f)
        quad(pt(x*(W2+th), h, depth), pt(0, h+rise+th, depth), pt(0, h+rise+th, -.05), pt(x*(W2+th), h, -.05), roof or TRIM, (d[0]*x*.5, 1, d[1]*x*.5))


def pilaster(p, d, o, w, h0, h1, proud=.45, flutes=0):
    box(p+o*(proud/2), d, h0, h0+w*.45, w*1.35, proud+.3, TRIM)
    box(p+o*(proud/2), d, h0+w*.45, h1-w*.9, w, proud, TRIM, False)
    for i in range(flutes):
        x = w*(-.5+(i+.5)/flutes)*.9; box(p+d*x+o*(proud+.01), d, h0+w*.7, h1-w*1.15, w/flutes*.35, .04, SHADE, False)
    for k, e in enumerate((1.05, 1.2, 1.35)): box(p+o*(proud/2), d, h1-w*.9+k*w*.25, h1-w*.9+(k+1)*w*.25, w*e, proud+.1*k, TRIM if k != 1 else SHADE)
    box(p+o*(proud/2), d, h1-w*.15, h1, w*1.5, proud+.35, TRIM)


def balustrade(a, b, o, h, figures=0):
    a, b, o = np.array(a), np.array(b), np.array(o); d = b-a; L = np.linalg.norm(d)
    if L < .6: return
    d = d/L; m = (a+b)/2-o*.15
    box(m, d, h, h+.25, L+.2, .5, TRIM); box(m, d, h+1.1, h+1.32, L+.2, .46, TRIM)
    n = max(int(L/.62), 1)
    for i in range(n):
        p = a+d*(i+.5)*L/n-o*.15
        if i % 8 == 0: box(p, d, h+.25, h+1.1, .55, .46, TRIM, False)
        else: box(p, d, h+.25, h+1.1, .2, .2, TRIM, False)
    for i in range(figures): statue(a+d*(i+.5)*L/figures-o*.15, h+1.32, 2.6)


def cornice_run(a, b, o, h, out=.7, th=.8):
    a, b, o = np.array(a), np.array(b), np.array(o); d = b-a; L = np.linalg.norm(d); d /= L; m = (a+b)/2
    box(m+o*out*.3, d, h-th*.45, h, L+out*.6, out*.6+.1, TRIM)
    box(m+o*out*.5, d, h, h+th*.55, L+out*1.6, out+.1, TRIM)
    for i in range(int(L/.75)): box(a+d*(i+.5)*L/int(L/.75)+o*out*.65, d, h-th*.4, h, .3, out*.4, SHADE, False)


def aedicule(p, d, o, h, w, H, niche=False):
    """a window in a frame with half columns and a gable; niche: a figure stands in it"""
    if niche:
        flat_arch(p, d, o, w, h, h+H-w/2, DEEP, .05); archivolt(p, d, o, w, h+H-w/2, .25, .14); statue(p+o*.3, h+.15, H*.82)
    else: window(p, d, o, w, h, H, .06)
    for x in (-1, 1): column(p+d*x*(w/2+.55)+o*.3, h-.1, h+H+.35, .2)
    box(p+o*.3, d, h+H+.35, h+H+.75, w+1.7, .7, TRIM); box(p+o*.35, d, h-.45, h-.1, w+1.8, .8, TRIM)
    pediment(p, d, o, w+1.8, h+H+.75, .85, .6)


def stretch(a, b, o):
    """one stretch of the low outer wall, 0 to 25"""
    a, b, o = np.array(a, float), np.array(b, float), np.array(o, float); d = b-a; L = np.linalg.norm(d)
    if L < .3: return
    d /= L; out = (o[0], o[1])
    seg_wall(a, b, -2, 3.4, out, BASE, 2.4, .9); box((a+b)/2+o*.15, d, 3.4, 3.8, L+.3, .4, TRIM)
    seg_wall(a, b, 3.8, 23, out, STONE, 2.6, 1.2)
    n = int(L/5.2)
    if n:
        for i in range(n+1): pilaster(a+d*min(max(L*i/n, .5), L-.5), d, o, .9, 3.8, 21.6, .3)
        for i in range(n):
            p = a+d*L*(i+.5)/n
            aedicule(p, d, o, 6.6, 1.7, 4.4); window(p, d, o, 1.5, 15.4, 3.6, .06)
            box(p+o*.1, d, 1.0, 2.4, 1.2, .2, GLASS, False)
    elif L > 2.4: window((a+b)/2, d, o, 1.1, 7.2, 3.0, .06); window((a+b)/2, d, o, 1.1, 15.4, 3.2, .06)
    seg_wall(a, b, 23, 25, out, TRIM, 3.0, 1.0); cornice_run(a, b, o, 23.6)
    balustrade(a+o*.35, b+o*.35, o, 25)


# ------------------------------------------------------------ the low walls and their flat roof
SOUTH = [(61.3, 21.9), (61.3, 24.0), (54.8, 24.0), (54.8, 26.8), (46.4, 26.9), (46.4, 28.3), (18.5, 28.3), (18.5, 27.0), (9.3, 27.0), (9.3, 24.1), (5.4, 24.1)]
for side, pts in ((1, SOUTH), (-1, SOUTH)):
    for (a0, s0), (a1, s1) in zip(pts, pts[1:]):
        p, q = at(a0, s0*side), at(a1, s1*side)
        o = A*(s1-s0)-S*(a1-a0)*side if False else None
        v = q-p; o = np.array((v[1], -v[0]))/np.linalg.norm(v)
        if np.dot(o, (p+q)/2-at(33, 0)) < 0: o = -o
        if (a0, a1) == (46.4, 18.5):      # the end of the transept: giant pilasters, one great half-round window, a side door
            seg_wall(p, q, -2, 3.4, (o[0], o[1]), BASE, 2.4, .9); seg_wall(p, q, 3.4, 25, (o[0], o[1]), STONE, 2.6, 1.1); m = (p+q)/2; d = (q-p)/np.linalg.norm(q-p); box(m+o*.1, d, 3.3, 3.8, 28.2, .5, TRIM)
            for x in (-12.7, -8.4, 8.4, 12.7): pilaster(m+d*x, d, o, 2.1, 3.4, 24.2, .6, 5)
            for x in (-10.5, 10.5):
                flat_arch(m+d*x, d, o, 1.5, 8.0, 11.4, GLASS, .05, 10); archivolt(m+d*x, d, o, 1.5, 11.4, .3, .15); pediment(m+d*x, d, o, 3.2, 13.6, .9, .4); box(m+d*x+o*.15, d, 7.5, 7.9, 2.6, .4, TRIM)
                for y in (-.5, .5): window(m+d*(x+y), d, o, .7, 17.8, 1.9, .05, False)
            box(m+o*.1, d, 15.9, 16.5, 14.5, .5, TRIM); archivolt(m, d, o, 10.6, 16.8, .5, .35, TRIM, 24)
            box(m+o*.5, d, 0, 7.4, 4.6, 1.2, STONE); flat_arch(m+o*1.1, d, o, 2.0, .3, 4.6, DEEP, .05, 12); archivolt(m+o*1.1, d, o, 2.0, 4.6, .35, .15); pediment(m+o*1.1, d, o, 5.0, 7.4, 1.3, .4)
            box(m+o*.15, d, 24.2, 25.4, 28.0, .5, TRIM); cornice_run(p, q, o, 25.6, .4, .4)
            continue
        stretch(p, q, o)
ARC = [(61.3, -22.1), (65.5, -21.3), (69.6, -19.7), (73.3, -17.4), (76.4, -14.3), (78.9, -10.7), (80.6, -6.7), (81.5, -2.5), (81.5, 1.9), (80.7, 6.3), (79.0, 10.4), (76.5, 14.0), (73.4, 17.1), (69.7, 19.5), (65.6, 21.1), (61.3, 21.9)]
for k in (-1, 1): rect(61.4, k*17.5, 61.4, k*24.0, 3.4, 25, STONE, (1, 0)); rect(61.35, k*21.9, 65, k*21.9, 3.4, 9.4, STONE, (0, k))
floor_poly([tuple(at(a, s)) for a, s in [(5.4, -24.1)]+[(a, -s) for a, s in SOUTH[::-1][1:]]+ARC[1:-1]+SOUTH[:-1]+[(5.4, 24.1)]], 24.9, LEAD)

# ------------------------------------------------------------ the colonnade round the east end
for (a0, s0), (a1, s1) in zip(ARC, ARC[1:]):
    p, q = at(a0, s0), at(a1, s1); v = q-p; L = np.linalg.norm(v); d = v/L; o = np.array((d[1], -d[0]))
    if np.dot(o, (p+q)/2-at(56, 0)) < 0: o = -o
    seg_wall(p, q, -2, 3.4, (o[0], o[1]), BASE, 2.4, .9); seg_wall(p, q, 3.4, 8.6, (o[0], o[1]), STONE, 2.4, .9); box((p+q)/2+o*.1, d, 3.3, 3.8, L+.2, .5, TRIM)
    for x in (-.8, .8): flat_arch((p+q)/2+d*x, d, o, .9, 1.4, 2.5, GLASS, .05, 4)
    box((p+q)/2+o*.15, d, 8.6, 9.4, L+.3, .8, TRIM)
    pi, qi = p-o*2.6, q-o*2.6
    seg_wall(pi, qi, 9.4, 21.4, (o[0], o[1]), SHADE, 2.4, 1.2); window((pi+qi)/2, d, o, 1.7, 10.6, 4.4, .06)
    for x in (-.6, .6): window((pi+qi)/2+d*x, d, o, .8, 17.6, 2.2, .06, False)
    box((pi+qi)/2+o*.2, d, 16.9, 17.4, L*.7, .5, TRIM)
    for f in (.0,): column(p+v*f-o*.6, 9.4, 21.2, .66)
    box((p+q)/2-o*1.1, d, 21.2, 23.2, L+.5, 2.6, STONE); cornice_run(p, q, o, 23.6)
    balustrade(p+o*.35, q+o*.35, o, 24.3)
    statue(p+o*.1, 25.6, 3.0)

# ------------------------------------------------------------ the arms of the cross, 25 to 33, and their gabled roofs
EAVE, RIDGE = 28.4, 33.2      # level with the front's cornice and gable, which hide the roof behind them


def gabled(a0, a1, s0, s1, along_a, windows=True):
    mid_a, mid_s = (a0+a1)/2, (s0+s1)/2
    if along_a: faces = [((a0, s0), (a1, s0), (0, -1)), ((a1, s1), (a0, s1), (0, 1))]
    else: faces = [((a0, s1), (a0, s0), (-1, 0)), ((a1, s0), (a1, s1), (1, 0))]
    for k0, k1, n in faces:
        p, q = at(*k0), at(*k1); v = q-p; L = np.linalg.norm(v); d = v/L; o = A*n[0]+S*n[1]
        seg_wall(p, q, 25, EAVE, (o[0], o[1]), STONE, 2.6, 1.2); cornice_run(p, q, o, EAVE-.4, .5, .6)
        if windows:
            k = int(L/6.5)
            for i in range(k):
                c = p+d*L*(i+.5)/k; window(c, d, o, 1.6, 25.8, 1.5, .06)
    if along_a:
        for side, s in ((-1, s0), (1, s1)):
            quad(V3(a0, s, EAVE), V3(a1, s, EAVE), V3(a1, mid_s, RIDGE), V3(a0, mid_s, RIDGE), COPPER, (S[0]*side*.4, 1, S[1]*side*.4))
            for i in range(int((a1-a0)/2.4)): a = a0+2.4*(i+.5); seam_line(V3(a, s, EAVE+.06), V3(a, mid_s, RIDGE+.06))
        seam_line(V3(a0, mid_s, RIDGE+.1), V3(a1, mid_s, RIDGE+.1), .5)
    else:
        for side, a in ((-1, a0), (1, a1)):
            quad(V3(a, s0, EAVE), V3(a, s1, EAVE), V3(mid_a, s1, RIDGE), V3(mid_a, s0, RIDGE), COPPER, (A[0]*side*.4, 1, A[1]*side*.4))
            for i in range(int((s1-s0)/2.4)): s = s0+2.4*(i+.5); seam_line(V3(a, s, EAVE+.06), V3(mid_a, s, RIDGE+.06))
        seam_line(V3(mid_a, s0, RIDGE+.1), V3(mid_a, s1, RIDGE+.1), .5)


def seam_line(a, b, th=.16, col=SEAM):
    a, b = np.array(a), np.array(b); u = b-a; L = np.linalg.norm(u)
    s = np.cross(u, (0, 1, 0)); s = s/(np.linalg.norm(s)+1e-9)*th/2; t = np.cross(s, u); t = t/(np.linalg.norm(t)+1e-9)*th/2
    for p, q in ((s, t), (t, -s), (-s, -t), (-t, s)): quad(tuple(a+p), tuple(b+p), tuple(b+q), tuple(a+q), col, tuple(p+q))


gabled(-5.5, 59.6, -14.3, 14.3, True)
gabled(18.5, 46.3, -28.3, 28.3, False, False)
for side in (-1, 1):      # the gables closing the two ends of the transept, each with a great half-round window
    o = S*side; c = at(32.4, 28.3*side)
    seg_wall(at(18.5, 28.3*side), at(46.3, 28.3*side), 25, EAVE, (o[0], o[1]), STONE, 2.6, 1.2)
    flat_arch(c, A, o, 8.8, 16.6, 16.8, GLASS, .08, 16); archivolt(c, A, o, 8.8, 16.8, .8, .25, TRIM, 16)
    for x in (-2.2, 0, 2.2): box(c+A*x+o*.14, A, 16.6, 21.0 if not x else 20.4, .28, .12, TRIM)
    pediment(c, A, o, 27.8, EAVE+.3, 4.9, .9, STONE, COPPER)
    for x, h in ((0, EAVE+5.6), (-13.8, EAVE+.4), (13.8, EAVE+.4)): statue(c+A*x+o*.4, h, 3.2)
o = A; c = at(59.6, 0)
quad(V3(59.6, -14.3, 25), V3(59.6, 14.3, 25), V3(59.6, 14.3, EAVE), V3(59.6, -14.3, EAVE), STONE, D(1, 0))
pediment(c, S, o, 28.6, EAVE+.2, 4.8, .7, STONE, COPPER)

# ------------------------------------------------------------ the apse inside the colonnade
C = at(59.6, 0); c = (C[0], C[1])
courses(c, 10.8, 25, 31, 40)
for i in range(7):
    t = math.atan2(A[1], A[0])+(i-3)*.42; p, d, o = on_round(c, 10.82, t); window(p, d, o, 1.8, 26.2, 3.8, .06)
moulding(c, 10.8, 30.8, .7, .8, 40); parapet(c, 11.0, 31.6, 36, .6)
lathe(c, [(11.2, 31.9), (6.0, 33.6), (.1, 34.6)], 40, COPPER, jitter=.035)
for i in range(11):
    p, d, o = on_round(c, 11.6, math.atan2(A[1], A[0])+(i-5)*.3); statue(p, 32.4, 2.4)

# ------------------------------------------------------------ the west front and the towers' square stages: tools/hybrid/basilica_model.py
F, BACK, W0 = -7.4, -1.6, -A
# the steps
for i in range(18):
    h = 3.35*(i+1)/18; slab(F-7.6+i*.4, F, -15.0, 15.0, h-3.35/18 if i else -1, h, (.66, .62, .56) if i % 2 else (.70, .66, .60))
slab(F, BACK, -7.2, 7.2, 1.5, 3.35, (.58, .52, .46))
for side in (-1, 1):
    for a, s in ((F-6.5, 16.2), (F-1.5, 16.2)): lamp(*at(a, side*s), 0)

# ------------------------------------------------------------ the two towers


def square_faces(c, half):
    """(middle of a face, along it, out of it)"""
    for o, d in ((-A, S), (A, -S), (S, A), (-S, -A)):
        yield c+o*half, d, o


def shaft(c, half, h0, h1, col=STONE, course=1.1):
    for p, d, o in square_faces(c, half): seg_wall(p-d*half, p+d*half, h0, h1, (o[0], o[1]), col, 2.2, course)


for side in (-1, 1):      # above the belfry: a round stage with round windows, a dome, its lantern
    c = at(0, side*24.0); cc = (c[0], c[1]); box(c, A, 55.4, 56.0, 7.6, 7.6, TRIM)
    for x in (-1, 1):
        for y in (-1, 1): q = c+A*x*3.3+S*y*3.3; box(q, A, 56.0, 56.7, 1.0, 1.0, TRIM); lathe((q[0], q[1]), [(.2, 56.7), (.45, 57.4), (.3, 58.1), (.38, 58.4), (.05, 59.1)], 8, TRIM)
    courses(cc, 3.15, 55.8, 59.6, 20)
    for i in range(8): p, d, o = on_round(cc, 3.17, TAU*i/8+math.atan2(A[1], A[0])); disc(p, d, o, 58.0, 0, .42, GLASS, .05, 14); disc(p, d, o, 58.0, .42, .6, TRIM, .08, 14)
    lathe(cc, [(3.15, 59.3), (3.35, 59.5), (3.75, 60.0), (3.75, 60.2), (3.3, 60.4), (3.3, 60.8), (3.12, 61.0)], 32, TRIM)
    prof = [(3.1*math.cos(t), 61.0+3.55*math.sin(t)) for t in np.linspace(0, math.acos(1.4/3.1), 9)]; lathe(cc, prof, 32, COPPER, jitter=.02)
    for i in range(8):
        t = TAU*i/8
        for (r0, h0), (r1, h1) in zip(prof, prof[1:]): seam_line(P(cc[0]+math.cos(t)*(r0+.04), h0, cc[1]+math.sin(t)*(r0+.04)), P(cc[0]+math.cos(t)*(r1+.04), h1, cc[1]+math.sin(t)*(r1+.04)), .12)
        if i % 2 == 0: p, d, o = on_round(cc, 2.45, t+math.atan2(A[1], A[0])); disc(p, d, o, 63.2, 0, .3, GLASS, .3, 12); disc(p, d, o, 63.2, .3, .5, GOLD, .32, 12)
    top = prof[-1][1]
    lathe(cc, [(1.35, top-.1), (1.55, top+.5), (1.75, top+1.1), (1.75, top+1.35), (1.2, top+1.4)], 24, DARKC); lathe(cc, [(1.76, top+1.1), (1.8, top+1.22), (1.76, top+1.35)], 24, GOLD)
    lathe(cc, [(.55, top+1.4), (.55, top+4.0)], 10, DEEP)
    for i in range(8): p, d, o = on_round(cc, 1.0, TAU*(i+.5)/8); column(p, top+1.4, top+3.9, .13)
    lathe(cc, [(1.1, top+3.8), (1.5, top+4.1), (1.5, top+4.4), (1.0, top+4.7), (.95, top+5.2), (.6, top+5.9)], 20, DARKC)
    lathe(cc, [(.62, top+5.8), (.6, top+6.2), (.3, top+6.4)], 16, GOLD); lathe(cc, [(.3, top+6.3), (.25, top+6.9)], 10, DARKC); lathe(cc, [(.2, top+6.8), (.5, top+7.6), (.2, top+8.0)], 14, GOLD)
    lathe(cc, [(.2, top+8.0), (.12, top+9.4)], 10, DARKC); lathe(cc, [(.12, top+9.3), (.34, top+9.8), (.3, top+10.3), (0, top+10.7)], 12, GOLD)
    box(c, A, top+10.6, 76.3, .12, .12, GOLD); box(c, S, 75.6, 75.75, 1.1, .12, GOLD)

# ------------------------------------------------------------ the two little turrets by the apse
for side in (-1, 1):
    c = at(58.0, side*20.7); shaft(c, 3.2, 24.9, 30.0); box(c, A, 30.0, 30.8, 7.0, 7.0, TRIM)
    for p, d, o in square_faces(c, 3.2): window(p, d, o, 1.6, 26.0, 3.0, .06)
    cc = (c[0], c[1]); courses(cc, 2.2, 30.8, 35.0, 16)
    for i in range(8):
        p, d, o = on_round(cc, 2.22, TAU*(i+.5)/8); window(p, d, o, .8, 31.4, 2.8, .04, False)
        p, d, o = on_round(cc, 2.6, TAU*i/8); column(p, 30.8, 34.8, .2)
    moulding(cc, 2.3, 34.8, .5, .6, 16)
    lathe(cc, [(2.5*math.cos(t), 35.4+3.2*math.sin(t)) for t in np.linspace(0, math.pi/2, 8)], 16, (.62, .68, .66), jitter=.03)
    finial(cc, 38.9, 1.2)

# ------------------------------------------------------------ the dome
C = at(32.7, 0); c = (C[0], C[1])
shaft(C, 12.8, 25, 35.0, STONE, 1.4); box(C, A, 35.0, 35.6, 26.4, 26.4, TRIM); courses(c, 12.9, 35.6, 40.8, 64, STONE, .9)
lathe(c, [(13.6, 40.8), (13.6, 42.0), (12.4, 42.6)], 64, TRIM)
courses(c, 11.7, 40.8, 54.0, 64, STONE, .9)
face = math.atan2(-A[1], -A[0]); BAY = TAU/16
for i in range(16):
    t = face+BAY*i
    if i % 4 == 2:      # four niches with seated figures stand forward on the diagonals
        p, d, o = on_round(c, 12.3, t); box(p-o*.1, d, 42.0, 54.4, 4.9, 1.6, STONE); q = p+o*.72
        flat_arch(q, d, o, 2.3, 45.4, 49.4, SHADE, .03, 14); archivolt(q, d, o, 2.3, 49.4, .35, .14); statue(q+o*.25, 45.4, 3.9)
        for x in (-1.95, 1.95): box(q+d*x, d, 42.6, 52.4, .75, .3, TRIM); box(q+d*x, d, 51.6, 52.6, 1.0, .5, TRIM)
        box(q-o*.6, d, 52.6, 53.4, 5.3, 1.9, TRIM); box(q-o*.6, d, 54.2, 55.6, 5.9, 2.6, TRIM)
        balustrade(q-d*2.7+o*.5, q+d*2.7+o*.5, o, 55.7)
        for x in (-2.7, 2.7): finial(tuple((q+d*x+o*.4)[:2]), 57.0, 1.5)
        continue
    p, d, o = on_round(c, 11.73, t); window(p, d, o, 2.5, 44.6, 6.6, .07)
    for x in (-.5, .5):
        if (i+(1 if x > 0 else -1)) % 4 == 2: continue
        p, d, o = on_round(c, 12.0, t+BAY*x); box(p, d, 42.6, 52.4, 1.05, .7, TRIM); box(p, d, 51.5, 52.6, 1.4, 1.0, TRIM)
moulding(c, 11.9, 53.2, 1.0, .8, 96); moulding(c, 11.9, 54.4, 1.5, 1.2, 96); parapet(c, 12.7, 55.6, 64, 1.0)
courses(c, 11.2, 55.4, 63.4, 64)
for i in range(16):
    p, d, o = on_round(c, 11.23, face+BAY*i)
    if i % 2 == 0: window(p, d, o, 1.6, 58.8, 2.6, .06); pediment(p+o*.06, d, o, 3.4, 62.6, 1.2, .5)
moulding(c, 11.1, 63.0, .55, .7, 96)
R, H0, H, neck = 10.8, 63.9, 11.6, 3.6
prof = [(R*math.cos(t), H0+H*math.sin(t)) for t in np.linspace(0, math.acos(neck/R), 18)]
lathe(c, prof, 96, COPPER, jitter=.02, cap=False)
for i in range(16):
    t = face+BAY*(i+.5)
    for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
        for x in (-.02, .02):
            seam_line(P(c[0]+math.cos(t+x)*(r0+.08), h0, c[1]+math.sin(t+x)*(r0+.08)), P(c[0]+math.cos(t+x)*(r1+.08), h1, c[1]+math.sin(t+x)*(r1+.08)), .2, SEAM)
    if i % 4 == 0:
        r, y = prof[7]; p, d, o = on_round(c, r+.35, face+BAY*i); box(p-o*.4, d, y-.6, y+2.0, 1.7, 1.6, DARKC); flat_arch(p+o*.4, d, o, .9, y-.2, y+.9, GLASS, .03, 10); pediment(p+o*.42, d, o, 1.9, y+2.0, .6, .3, DARKC, DARKC)
top = prof[-1][1]      # 74.9: the gallery, the lantern, its cap, the gilded spire
lathe(c, [(3.6, top-.4), (3.7, top+.6), (4.6, top+2.2), (4.6, top+2.6), (3.0, top+2.7)], 40, DARKC); parapet(c, 4.5, top+2.6, 32, .3)
lathe(c, [(.55, top+2.6), (.55, top+11.0)], 10, DEEP)
for i in range(8):
    p, d, o = on_round(c, 2.35, TAU*i/8); box(p, d, top+2.6, top+10.6, .55, .7, DARKC); box(p+o*.15, d, top+10.0, top+10.7, 1.0, .9, DARKC); finial((p[0]+o[0]*.5, p[1]+o[1]*.5), top+12.2, 1.6)
    p, d, o = on_round(c, 2.3, TAU*(i+.5)/8); box(p, d, top+9.3, top+10.6, 1.3, .4, DARKC)
lathe(c, [(2.4, top+10.5), (3.1, top+11.3), (3.1, top+11.8), (2.45, top+12.0), (2.35, top+13.1), (1.7, top+14.6), (1.0, top+15.4), (1.05, top+15.7), (.55, top+16.6), (.3, top+17.0)], 28, DARKC)
lathe(c, [(.3, top+16.9), (.62, top+17.6), (.25, top+18.1), (.15, top+19.2), (.32, top+19.6), (.3, top+20.0), (0, top+20.4)], 14, GOLD)
box(C, A, top+20.3, 96.0, .13, .13, GOLD); box(C, S, 95.3, 95.45, 1.0, .13, GOLD)

views = [((*at(-120, -12), 14), (*at(0, 0), 40)), ((*at(-110, 120), 110), (*at(25, 0), 35)),
         ((*at(130, 60), 75), (*at(30, 0), 35)), ((*at(-48, 18), 40), (*at(0, 6), 36))]
save('basilica_base', views, tuple(at(30, 0)))

"""The Museum of Fine Arts on Heroes' Square (Schickedanz and Herzog, 1900-06): blender -b --factory-startup -P tools/blender/fine.py [-- preview_folder]
writes fine_base.npz; tools/hybrid/fine_model.py lays the photographs on it. Heights count from the square and are measured on a photograph whose camera
was solved from the mapped corners and the eight columns: portico 25.3 m, main block 25.2 m to its cornice, raised hall 32 m. The street side and the
back follow one photograph; the roofs behind the front are guessed. Colours (1,0,1) become the photographed rough stone."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *

ROCK = (1., 0., 1.)
import museum
museum.STO, museum.STO2, museum.FRAME = (.61, .56, .46), (.55, .51, .42), (.50, .47, .40)
WALL, BASE, STO, COL, ROOF, BRONZE, BACK = (.57, .51, .39), (.50, .46, .37), (.61, .56, .46), (.62, .57, .46), (.44, .47, .48), (.30, .19, .10), (.60, .52, .39)
GLASSROOF, LEADING, DARK = (.36, .43, .47), (.58, .61, .62), (.10, .11, .13)
M, O = np.array((1649.9, -2032.95)), np.array((.610, .792)); O = O/np.linalg.norm(O); R = np.array((O[1], -O[0]))      # middle of the front, the way it looks, its right as seen from the square
X = lambda u, e: tuple(map(float, M+R*u+O*e))
BLOCK = [(-62.8, -52.8), (-62.6, -109.), (-51.1, -109.), (-51.1, -106.7), (-10.4, -106.6), (-10.3, -112.3), (19.3, -112.2), (19.3, -106.4), (55.4, -106.3), (55.4, -108.5), (66.5, -108.4), (66.3, -52.1)]


def wall(a, b, ring):      # a wall between two points of the plan; its outer side is found from the ring
    return F(X(*a), X(*b), [X(*q) for q in ring])


def ashlar(f, u0, u1, h0, h1, e=0., col=None):      # smooth stone with fine joints
    rect(f, u0, u1, h0, h1, col or WALL, e)
    for h in np.arange(h0+.62, h1-.2, .62): slab(f, u0, u1, h-.02, h+.02, e, e+.012, SHADE_)


SHADE_ = (.55, .50, .40)


def swags(f, u0, u1, y, e=.05):      # garlands
    n = max(int((u1-u0)/2.1), 1); w = (u1-u0)/n
    for i in range(n):
        q = [(u0+w*(i+t), y-.75*4*t*(1-t)) for t in (0, .17, .33, .5, .67, .83, 1)]
        for (a, b), (c, d) in zip(q, q[1:]): beam3(f(a, b, e+.1), f(c, d, e+.1), .26, .2, STO)
        slab(f, u0+w*i-.14, u0+w*i+.14, y-.9, y+.15, e, e+.22, STO)


def top(f, u0, u1, h=25.2):      # entablature, cornice on brackets, balustrade
    slab(f, u0, u1, h-2.3, h-1.6, 0, .3, STO); slab(f, u0, u1, h-1.6, h-.75, 0, .22, WALL); cornice(f, u0, u1, h-.7, 1.0)
    for i in range(int((u1-u0)/.95)): u = u0+(i+.5)*.95; slab(f, u-.16, u+.16, h-.75, h-.42, .2, .85, STO)
    balustrade(f, u0, u1, h+.1, 1.7, STO, .1)


def ground_floor(f, L, bays, h=13.2):
    rect(f, 0, L, 0, 1.6, BASE, .25); slab(f, 0, L, 1.6, 1.8, 0, .35, STO); rect(f, 0, L, 1.8, h, ROCK, .0); slab(f, 0, L, h, h+.45, 0, .4, STO); slab(f, 0, L, h-.35, h, 0, .2, STO)
    for u in bays:
        arch(f, u, 5.2, 8.6, 1.1, DARK, BASE, .02); window(f, u, 2.4, 1.1, 1.2, 0, .1)
        slab(f, u-.3, u+.3, 9.9, 11.0, .1, .5, STO); beam3(f(u, 10.0, .45), f(u, 10.7, .45), .4, .4, STO)


def grand(a, b, ring, rich=True):
    """the street side: rough ground floor, above it tall arched windows with balustrades between half columns"""
    f = wall(a, b, ring); L = f.L
    if L < 3: rect(f, 0, L, 0, 13.2, ROCK); slab(f, 0, L, 13.2, 13.65, 0, .3, STO); ashlar(f, 0, L, 13.65, 25.2); top(f, 0, L); return
    n = max(int(round(L/5.7)), 1); w = L/n; us = [w*(i+.5) for i in range(n)]; ground_floor(f, L, us); ashlar(f, 0, L, 13.65, 25.2)
    for u in us:
        arch(f, u, 15.0, 18.6, 1.25, DARK, STO, .05); balustrade(f, u-1.7, u+1.7, 13.7, 1.15, STO, .45)
        for s in (-1.75, 1.75): column(f, u+s, .2, 14.8, 18.5, .17, COL, STO); slab(f, u+s-.3, u+s+.3, 18.5, 18.8, 0, .4, STO)
        swags(f, u-w/2+.75, u+w/2-.75, 22.3)
    for i in range(n+1):
        u = min(max(w*i, .6), L-.6); slab(f, u-.75, u+.75, 13.65, 14.3, 0, .75, STO)
        column(f, u, .15, 14.3, 22.9, .5, COL, STO) if rich else slab(f, u-.5, u+.5, 14.3, 22.9, 0, .22, COL)
    top(f, 0, L)


def glass_hip(u0, u1, e0, e1, y, rise, along_u=True):      # a hipped glass roof with its bars
    if along_u: hw = abs(e1-e0)/2; m = (e0+e1)/2; A_, B_ = (u0+hw*.8, m), (u1-hw*.8, m)
    else: hw = abs(u1-u0)/2; m = (u0+u1)/2; A_, B_ = (m, e1-hw*.8*np.sign(e1-e0)), (m, e0+hw*.8*np.sign(e1-e0))
    pt = lambda q, h: (X(*q)[0], h, X(*q)[1]); C = [(u0, e0), (u1, e0), (u1, e1), (u0, e1)]
    faces = [(C[0], C[1], B_, A_), (C[2], C[3], A_, B_), (C[1], C[2], B_, B_), (C[3], C[0], A_, A_)] if along_u else [(C[1], C[2], A_, B_), (C[3], C[0], B_, A_), (C[0], C[1], B_, B_), (C[2], C[3], A_, A_)]
    for a, b, c, d in faces:
        quad(pt(a, y), pt(b, y), pt(c, y+rise), pt(d, y+rise), jit(GLASSROOF, .03), (0, 1, 0)); a, b, c, d = map(np.array, (a, b, c, d)); L = np.hypot(*(b-a)); n = max(int(L/1.1), 1)
        for i in range(n+1):      # bars run straight up the slope until they meet the hip
            t = i/n; p = a+(b-a)*t; q0 = d+(c-d)*min(max(((p-d)@(b-a))/max((c-d)@(b-a), 1e-6), 0), 1) if np.hypot(*(c-d)) > .01 else d; g = (b-a)/L; tt = p@g; lo, hi = sorted((d@g, c@g))
            k = 1. if lo <= tt <= hi else (abs(tt-(a@g))/max(abs(lo-(a@g)), 1e-6) if tt < lo else abs(tt-(b@g))/max(abs(hi-(b@g)), 1e-6)); foot = np.array(((d-a)-g*((d-a)@g))); z = p+foot*min(k, 1)
            if k > .03: beam3(tuple(np.array(pt(p, y))+(0, .05, 0)), tuple(np.array(pt(z, y+rise*min(k, 1)))+(0, .05, 0)), .09, .09, LEADING)
        beam3(pt(d, y+rise), pt(a, y), .18, .18, LEADING); beam3(pt(c, y+rise), pt(b, y), .18, .18, LEADING); beam3(pt(a, y), pt(b, y), .3, .5, LEADING)
    if np.hypot(*(np.array(A_)-B_)) > .1: beam3(pt(A_, y+rise+.1), pt(B_, y+rise+.1), .5, .4, LEADING)


def flat(pts, y, col=ROOF): roof([[X(*q) for q in pts]], y, col)


def block():
    n = len(BLOCK)
    for i in range(n-1):
        a, b = BLOCK[i], BLOCK[i+1]; grand(a, b, BLOCK, rich=i in (0, 3, 5, 7, 10, 2, 8))
    # towards the square: the end bays with their half columns, between them a blank wall with niches and garlands
    for u0, u1 in ((-62.8, -49.3), (49.3, 66.3)): grand((u0, -52.8), (u1, -52.5), BLOCK)
    for u0, u1 in ((-49.3, -18.3), (18.5, 49.3)):
        f = wall((u0, -53.), (u1, -53.), BLOCK); L = f.L; ashlar(f, 0, L, 8., 25.2); top(f, 0, L); n = 6; w = L/n
        for i in range(n):
            u = w*(i+.5); arch(f, u, 14.8, 18.0, 1.25, WALL, STO, .02); rect(f, u-1.2, u+1.2, 14.8, 18.0, WALL, .12); lathe_shell(f, u, 18.0, 1.15)
            for s in (-w/2+.35, w/2-.35): slab(f, u+s-.33, u+s+.33, 14.6, 22.6, 0, .16, STO)
            swags(f, u-w/2+.75, u+w/2-.75, 22.2)
        slab(f, 0, L, 14.3, 14.6, 0, .3, STO); slab(f, 0, L, 20.6, 20.8, 0, .12, STO)
    flat(BLOCK, 25.25); glass_hip(-59, -20, -56, -74, 25.4, 5.1); glass_hip(20, 62.5, -56, -74, 25.4, 5.1); glass_hip(-59, -14, -88, -104, 25.4, 4.6); glass_hip(23, 62.5, -88, -104, 25.4, 4.6)


def lathe_shell(f, u, y, r):      # the shell in the head of a blank arch
    for k in range(12): t0, t1 = math.pi*k/12, math.pi*(k+1)/12; quad(f(u, y, .1), f(u, y, .1), f(u-r*1.1*math.cos(t0), y+r*1.1*math.sin(t0), .1), f(u-r*1.1*math.cos(t1), y+r*1.1*math.sin(t1), .1), jit(WALL, .02), up(f))
    for k in range(9): t = math.pi*(k+.5)/9; beam3(f(u, y+.1, .12), f(u-r*.95*math.cos(t), y+r*.95*math.sin(t), .12), .16, .14, STO)


def raised():
    """the hall behind the portico, its gallery of short pillars over the gable; its walls stand on the lower roofs"""
    ring = [(-18.3, -34.), (18.5, -34.), (18.5, -92.), (-18.3, -92.)]; hc = 30.6
    for a, b in zip(ring, ring[1:]+ring[:1]):
        f = wall(a, b, ring); L = f.L; front = a[1] == b[1] == -34.
        ashlar(f, 0, L, 12., hc+.4); slab(f, 0, L, hc-1.9, hc-1.7, 0, .18, STO); cornice(f, 0, L, hc-.55, 1.25); slab(f, 0, L, hc+.3, hc+1.7, -.6, -.1, WALL); slab(f, 0, L, hc+1.7, hc+1.95, -.75, .05, STO)
        for i in range(int(L/.95)): u = (i+.5)*.95; slab(f, u-.16, u+.16, hc-.85, hc-.5, .1, .95, STO)
        if front:
            rect(f, 5.6, L-5.6, 24.4, 28.5, BACK, .01); slab(f, 5.3, L-5.3, 28.5, 28.8, 0, .4, STO); slab(f, 5.3, L-5.3, 24.0, 24.4, 0, .4, STO); m = 12; w = (L-11.2)/m
            for i in range(m+1): u = 5.6+w*i; slab(f, u-.34, u+.34, 24.4, 28.2, 0, .5, COL); slab(f, u-.45, u+.45, 28.2, 28.5, 0, .55, STO)
            for i in range(m): u = 5.6+w*(i+.5); rect(f, u-.45, u+.45, 25.6, 28.0, GLASS, .06)
        else:
            for i in range(int(L/6)): u = L*(i+.5)/int(L/6); window(f, u, 26.4, 1.3, 1.9, 0, .1)
    flat(ring, hc+1.2); glass_hip(-10.6, 10.8, -37., -74., hc+1.7, 3.9, False)
    ring = [(-9.6, -92.), (-9.6, -111.2), (18.6, -111.1), (18.6, -92.)]      # the attic over the middle of the back
    for a, b in zip(ring, ring[1:]):
        f = wall(a, b, ring); L = f.L; ashlar(f, 0, L, 25.2, 31.4); cornice(f, 0, L, 30.6, .9); slab(f, 0, L, 31.2, 32., -.5, 0, WALL); n = max(int(L/5.7), 1)
        for i in range(n): u = L*(i+.5)/n; window(f, u, 27.2, 1.3, 1.7, 0, .15); beam3(f(u-1.1, 29.4, .3), f(u, 29.95, .3), .3, .2, STO); beam3(f(u+1.1, 29.4, .3), f(u, 29.95, .3), .3, .2, STO)
    flat(ring, 31.3)


def pediment_(f, u0, u1, y0, y1, e, back, inner, roofcol=ROOF):
    """cornice and gable; the field inside is left to the caller"""
    c = (u0+u1)/2; slab(f, u0, u1, y0-.55, y0, e-1.2, e, STO)
    for i in range(int((u1-u0)/.72)): u = u0+(i+.5)*.72; slab(f, u-.17, u+.17, y0-.85, y0-.55, e-1.1, e-.15, STO)
    for s, u in ((-1, u0), (1, u1)):
        quad(f(u, y0-.05, e), f(u, y0+.12, e), f(c, y1, e), f(c, y1-.62, e), STO, up(f)); quad(f(u, y0-.05, e), f(c, y1-.62, e), f(c, y1-.62, e-1.), f(u, y0-.05, e-1.), SHADE_, (0, -1, 0))
        quad(f(u, y0+.12, e), f(c, y1, e), f(c, y1, back), f(u, y0+.12, back), jit(roofcol, .02), (0, 1, 0)); beam3(f(u+(c-u)*.05, y0-.12+(y1-y0)*.05, e-.2), f(c, y1-.75, e-.2), .22, .3, STO)
        for k in range(1, int(abs(back-e)/1.5)): beam3(f(u, y0+.16, e-k*1.5), f(c, y1+.05, e-k*1.5), .07, .08, LEADING)
        slab(f, min(u, u-s*1.), max(u, u-s*1.), y0-.6, y0+.1, back, e, STO)
        slab(f, min(u-s*.95, u-s*1.5), max(u-s*.95, u-s*1.5), y0-3.5, y0-.5, back, e-1., WALL)


def corinthian(f, u, e, y0, y1, r):
    """fluted shaft, two rows of leaves and the volutes"""
    p = f.p(u, e); c = np.array((float(p[0]), float(p[1]))); yc = y1-r*2.35; box(tuple(c), f.d, y0, y0+r*.4, r*2.7, r*2.7, COL)
    lathe(tuple(c), [(r*1.32, y0+r*.4), (r*1.36, y0+r*.6), (r*1.12, y0+r*.75), (r*1.22, y0+r*.95), (r, y0+r*1.15)], 24, COL); n = 48; rows = [(y0+r*1.15, 1.), (y0+(yc-y0)*.4, .99), (y0+(yc-y0)*.75, .93), (yc, .86)]
    for (h0, k0), (h1, k1) in zip(rows, rows[1:]):
        for i in range(n):
            a0, a1 = math.tau*i/n, math.tau*(i+1)/n; g = lambda j: 1. if j % 2 == 0 else .91; q = lambda a, h, k: (float(c[0]+r*k*math.cos(a)), h, float(c[1]+r*k*math.sin(a)))
            quad(q(a0, h0, k0*g(i)), q(a1, h0, k0*g(i+1)), q(a1, h1, k1*g(i+1)), q(a0, h1, k1*g(i)), COL, (math.cos((a0+a1)/2), 0, math.sin((a0+a1)/2)))
    lathe(tuple(c), [(r*.95, yc), (r*.95, yc+r*.12), (r*.84, yc+r*.18), (r*.86, yc+r*1.2), (r*1.15, y1-r*.35)], 20, STO)
    for row, (h, l, m) in enumerate(((yc+r*.15, r*.85, 8), (yc+r*.7, r*.95, 8))):
        for i in range(m):
            a = math.tau*(i+.5*row)/m; d = np.array((math.cos(a), math.sin(a))); t = np.array((-d[1], d[0])); w = r*.27
            L_ = [(.88, 0, 1.), (.95, .45, 1.15), (1.05, .8, .9), (1.24, 1., .5), (1.27, .85, .2)]
            for (k0, v0, w0), (k1, v1, w1) in zip(L_, L_[1:]): quad(*[(float(x[0]), y, float(x[1])) for x, y in ((c+d*r*k0-t*w*w0, h+l*v0), (c+d*r*k0+t*w*w0, h+l*v0), (c+d*r*k1+t*w*w1, h+l*v1), (c+d*r*k1-t*w*w1, h+l*v1))], jit(STO, .04), (d[0], .2, d[1]))
    for i in range(4):
        a = math.atan2(f.d[1], f.d[0])+math.pi/4+i*math.pi/2; d = np.array((math.cos(a), math.sin(a)))
        for k in range(8): b0, b1 = math.tau*k/8, math.tau*(k+1)/8; v = lambda b: tuple(map(float, (c[0]+d[0]*(r*1.28+r*.2*math.cos(b)), y1-r*.58+r*.2*math.sin(b), c[1]+d[1]*(r*1.28+r*.2*math.cos(b))))); beam3(v(b0), v(b1), r*.2, r*.12, STO)
    box(tuple(c), f.d, y1-r*.32, y1, r*2.75, r*2.75, COL)


def portico():
    f = wall((-15.4, 0), (15.4, 0), [(-15.4, 0), (15.4, 0), (15.4, -34), (-15.4, -34)]); L = f.L; m = L/2; F0 = 3.43
    slab(f, .3, L-.3, 0, F0, -34, -2.6, BASE); us = [m+(i-3.5)*4.075 for i in range(8)]
    slab(f, .2, L-.2, F0-.3, F0, -14.4, -.4, STO)
    for u0, u1 in ((-1.0, 1.6), (L-1.6, L+1.0)): slab(f, u0, u1, 0, F0-.1, -4., 8.2, BASE); slab(f, u0-.15, u1+.15, F0-.1, F0+.2, -4., 8.4, STO); slab(f, u0-.1, u1+.1, 0, .6, -4., 8.35, STO)
    for i in range(20): slab(f, 1.6, L-1.6, 0, F0*(20-i)/20-.02, -.6+i*.42-.02, -.6+(i+1)*.42, STO if i % 2 else COL)
    for u in us: corinthian(f, u, -1.4, F0, 17.63, .74)
    for u in (us[0], us[1], us[6], us[7]): corinthian(f, u, -5.5, F0, 17.63, .74)
    rect(f, .5, L-.5, F0, 17.7, BACK, -13.8)
    for h in np.arange(F0+.9, 17.4, .9): slab(f, .5, L-.5, h-.03, h+.03, -13.8, -13.77, SHADE_)
    rect(f, m-1.7, m+1.7, F0, 10.6, BRONZE, -13.6); slab(f, m-.05, m+.05, F0, 10.6, -13.6, -13.5, DARK); slab(f, m-2.6, m-1.7, F0, 11.2, -13.8, -13.3, STO); slab(f, m+1.7, m+2.6, F0, 11.2, -13.8, -13.3, STO); slab(f, m-3.0, m+3.0, 11.2, 12.3, -13.8, -12.9, STO)
    for i in range(3):
        for s in (-1, 1): slab(f, m+s*.85-.6, m+s*.85+.6, F0+.6+i*2.2, F0+2.4+i*2.2, -13.6, -13.5, (.36, .23, .12))
    for u in us[1:-1]: slab(f, u-.7, u+.7, F0, 17.63, -13.8, -13.5, COL); slab(f, u-.8, u+.8, 16.4, 17.63, -13.8, -13.4, STO)
    for u0, u1 in ((.6, 2.3), (L-2.3, L-.6)): slab(f, u0, u1, F0, 17.63, -34, -9.5, WALL); slab(f, u0-.1, u1+.1, 16.2, 17.63, -34, -9.4, STO); slab(f, u0-.12, u1+.12, F0, F0+.7, -34, -9.4, STO)
    quad(f(.7, 17.9, -14), f(L-.7, 17.9, -14), f(L-.7, 17.9, -.8), f(.7, 17.9, -.8), jit(BASE, .02), (0, -1, 0))      # the coffered ceiling
    for u in us: slab(f, u-.4, u+.4, 17.63, 17.95, -13.8, -2.2, STO)
    for e in (-4.5, -7.5, -10.5): slab(f, .8, L-.8, 17.7, 17.95, e-.3, e+.3, STO)
    slab(f, .85, L-.8, 17.63, 20.5, -2.1, -.72, WALL)
    pediment_(f, -.2, L+.2, 21.2, 25.3, .3, -34., None); rect(f, .9, L-.9, 20.4, 21.2, WALL, -.75)
    fld = [f(1.2, 21.2, -1.02), f(L-1.2, 21.2, -1.02), f(m, 24.9, -1.02)]; quad(fld[0], fld[1], fld[2], fld[2], BACK, up(f)); beam3(f(m, 25.2, -.6), f(m, 28.6, -.6), .09, .09, LEADING)


def wing(u0, u1):
    """the low colonnade beside the portico with its glass roof, and the lower roofs behind it"""
    r = [(u0, -14.5), (u1, -14.5), (u1, -53), (u0, -53)]; f = wall(r[0], r[1], r); L = f.L
    slab(f, 0, L, 0, 3.45, -3.6, .35, BASE); slab(f, 0, L, 0, .7, 0, .6, STO); slab(f, 0, L, 3.45, 3.77, -3.6, .5, STO); rect(f, 0, L, 3.77, 10.6, BACK, -3.4); n = 7
    for h in np.arange(4.6, 10.4, .8): slab(f, 0, L, h-.025, h+.025, -3.4, -3.37, SHADE_)
    for i in range(n): u = .7+(L-1.4)*i/(n-1); corinthian(f, u, -.3, 3.77, 10.48, .36); slab(f, u-.35, u+.35, 3.77, 10.48, -3.4, -3.15, COL)
    slab(f, 0, L, 10.48, 11.7, -.75, .1, WALL); slab(f, 0, L, 11.05, 11.15, .1, .18, STO); cornice(f, 0, L, 11.75, .75); rect(f, 0, L, 10.6, 12.2, WALL, -3.4)
    quad(f(0, 12.4, .6), f(L, 12.4, .6), f(L, 14.5, -5.5), f(0, 14.5, -5.5), jit(GLASSROOF, .02), (0, 1, 0))
    for i in range(int(L/1.05)+1): beam3(f(i*1.05, 12.45, .6), f(i*1.05, 14.55, -5.5), .09, .09, LEADING)
    quad(f(0, 14.5, -5.5), f(L, 14.5, -5.5), f(L, 14.5, -38.5), f(0, 14.5, -38.5), jit(ROOF, .02), (0, 1, 0)); glass_hip(u0+3, u1-3, -24, -49, 14.6, 2.6)


def temple(u0, u1, e0):
    """the end of each wing: a small temple front of four columns, a long gabled roof back to the main block"""
    r = [(u0, e0), (u1, e0), (u1, -53), (u0, -53)]; f = wall(r[0], r[1], r); L = f.L; m = L/2; s = L/17.4
    slab(f, -.1, L+.1, 0, 3.45, -44, .1, BASE); slab(f, -.2, L+.2, 0, .7, -44, .4, STO); slab(f, -.15, L+.15, 3.45, 3.77, -44, .3, STO)
    for u in (-1.5, -.5, .5, 1.5): corinthian(f, m+u*3.25*s, -.75, 3.77, 14.44, .5)
    for a, b in ((.3, 2.6), (L-2.6, L-.3)): slab(f, a, b, 3.77, 14.44, -4.2, -.2, WALL); slab(f, a-.1, b+.1, 13.4, 14.44, -4.3, -.1, STO); slab(f, a-.1, b+.1, 3.77, 4.4, -4.3, -.1, STO)
    rect(f, 0, L, 3.77, 14.6, BACK, -4.); rect(f, m-1.2, m+1.2, 3.77, 9.4, BRONZE, -3.9); slab(f, m-1.9, m+1.9, 9.4, 10.2, -4., -3.5, STO)
    for u in (-2, 2): window(f, m+u*3.25*s*.99, 5.4, 1.3, 3.2, -3.98, .1)
    slab(f, .2, L-.2, 14.44, 16.4, -4.1, -.25, WALL); slab(f, .1, L-.1, 15.2, 15.35, -.25, -.12, STO)
    pediment_(f, -.6, L+.6, 17., 19.3, .5, -(e0+44.), None); quad(f(.5, 17., -.4), f(L-.5, 17., -.4), f(m, 19., -.4), f(m, 19., -.4), jit(WALL, .02), up(f))
    for u, y in ((m, 19.3), (-.2, 17.1), (L+.2, 17.1)):      # palmettes
        for t in (-.7, -.35, 0, .35, .7): beam3(f(u, y, -.2), f(u+math.sin(t)*.85, y+.3+math.cos(t)*(1.1 if u == m else .8), -.2), .24, .18, LEADING)
    for a, b in (((u0, e0), (u0, -53.)), ((u1, e0), (u1, -53.))):      # the long sides
        g = wall(a, b, r); G = g.L; ashlar(g, 0, G, 3.77, 16.4); n = int(G/4.6); slab(g, 0, G, 14.44, 14.7, 0, .15, STO)
        outer = abs(a[0]) > 45
        for i in range(n):
            u = G*(i+.5)/n
            if outer: window(g, u, 6.2, 1.6, 4.2, 0, .15); beam3(g(u-1.3, 10.9, .3), g(u, 11.6, .3), .3, .25, STO); beam3(g(u+1.3, 10.9, .3), g(u, 11.6, .3), .3, .25, STO)
        for i in range(n+1): u = min(max(G*i/n, .5), G-.5); slab(g, u-.45, u+.45, 3.77, 14.44, 0, .2, COL)
    flat([(u0, -42.7), (u1, -42.7), (u1, -53), (u0, -53)], 16.4)


if __name__ == '__main__':
    block(); raised(); portico(); wing(-35.8, -14.9); wing(14.9, 34.5); temple(-53.1, -35.8, -8.7); temple(34.5, 52., -10.3)
    P_ = lambda u, e, h: X(u, e)+(h,)
    save('fine_base', views=[(P_(-43, 100, 6), P_(0, -20, 14)), (P_(-70, 60, 60), P_(0, -45, 12)), (P_(95, -150, 30), P_(20, -90, 12))], centre=tuple(map(float, M)))

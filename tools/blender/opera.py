"""The Opera House (Ybl, Andrássy út): set out on its mapped outline and dressed after photographs.
  Blender -b --factory-startup -P tools/blender/opera.py [-- preview_folder]
writes tools/budapest/models/opera_base.npz: the long sides, roofs and figures; the front, its flanks and the porch come from photographs (tools/hybrid/opera_model.py),
which also moves the heights used here to the measured ones. u runs along the front to the north-east,
e out of the front towards the avenue (the house lies at negative e); h is the height above the pavement."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
import stone

stone.STONE, stone.TRIM, stone.SHADE = (.75, .68, .54), (.83, .77, .63), (.59, .52, .40)
STONE, TRIM, SHADE, GLASS = stone.STONE, stone.TRIM, stone.SHADE, stone.GLASS
BASE, SLATE, RIB, LEAD = (.62, .57, .48), (.24, .27, .31), (.55, .58, .60), (.34, .36, .37)
WHITE, BRONZE, DEEP, DOOR = (.84, .81, .73), (.10, .13, .11), (.22, .19, .15), (.24, .14, .08)
MID = np.array((276.5, -552.)); U = np.array((41., -35.)); U /= np.linalg.norm(U); E = np.array((-U[1], U[0]))


WALLC = (1., 0., 1.)      # opera_model.py lays the photographed stone on this


def at(u, e): return MID+U*u+E*e


def V3(u, e, h): q = at(u, e); return P(q[0], h, q[1])


def D(u, e): v = U*u+E*e; return (v[0], 0, v[1])


def statue(p, h, H, col=WHITE):
    lathe((p[0], p[1]), [(H*.17, h), (H*.11, h+H*.45), (H*.15, h+H*.68), (H*.15, h+H*.74), (H*.05, h+H*.8), (H*.09, h+H*.86), (H*.085, h+H*.95), (0, h+H)], 7, col)


def seated(p, o, h, col=WHITE):
    d = np.array((-o[1], o[0]))
    box(p, d, h, h+.9, 1.5, 1.3, col); box(p+o*.75, d, h, h+.9, 1.0, .6, col); statue(p-o*.1, h+.7, 2.2, col)


def sphinx(p, o, h):
    d = np.array((-o[1], o[0]))
    box(p, d, h, h+1.0, 1.3, 2.8, TRIM); box(p, o, h+1.0, h+1.6, 2.2, .8, WHITE); box(p+o*.8, d, h+1.3, h+2.3, .65, .6, WHITE); statue(p+o*.8, h+1.9, 1.0)


def cornice_run(a, b, o, h, out=.7, th=.8, teeth=True):
    d = b-a; L = np.linalg.norm(d); d = d/L; m = (a+b)/2
    box(m+o*out*.3, d, h-th*.45, h, L+out*.6, out*.6+.1, TRIM)
    box(m+o*out*.5, d, h, h+th*.55, L+out*1.6, out+.1, TRIM)
    if teeth:
        n = int(L/.7)
        for i in range(n): box(a+d*(i+.5)*L/n+o*out*.65, d, h-th*.42, h, .28, out*.4, SHADE, False)


def balustrade(a, b, o, h, figures=0, urns=True):
    d = b-a; L = np.linalg.norm(d)
    if L < .6: return
    d = d/L; m = (a+b)/2-o*.15
    box(m, d, h, h+.22, L+.2, .5, TRIM); box(m, d, h+1.05, h+1.27, L+.2, .46, TRIM)
    n = max(int(L/.55), 1)
    for i in range(n):
        p = a+d*(i+.5)*L/n-o*.15
        if i % 9 == 0: box(p, d, h+.22, h+1.05, .55, .46, TRIM, False)
        else: box(p, d, h+.22, h+1.05, .18, .18, TRIM, False)
    for i in range(figures):
        p = a+d*(i+.5)*L/figures-o*.15; box(p, d, h+1.27, h+1.8, .9, .7, TRIM); statue(p, h+1.8, 2.7)
    if urns:
        for p in (a+d*.35-o*.15, b-d*.35-o*.15): box(p, d, h, h+1.6, .75, .7, TRIM); finial((p[0], p[1]), h+1.9, 1.0)


def pediment(p, d, o, w, h, rise, depth=.45):
    def pt(x, y, e): q = p+d*x+o*e; return P(q[0], y, q[1])
    f = (o[0], 0, o[1]); W = w/2
    quad(pt(-W, h, .05), pt(W, h, .05), pt(0, h+rise, .05), pt(0, h+rise, .05), STONE, f)
    box(p+o*depth/2, d, h-.18, h, w+.2, depth, TRIM)
    for x in (-1, 1):
        quad(pt(x*W, h, depth), pt(0, h+rise, depth), pt(0, h+rise+.22, depth), pt(x*(W+.22), h, depth), TRIM, f)
        quad(pt(x*(W+.22), h, depth), pt(0, h+rise+.22, depth), pt(0, h+rise+.22, 0), pt(x*(W+.22), h, 0), TRIM, (d[0]*x*.5, 1, d[1]*x*.5))


def pilaster(p, d, o, h0, h1, w=.8, proud=.3):
    box(p+o*(proud/2), d, h0, h0+.5, w*1.35, proud+.25, TRIM)
    box(p+o*(proud/2), d, h0+.5, h1-.8, w, proud, TRIM, False)
    for k, f in enumerate((1.05, 1.25, 1.5)): box(p+o*(proud/2), d, h1-.8+k*.27, h1-.8+(k+1)*.27, w*f, proud+.1*k, TRIM if k != 1 else SHADE)


def rustic(a, b, o, h0, h1, col=BASE):
    """deep-jointed stonework: courses standing proud with a shadow line between"""
    out = (o[0], o[1]); n = max(int((h1-h0)/.75+.5), 1); s = (h1-h0)/n
    t = (b-a)/np.linalg.norm(b-a); a, b = a-t*.08, b+t*.08
    for i in range(n):
        y = h0+s*i
        seg_wall(a+o*.08, b+o*.08, y+.09, y+s, out, col, 1.9, s)
        seg_wall(a, b, y, y+.09, out, SHADE, 4, .2)


def door(p, d, o, w=2.6, h=5.2):
    box(p+o*.08, d, 1.0, 1.0+h, w, .1, DOOR); box(p+o*.14, d, 1.0, 1.0+h, .08, .1, DEEP, False)
    for s in (-1, 1): box(p+d*s*(w/2+.25)+o*.18, d, 1.0, 1.0+h+.2, .45, .35, TRIM)
    box(p+o*.3, d, h+1.2, h+1.8, w+1.3, .65, TRIM); pediment(p, d, o, w+1.3, h+1.8, 1.0, .6)
    box(p+o*.6, d, .0, 1.0, w+1.8, 1.4, TRIM)


def big_arch(p, d, o, w, sill, spring, niche=False):
    """the tall arched opening of the first floor with its balcony"""
    flat_arch(p, d, o, w, sill, spring, DEEP, .05, 12); archivolt(p, d, o, w, spring, .42, .2, TRIM, 12)
    box(p+o*.22, d, spring+w/2+.1, spring+w/2+.9, .5, .4, TRIM)
    for s in (-1, 1):
        column(p+d*s*(w/2+.12)+o*.22, sill, spring, .17); box(p+d*s*(w/2+.2)+o*.2, d, spring, spring+.25, .75, .5, TRIM)
    if niche:
        box(p+o*.4, d, sill, sill+1.1, 1.3, .9, TRIM); statue(p+o*.45, sill+1.1, 3.0)
    else:
        window(p+o*.02, d, o, w*.55, sill+.1, spring-sill-.6, .06)
        box(p+o*.55, d, sill-.3, sill, w+.7, 1.2, TRIM)
        balustrade(p-d*(w/2+.2)+o*1.05, p+d*(w/2+.2)+o*1.05, o, sill, urns=False)
        for s in (-1, 1): box(p+d*s*w*.4+o*.4, d, sill-1.0, sill-.3, .35, .75, TRIM)


def stretch(a, b, o, kind='side'):
    """one stretch of the outer wall, 0 to 22 with its balustrade"""
    d = b-a; L = np.linalg.norm(d)
    if L < .3: return
    d = d/L; out = (o[0], o[1])
    bare = kind == 'bare'
    if not bare:
        seg_wall(a, b, -2, 1.3, out, BASE, 2.4, .6); box((a+b)/2+o*.15, d, 1.3, 1.6, L+.3, .35, TRIM)
        seg_wall(a, b, 1.6, 9.8, out, WALLC, 30., 9.); seg_wall(a, b, 9.8, 10.8, out, TRIM, 3.0, 1.0); seg_wall(a, b, 10.8, 20.2, out, WALLC, 30., 10.); seg_wall(a, b, 20.2, 21.0, out, TRIM, 3.0, .8)
    cornice_run(a, b, o, 10.2, .5, .7)
    cornice_run(a, b, o, 21.4, .9, 1.0)
    balustrade(a+o*.4, b+o*.4, o, 21.95, urns=L > 6)
    if L > 6 and not bare:
        for s in (.7, L-.7): pilaster(a+d*s, d, o, 10.8, 20.2, 1.0, .4)
    if kind == 'side':
        n = max(int(L/4.6+.3), 1) if L > 2.4 else 0
        for i in range(n):
            p = a+d*L*(i+.5)/n
            window(p+o*.1, d, o, 1.5, 3.0, 3.6, .06); box(p+o*.25, d, 6.9, 7.2, 2.3, .4, TRIM)
            box(p+o*.12, d, 1.9, 2.5, 1.0, .12, GLASS, False)
            window(p, d, o, 1.6, 12.0, 4.4, .06); pediment(p, d, o, 2.6, 17.0, .75)
            box(p+o*.08, d, 18.4, 19.5, 1.2, .12, GLASS, False)
        for i in range(1, n): pilaster(a+d*L*i/n, d, o, 10.8, 20.2, .65, .25)
    for i in range(int(L/4.6)):
        p = a+d*L*(i+.5)/int(L/4.6)-o*.15; finial((p[0], p[1]), 23.6, .7)


def wall(u0, e0, u1, e1, o, kind='side'):
    stretch(at(u0, e0), at(u1, e1), U*o[0]+E*o[1], kind)


# ------------------------------------------------------------ the outer walls
# the front block: its two flanks
for u, s in ((-15.1, -1), (15.7, 1)):
    wall(u, -.5, u, -14.1, (s, 0), 'bare')
# the faces beside it, looking to the avenue, with the side doors
for u0, u1, e in ((-24.3, -15.1, -14.1), (15.7, 25.0, -14.2)):
    wall(u0, e, u1, e, (0, 1), 'bare'); m = (u0+u1)/2
    sphinx(at(m-2.6 if m > 0 else m+2.6, e+3.0), E, 0.)
OUT = {-1: [(-24.3, -14.1), (-24.3, -17.0), (-25.7, -17.0), (-25.6, -26.5), (-24.7, -26.5), (-24.8, -93.7), (-26.2, -93.6), (-26.3, -103.5), (-24.3, -103.6), (-24.3, -107.0), (-15.3, -107.0), (-15.3, -108.7)],
       1: [(25.0, -14.2), (25.0, -17.9), (27.1, -17.9), (27.1, -26.0), (25.0, -26.0), (24.8, -67.6), (24.9, -94.9), (27.0, -94.9), (26.9, -103.5), (24.7, -103.4), (24.7, -107.1), (16.4, -107.1), (16.4, -108.8)]}
PLAN = [(-15.1, -.5), (-15.1, -14.1)]+OUT[-1]+[(16.4, -108.8)]+OUT[1][::-1][1:]+[(15.7, -14.2), (15.7, -.5)]


def inside(u, e):
    hit = False
    for (u0, e0), (u1, e1) in zip(PLAN, PLAN[1:]+PLAN[:1]):
        if (e0 > e) != (e1 > e) and u < u0+(u1-u0)*(e-e0)/(e1-e0): hit = not hit
    return hit


for pts in OUT.values():
    for (u0, e0), (u1, e1) in zip(pts, pts[1:]):
        L = math.hypot(u1-u0, e1-e0); o = ((e1-e0)/L, -(u1-u0)/L)
        if inside((u0+u1)/2+o[0]*.3, (e0+e1)/2+o[1]*.3): o = (-o[0], -o[1])
        wall(u0, e0, u1, e1, o)
wall(-15.3, -108.7, 16.4, -108.8, (0, -1))

# ------------------------------------------------------------ the carriage porches on the long sides
for s in (-1, 1):
    u0 = 24.8*s; u1 = u0+5.0*s; e0, e1 = -46, -66; o = U*s
    for k in range(4):
        e = e0+(e1-e0)*k/3
        for x in (-.55, .55): column(at(u1, e+x), .8, 7.4, .36)
        box(at(u1, e), E, 0, .8, 2.2, 1.0, BASE)
    for k in range(3):
        e = e0+(e1-e0)*(k+.5)/3; archivolt(at(u1, e), E, o, 5.4, 5.2, .5, .15, TRIM, 12)
        flat_arch(at(u0, e), E, o, 3.6, 1.0, 5.2, DEEP, .16, 10); lamp(*at(u1+1.0*s, e+3.3), 0)
    for e in (e0, e1): archivolt(at((u0+u1)/2, e), U, E*(1 if e == e0 else -1), 3.6, 5.2, .5, .15, TRIM, 10); column(at(u0+.5*s, e), .8, 7.4, .36)
    for a, b, n in ((at(u1, e0+1), at(u1, e1-1), o), (at(u0, e0+1), at(u1, e0+1), E), (at(u1, e1-1), at(u0, e1-1), -E)):
        v = b-a; L = np.linalg.norm(v); box((a+b)/2, v/L, 7.4, 9.0, L+.6, 1.2, STONE); cornice_run(a+n*.5, b+n*.5, n, 9.0, .5, .6)
        balustrade(a+n*.6, b+n*.6, n, 9.6)
    floor_poly([tuple(at(u, e)) for u, e in ((u0, e0+1), (u1, e0+1), (u1, e1-1), (u0, e1-1))], 9.3, LEAD)

# ------------------------------------------------------------ the front: end pavilions with niches, five arches of the loggia
wall(-15.1, -.5, 15.7, -.5, (0, 1), 'bare')
for s in (-1, 1):
    p = at(.3+s*9.5, -.5); box(p+E*.12, U, 1.9, 5.0, 1.9, .1, SHADE, False); flat_arch(p+E*.18, U, E, 1.9, 4.9, 5.0, DEEP, .0, 12); archivolt(p, U, E, 1.9, 5.0, .35, .3); box(p+E*.4, U, 0, 1.9, 2.0, 1.0, WALLC); seated(p+E*.5, E, 1.9)
for k in range(6):      # the composers along the roof line, over the columns; an obelisk at each end
    p = at(.3+4.5*(k-2.5), -.2); box(p, U, 21.95, 23.4, 1.0, .8, TRIM); statue(p, 23.4, 2.8)
for u in (-14.7, 15.3):
    p = at(u, -.2); box(p, U, 21.95, 23.6, 1.1, 1.1, TRIM); box(p, U, 23.6, 24.2, .6, .6, WHITE); lathe((p[0], p[1]), [(.45, 24.2), (.3, 24.3), (.18, 26.0), (.0, 26.3)], 4, WHITE)
for u in (-14.8, 15.4):
    for e in (-4.5, -9.5):
        p = at(u, e); box(p, E, 21.95, 23.4, 1.0, .8, TRIM); statue(p, 23.4, 2.8)

# ------------------------------------------------------------ the porch before the doors: three arches and one at each end
PW, PE = 7.5, 5.6      # as mapped; the photograph puts the three arches exactly under the loggia
for a_, b_, n in ((at(.3-PW-.6, PE), at(.3+PW+.6, PE), E), (at(.3-PW-.6, -.5), at(.3-PW-.6, PE), -U), (at(.3+PW+.6, PE), at(.3+PW+.6, -.5), U)):
    cornice_run(a_, b_, n, 9.0, .5, .7)
    balustrade(a_+n*.2, b_+n*.2, n, 9.55, urns=False)
floor_poly([tuple(at(u, e)) for u, e in ((.3-PW-.6, -.5), (.3+PW+.6, -.5), (.3+PW+.6, PE), (.3-PW-.6, PE))], 9.5, LEAD)
for s in (-1, 1):      # the bronze lamps with their figures on the terrace, and the great lamps before the porch
    p = at(.3+s*(PW+.1), PE-.1); box(p, U, 9.4, 11.0, 1.2, 1.2, TRIM); lathe((p[0], p[1]), [(.55, 11.0), (.5, 11.2), (.3, 11.5), (.36, 12.0), (.12, 12.3), (.09, 13.6), (.0, 13.7)], 8, BRONZE); lathe((p[0], p[1]), [(.05, 13.6), (.27, 13.9), (.05, 14.2)], 8, (.86, .84, .76))
    p = at(.3+s*(PW+2.0), 6.4); box(p, U, -1, 1.1, 1.3, 1.3, TRIM); lathe((p[0], p[1]), [(.5, 1.1), (.28, 1.4), (.33, 1.9), (.14, 2.3), (.1, 4.4), (.2, 4.6), (.08, 4.9)], 10, BRONZE)
    for x, y, h in ((-1.1, 0, 4.7), (1.1, 0, 4.7), (0, 1.1, 4.7), (0, -1.1, 4.7), (0, 0, 5.5)):
        q = p+U*x+E*y; lathe((q[0], q[1]), [(.08, h), (.16, h+.1), (.32, h+.8)], 6, (.62, .62, .56)); lathe((q[0], q[1]), [(.38, h+.8), (.2, h+1.05), (.0, h+1.35)], 6, BRONZE)
        if x or y: box(p+(q-p)*.5, q-p, h-.3, h-.18, 1.1, .08, BRONZE); box(q, U, h-.3, h, .08, .08, BRONZE)
for k in range(4): box(at(.3, PE+.75+k*.35), U, -1, .6-k*.16, 2*PW+1.0, .36, BASE)
box(at(.3, PE/2), U, -1, .62, 2*PW+1.2, PE+1.6, BASE)

# ------------------------------------------------------------ the flat roofs
floor_poly([tuple(at(u, min(e, -.9))) for u, e in PLAN], 21.9, LEAD)


def attic(u0, u1, e0, e1, h0, h1, win=True):
    """a storey standing on the roof, with its cornice and balustrade; e0 is the end nearer the avenue"""
    for a, b, o in ((at(u0, e0), at(u1, e0), E), (at(u1, e0), at(u1, e1), U), (at(u1, e1), at(u0, e1), -E), (at(u0, e1), at(u0, e0), -U)):
        seg_wall(a, b, h0, h1, (o[0], o[1]), STONE, 2.6, .7); cornice_run(a, b, o, h1-.2, .5, .6)
        balustrade(a+o*.2, b+o*.2, o, h1+.15, urns=True)
        d = b-a; L = np.linalg.norm(d); d = d/L; n = int(L/4.2)
        for i in range(n):
            p = a+d*(i+.5)*L/n
            if win: window(p, d, o, 1.2, h0+1.1, min(h1-h0-2.0, 2.4), .06)
            finial((p[0], p[1]), h1+1.7, .85)
        for i in range(n+1): pilaster(a+d*min(max(L*i/n, .5), L-.5) if n else a, d, o, h0, h1-.4, .6, .2)


def cresting(a, b, h):
    d = b-a; L = np.linalg.norm(d); d = d/L
    box((a+b)/2, d, h, h+.2, L, .25, RIB); box((a+b)/2, d, h+.85, h+.97, L, .12, RIB, False)
    for i in range(int(L/.8)+1): box(a+d*i*L/max(int(L/.8), 1), d, h+.2, h+1.25, .1, .1, RIB, False)


def vault(u_foot, u_top, e_pts):
    """a slate roof with curved sides and ends: e_pts is [(e, h)] along the ridge; foot and top half widths"""
    h0 = e_pts[0][1]; H = max(h for _, h in e_pts)
    half = lambda h: u_foot-(u_foot-u_top)*((h-h0)/(H-h0))**2
    for (e0, a), (e1, b) in zip(e_pts, e_pts[1:]):
        quad(V3(-half(a), e0, a), V3(half(a), e0, a), V3(half(b), e1, b), V3(-half(b), e1, b), jit(SLATE), (E[0]*(a-b)*-np.sign(e1-e0)*-1, 1, E[1]*(a-b)*-np.sign(e1-e0)*-1))
        for s in (-1, 1):      # the sides, in bands up to the ridge
            n = 8
            for j in range(n):
                f0, f1 = j/n, (j+1)/n
                q = [V3(s*half(h0+(a-h0)*f0), e0, h0+(a-h0)*f0), V3(s*half(h0+(b-h0)*f0), e1, h0+(b-h0)*f0), V3(s*half(h0+(b-h0)*f1), e1, h0+(b-h0)*f1), V3(s*half(h0+(a-h0)*f1), e0, h0+(a-h0)*f1)]
                quad(*q, jit(SLATE), D(s, 0))
    n = 7
    for i in range(n):      # light ribs down the sides
        e = e_pts[0][0]+(e_pts[-1][0]-e_pts[0][0])*(i+.5)/n
        hr = np.interp(-e, [-x for x, _ in e_pts], [h for _, h in e_pts])
        for s in (-1, 1):
            for j in range(8):
                a, b = h0+(hr-h0)*j/8, h0+(hr-h0)*(j+1)/8; x, y = s*(half(a)+.08), s*(half(b)+.08)
                quad(V3(x, e-.18, a), V3(x, e+.18, a), V3(y, e+.18, b), V3(y, e-.18, b), RIB, D(s, 0))
    top = [(e, h) for e, h in e_pts if h > H-.1]
    for s in (-1, 1):
        cresting(at(s*u_top, top[0][0]), at(s*u_top, top[-1][0]), H)
        for (e0, a), (e1, b) in zip(e_pts, e_pts[1:]): quad(V3(s*(half(a)+.1), e0, a), V3(s*(half(b)+.1), e1, b), V3(s*(half(b)-.4), e1, b+.2), V3(s*(half(a)-.4), e0, a+.2), RIB, D(s, 0))
    for e in (top[0][0], top[-1][0]): cresting(at(-u_top, e), at(u_top, e), H)


def lantern(u, e, h):
    p = at(u, e); c = (p[0], p[1])
    lathe(c, [(2.6, h-.8), (2.6, h+.3)], 8, TRIM); courses(c, 2.0, h+.3, h+3.4, 8, TRIM)
    for i in range(8):
        q, d, o = on_round(c, 1.88, TAU*(i+.5)/8); window(q, d, o, .8, h+.8, 2.1, .06, False)
    moulding(c, 2.0, h+3.3, .5, .5, 8)
    lathe(c, [(2.3, h+3.8), (1.7, h+5.0), (.8, h+5.8), (.3, h+6.4), (.2, h+7.0)], 8, SLATE); finial(c, h+7.1, 1.4)


# the front block's upper storey and roof
attic(-12.6, 13.2, -3.5, -20, 21.9, 26.7)
vault(11.2, 7.2, [(-5.0, 26.9), (-5.8, 29.3), (-7.2, 31.0), (-8.6, 31.9), (-15, 31.9), (-17, 31.0), (-18.4, 29.3), (-19, 26.9)])
# the stage house with its great roof and two lanterns
attic(-18.5, 18.5, -34, -80, 21.9, 27.6)
vault(17.2, 9.0, [(-35, 27.6), (-36, 30.8), (-37.8, 33.4), (-40.5, 35.4), (-44, 36.4), (-70, 36.4), (-73.5, 35.4), (-76.2, 33.4), (-78, 30.8), (-79, 27.6)])
for e in (-43.5, -70.5): lantern(0, e, 36.4)
# the hall between them and the wing at the back
attic(-13, 13, -20.8, -33.2, 21.9, 25.0, False)
vault(11.5, 6.0, [(-21.2, 25.2), (-23, 27.8), (-25, 28.6), (-30, 28.6), (-33, 25.2)])
attic(-19, 19, -83, -103, 21.9, 25.4)
vault(17.0, 9.0, [(-84.5, 25.6), (-86, 28.2), (-89, 29.6), (-97, 29.6), (-100, 28.2), (-101.5, 25.6)])

views = [((*at(48, 62), 10), (*at(0, -8), 15)), ((*at(-10, 58), 14), (*at(0, -4), 15)),
         ((*at(-105, -30), 75), (*at(0, -50), 20)), ((*at(62, 45), 80), (*at(0, -40), 18))]
save('opera_base', views, tuple(at(0, -50)))

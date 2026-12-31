"""The Hungarian National Museum (Pollack, 1837-47): blender -b --factory-startup -P tools/blender/museum.py [-- preview_folder]
x and z are the city's own, heights count from the ground at the front. The outline and the two courtyards are the
mapped ones; heights, ornament and colours from photographs on Wikimedia Commons. The figures of the gable are only shapes."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
from mathutils.geometry import tessellate_polygon

WALL, BASE, STO, STO2, WHITE = (.77, .69, .52), (.61, .57, .47), (.82, .78, .68), (.67, .63, .54), (.87, .84, .75)
ROOF, FRAME, DOOR = (.40, .43, .44), (.88, .85, .76), (.22, .13, .08)
A = lambda p: np.array(p, float)
OUT = [(555.4, 654.6), (561.7, 691.0), (548.1, 693.3), (547.1, 693.5), (550.4, 712.3), (553.3, 728.6), (556.3, 729.6), (568.8, 727.5), (575.0, 762.9), (645.4, 750.5), (626.4, 642.2), (607.0, 645.6)]
YARDS = [[(578.5, 669.6), (583.2, 696.1), (616.2, 690.2), (611.5, 663.7)], [(586.0, 716.1), (590.7, 742.3), (624.4, 736.3), (619.7, 710.1)]]
H = 18.0      # the main cornice
AXIS = (.173, .985)   # the way the front runs


def inside(ring, p):
    n = 0
    for a, b in zip(ring, ring[1:]+ring[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0]+(p[1]-a[1])/(b[1]-a[1])*(b[0]-a[0]): n += 1
    return n % 2 == 1


class F:
    """a wall: u along it, y up, e out of it"""
    def __init__(s, a, b, solid):
        a, b = A(a), A(b); d = (b-a)/np.linalg.norm(b-a); o = A((d[1], -d[0]))
        if inside(solid, (a+b)/2+o*.4): a, b, d, o = b, a, -d, -o
        s.a, s.d, s.o, s.L = a, d, o, float(np.linalg.norm(b-a))
    def p(s, u, e=0.): return s.a+s.d*u+s.o*e
    def __call__(s, u, y, e=0.): q = s.p(u, e); return (float(q[0]), float(y), float(q[1]))


def rect(f, u0, u1, y0, y1, col, e=0.): quad(f(u0, y0, e), f(u1, y0, e), f(u1, y1, e), f(u0, y1, e), jit(col, .025), (f.o[0], 0, f.o[1]))


def slab(f, u0, u1, y0, y1, e0, e1, col):
    box(f.p((u0+u1)/2, (e0+e1)/2), f.d, y0, y1, u1-u0, e1-e0, col)
    rect_under = [f(u0, y0, e0), f(u1, y0, e0), f(u1, y0, e1), f(u0, y0, e1)]; quad(*rect_under, jit(col, .02), (0, -1, 0))


def cornice(f, u0, u1, y, out=.55, teeth=True):
    slab(f, u0, u1, y, y+.22, 0, out*.55, STO); slab(f, u0, u1, y+.22, y+.5, 0, out, STO); slab(f, u0, u1, y+.5, y+.62, 0, out*.85, STO2)
    if teeth:
        n = max(int((u1-u0)/.45), 1)
        for i in range(n): u = u0+(u1-u0)*(i+.5)/n; slab(f, u-.11, u+.11, y-.24, y, 0, out*.4, STO)


def window(f, u, y, w, h, hood=0, e=0.):
    rect(f, u-w/2, u+w/2, y, y+h, GLASS, e+.03)
    for m in (-1, 1): slab(f, u+m*w/2-.11, u+m*w/2+.11, y, y+h, e, e+.14, FRAME)
    slab(f, u-w/2-.11, u+w/2+.11, y+h, y+h+.2, e, e+.16, FRAME); slab(f, u-w/2-.2, u+w/2+.2, y-.18, y, e, e+.24, FRAME)
    slab(f, u-.035, u+.035, y, y+h, e+.03, e+.08, FRAME); slab(f, u-w/2, u+w/2, y+h*.68, y+h*.68+.08, e+.03, e+.09, FRAME)
    if hood:
        top = y+h+.55; slab(f, u-w/2-.3, u+w/2+.3, top, top+.14, e, e+.34, STO)
        rect(f, u-w/2-.1, u+w/2+.1, y+h+.2, top, WALL, e+.05)
        if hood == 2:
            a, b, c = f(u-w/2-.3, top+.14, e+.3), f(u+w/2+.3, top+.14, e+.3), f(u, top+.62, e+.3)
            quad(a, b, c, c, jit(STO2, .02), (f.o[0], 0, f.o[1]))
            for s, q in ((-1, a), (1, b)): beam3(q, c, .14, .2, STO)


def beam3(p, q, w, h, col):
    """a bar from p to q"""
    p, q = A(p), A(q); d = q-p; d /= np.linalg.norm(d); r = np.cross(d, (0, 1, 0))
    if np.linalg.norm(r) < 1e-3: r = np.cross(d, (1, 0, 0))
    r *= w/2/np.linalg.norm(r); v = np.cross(r, d); v *= h/2/np.linalg.norm(v)
    K = [p-r-v, p+r-v, p+r+v, p-r+v]; B = [k+q-p for k in K]
    for i in range(4):
        a, b, c, e = K[i], K[(i+1) % 4], B[(i+1) % 4], B[i]; out = (a+b)/2-p
        quad(tuple(a), tuple(b), tuple(c), tuple(e), jit(col, .02), tuple(out))


def front(f, u0, u1, bay=3.7):
    """a stretch of the museum's wall: a rusticated ground floor, a tall first floor, a lower second one"""
    L = u1-u0
    if L < .4: return
    rect(f, u0, u1, 0, 6.0, BASE); rect(f, u0, u1, 6.0, H, WALL)
    for k in range(9): slab(f, u0, u1, .95+k*.56, .95+k*.56+.44, 0, .07, BASE)
    slab(f, u0, u1, 0, .9, 0, .22, STO2); cornice(f, u0, u1, 6.0, .34, False); slab(f, u0, u1, 12.7, 12.95, 0, .2, STO)
    rect(f, u0, u1, 16.6, H, STO, .02); cornice(f, u0, u1, H, .75); slab(f, u0, u1, H+.6, H+1.5, -.5, .1, WALL); slab(f, u0, u1, H+1.5, H+1.68, -.6, .2, STO)
    if L < 2.6: return
    n = max(int(L/bay+.5), 1); w = L/n
    for i in range(n):
        u = u0+w*(i+.5); k = min(1., w/bay)
        window(f, u, 2.1, 1.5*k, 2.3, 0, .07); window(f, u, 7.6, 1.65*k, 3.3, 2 if i % 2 else 1); window(f, u, 13.7, 1.55*k, 2.2)


def column(p, y0, y1, r):
    """a fluted Corinthian column: base, shaft with a slight swelling, a bell of two rows of leaves"""
    c = (float(p[0]), float(p[1])); box(p, AXIS, y0, y0+.3, r*2.9, r*2.9, STO)
    lathe(c, [(r*1.38, y0+.3), (r*1.42, y0+.45), (r*1.18, y0+.55), (r*1.24, y0+.68), (r*1.03, y0+.8)], 20, WHITE)
    a, b = y0+.8, y1-1.45; n = 24
    prof = [(r, a), (r*1.01, a+(b-a)*.33), (r*.94, a+(b-a)*.7), (r*.85, b)]
    for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
        for i in range(n):
            t0, t1 = TAU*i/n, TAU*(i+1)/n; k = 1 if i % 2 else .93; col = (WHITE[0]*k, WHITE[1]*k, WHITE[2]*k)
            q = lambda t, rr, h: (c[0]+rr*math.cos(t), h, c[1]+rr*math.sin(t))
            quad(q(t0, r0, h0), q(t1, r0, h0), q(t1, r1, h1), q(t0, r1, h1), col, (math.cos((t0+t1)/2), 0, math.sin((t0+t1)/2)))
    lathe(c, [(r*.92, b), (r*.98, b+.1), (r*.86, b+.18), (r*.95, b+.8), (r*1.3, y1-.25)], 16, STO2)
    for row, (h0, rr, hh) in enumerate(((b+.18, .95, .5), (b+.55, 1.02, .55))):
        for i in range(8):
            t = TAU*(i+.5*row)/8; o = A((math.cos(t), math.sin(t))); s = A((-o[1], o[0]))
            q = lambda e, du, h: (float(c[0]+o[0]*r*e+s[0]*r*du), float(h), float(c[1]+o[1]*r*e+s[1]*r*du))
            quad(q(rr, -.34, h0), q(rr, .34, h0), q(rr+.3, .2, h0+hh), q(rr+.3, -.2, h0+hh), jit(WHITE, .03), (o[0], 0, o[1]))
    box(p, AXIS, y1-.25, y1, r*2.95, r*2.95, WHITE)


def figure(f, u, y, h, e, lean=0.):
    """a draped figure of the gable, only a shape"""
    q = f.p(u, e); c = (float(q[0]), float(q[1]))
    lathe(c, [(h*.19, y), (h*.12, y+h*.45), (h*.15, y+h*.68), (h*.06, y+h*.77)], 7, WHITE)
    q = f.p(u+lean*h*.1, e); lathe((float(q[0]), float(q[1])), [(h*.04, y+h*.76), (h*.1, y+h*.84), (h*.085, y+h*.94), (0, y+h)], 7, WHITE)
    beam3(f(u, y+h*.66, e), f(u+(lean or 1)*h*.34, y+h*.5, e+.1), h*.07, h*.07, WHITE)


def portico(solid):
    """eight columns across under a carved gable, on a high podium with the great stairs between two cheek walls"""
    f = F((547.1, 693.5), (553.3, 728.6), solid); W = f.L; M = W/2; P0 = 4.6; C1 = 16.4
    back = -8.5
    # the podium: under the columns, and the cheek walls that run out beside the stairs
    slab(f, -.6, W+.6, 0, P0, back, .4, BASE); slab(f, -.8, W+.8, P0, P0+.2, back, .65, STO)
    for u0 in (-.6, W-5.4):
        slab(f, u0, u0+6.0, 0, 4.2, .4, 6.2, BASE); slab(f, u0-.2, u0+6.2, 4.2, 4.5, .4, 6.4, STO); slab(f, u0, u0+6.0, 0, .7, .4, 6.35, STO2)
    n = 27
    for i in range(n):
        y = (P0+.2)*(n-i)/n; e0, e1 = .4+i*.34, .4+(i+1)*.34
        u0, u1 = (5.4, W-5.4) if e0 < 6.2 else (2.6, W-2.6)
        slab(f, u0, u1, 0, y, e0, e1, STO if i % 2 else STO2)
    # columns: eight in front, one behind each corner
    r = .82; us = [1.3+(W-2.6)*i/7 for i in range(8)]
    for u in us: column(f.p(u, -1.0), P0+.2, C1, r)
    for u in (us[0], us[-1]): column(f.p(u, -4.6), P0+.2, C1, r)
    # the wall behind them, with tall windows and three doors
    rect(f, 0, W, P0, H, WALL, back+.05)
    for i in range(7):
        u = (us[i]+us[i+1])/2
        if 2 <= i <= 4:
            rect(f, u-1.0, u+1.0, P0, P0+4.2, DOOR, back+.09); slab(f, u-1.25, u+1.25, P0+4.2, P0+4.5, back, back+.4, STO)
            for m in (-1, 1): slab(f, u+m*1.12-.13, u+m*1.12+.13, P0, P0+4.2, back, back+.3, STO)
        else: window(f, u, P0+1.3, 1.7, 3.0, 1, back+.05)
        window(f, u, 11.6, 1.7, 3.2, 0, back+.05)
    # ceiling, entablature
    quad(f(0, C1, back), f(W, C1, back), f(W, C1, -.2), f(0, C1, -.2), STO2, (0, -1, 0))
    slab(f, .3, W-.3, C1, C1+.55, -1.75, -.2, WHITE); slab(f, .2, W-.2, C1+.55, C1+.7, -1.75, -.08, STO)
    slab(f, .35, W-.35, C1+.7, H, -1.75, -.25, WHITE); slab(f, .35, W-.35, C1, H, back, -1.75, WALL)
    cornice(f, -.1, W+.1, H, 1.0)
    # the gable
    y0 = H+.62; rise = 5.4
    a, b, c = f(0, y0, -.35), f(W, y0, -.35), f(M, y0+rise, -.35); quad(a, b, c, c, STO, (f.o[0], 0, f.o[1]))
    for s, u in ((1, -.7), (-1, W+.7)):
        for dy, ee, th, col in ((0, .35, .26, STO), (.27, .55, .3, WHITE), (.56, .68, .14, STO2)):
            beam3(f(u, y0+dy, ee-.4), f(M, y0+rise+dy+.05, ee-.4), .9, th, col)
        for i in range(1, 36):
            t = i/36; uu, yy = u+(M-u)*t, y0+rise*t; slab(f, uu-.12, uu+.12, yy-.32, yy-.1, -.35, .05, STO)
        # the roof behind
        quad(f(u, y0+.55, 0), f(M, y0+rise+.65, 0), f(M, y0+rise+.65, back-6), f(u, y0+.55, back-6), jit(ROOF, .03), (-s*f.d[0]*.4, 1, -s*f.d[1]*.4))
    random.seed(12)
    for i in range(25):
        u = M+(i-12)*1.22; room = (rise-.5)*(1-abs(u-M)/M)
        if room < .7: continue
        h = min(room*random.uniform(.8, .97), 3.6) if i != 12 else 3.9
        figure(f, u, y0+.05, h, -.02+(i % 2)*.12, random.choice((-1, 0, 1)))
    for m in (-1, 1): figure(f, M+m*(M-2.2), y0+.05, .75, .05, -m)


def rake(f, depth=4.0, rise=1.6):
    """the low tiled slope from a wall's parapet back to the flat of the roof"""
    quad(f(-.0, H+1.0, -.55), f(f.L, H+1.0, -.55), f(f.L-min(depth, f.L/2)*.6, H+1.0+rise, -depth), f(min(depth, f.L/2)*.6, H+1.0+rise, -depth), jit(ROOF, .04), (f.o[0]*.4, 1, f.o[1]*.4))


def museum():
    ring = [A(p) for p in OUT]
    for i, (a, b) in enumerate(zip(OUT, OUT[1:]+OUT[:1])):
        if i in (1, 2, 3, 4, 5): continue      # the portico's own stretch
        f = F(a, b, OUT); front(f, 0, f.L)
        if f.L > 6: rake(f)
    # the wings' faces run on behind the stairs to the wall of the portico
    for a, b in (((561.7, 691.0), (562.0, 692.6)), ((567.6, 724.6), (568.8, 727.5))):
        f = F(a, b, OUT); front(f, 0, f.L)
    portico(OUT)
    f = F((547.1, 693.5), (553.3, 728.6), OUT)
    for u, s in ((0, 0), (f.L, 1)):      # the portico's sides
        g = F(tuple(f.p(u, -8.5)), tuple(f.p(u, -13.5)), OUT)
        rect(g, 0, g.L, 0, H, WALL); cornice(g, 0, g.L, H, .75)
    for yard in YARDS:
        for a, b in zip(yard, yard[1:]+yard[:1]):
            f = F(a, b, yard)
            f.a, f.d, f.o = f.p(f.L), -f.d, -f.o      # the courtyard's walls look inwards
            front(f, 0, f.L, 3.9)
    # the flat of the roof, open over the courtyards
    loops = [[Vector((p[0], p[1], 0)) for p in r] for r in [OUT]+YARDS]; flat = [v for l in loops for v in l]
    for t in tessellate_polygon(loops):
        quad(*[P(flat[i].x, H+.9, flat[i].y) for i in t], P(flat[t[2]].x, H+.9, flat[t[2]].y), jit(ROOF, .05), (0, 1, 0))
    # the raised hall in the middle, behind the gable, and its lantern
    f = F((547.1, 693.5), (553.3, 728.6), OUT); c = f.p(f.L/2, -22)
    box(c, f.d, H+.9, H+4.2, 20, 14, WALL); box(c, f.d, H+4.2, H+4.55, 20.8, 14.8, STO)
    lathe((float(c[0]), float(c[1])), [(6.5, H+4.55), (6.0, H+5.6), (4.4, H+6.6), (1.4, H+7.2), (1.2, H+8.0), (0, H+8.6)], 24, ROOF)


if __name__ == '__main__':      # agrar.py takes the pieces above
    museum()
    f = F((547.1, 693.5), (553.3, 728.6), OUT); M = f.L/2
    eye = lambda u, e, h: (*[float(v) for v in f.p(u, e)], h)
    save('museum', [(eye(M+8, 55, 6), eye(M, 0, 11)), (eye(f.L+30, 35, 30), eye(M, -15, 9)), (eye(M-6, 24, 4), eye(M, -3, 14))], (560., 710.))

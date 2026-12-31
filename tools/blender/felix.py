"""The Castle Garden Kiosk (Ybl, 1879), now the Felix restaurant: blender -b --factory-startup -P tools/blender/felix.py [-- preview_folder]
x and z are the city's own, heights count from the ground before the steps. The plan is the mapped footprint;
heights, ornament and colours from photographs on Wikimedia Commons."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
from museum import rect, slab, beam3
from varkert import W, out, post, rail, vase, opening, rustic, cornice, deck, WALL, BASE, STO, WHITE, BRICK, DARK

ROOF, SEAM, RED, SLATE, CREAM = (.40, .47, .45), (.52, .59, .57), (.66, .42, .30), (.22, .24, .27), (.80, .74, .62)
FL, T = 1.0, 6.9      # the loggia's floor, the top of its walls
A, B = np.array((-867.9, 397.7)), np.array((-858.4, 393.2))
f = W(A, B); L, M = f.L, f.L/2


def wall(a, b, e=0.):
    """a frame from (u, e) to (u, e) of the front's, looking right of the way it runs"""
    return W(f.p(a[0], a[1]), f.p(b[0], b[1]))


def arch_wall(a, b, n, door=()):
    """n open arches on paired columns from a to b, seen from both sides; door: bays without a balustrade"""
    g = wall(a, b); back = W(g.p(g.L, -.55), g.p(0, -.55)); w = g.L/n; r = w/2-.32; spring = T-.75-r
    for j in range(n):
        c = (j+.5)*w
        opening(g, j*w, (j+1)*w, spring, T-.6, c, r, spring, CREAM, fill=None, spandrel=WALL)
        opening(back, g.L-(j+1)*w, g.L-j*w, spring, T-.6, g.L-c, r, spring, CREAM, deep=0, fill=None, spandrel=None)
        if j not in door: rail(g, (j*w+.3, FL), ((j+1)*w-.3, FL), -.28, .95)
    for j in range(n+1):
        u = min(max(j*w, .2), g.L-.2)
        slab(g, u-.34, u+.34, FL, FL+.95, -.62, .08, STO); slab(g, u-.4, u+.4, FL+.95, FL+1.08, -.68, .14, WHITE)
        for e in (-.08, -.47):
            for v in ([u] if j in (0, n) else [u-.16, u+.16]): post(g, v, FL+1.08, spring, .12, e, n=8)
    cornice(g, -.3, g.L+.3, T-.6, .45); slab(g, 0, g.L, T-.6, T, -.55, 0, CREAM); slab(g, -.2, g.L+.2, T, T+.45, -.5, .1, WHITE)
    for u in np.arange(w/2, g.L, w): slab(g, u-.5, u+.5, T+.45, T+.6, -.4, .05, STO)


def house(g, h, storeys, step=3.0, skip=()):
    """a wall of the hall: rusticated foot, a band between the storeys, arched windows"""
    n = max(round(g.L/step), 1); w = g.L/n
    for j in range(n):
        c = (j+.5)*w; a, b = j*w, (j+1)*w
        if j in skip: rect(g, a, b, -1.5, h, WALL); continue
        rect(g, a, b, -1.5, .9, BASE)
        opening(g, a, b, .9, 4.5 if storeys > 1 else h, c, min(.75, w*.28), 3.0, WALL, deep=.3, sill=1.4, spandrel=RED)
        if storeys > 1: opening(g, a, b, 4.5, h, c, min(.5, w*.2), 6.2, WALL, deep=.3, sill=5.1, spandrel=None)
    for j in range(n+1): u = min(max(j*w, .22), g.L-.22); slab(g, u-.22, u+.22, .9, h-.5, 0, .14, STO)
    slab(g, 0, g.L, -1.5, .5, 0, .2, BASE)
    if storeys > 1: slab(g, 0, g.L, 4.35, 4.6, 0, .24, WHITE)
    cornice(g, 0, g.L, h-.5, .5)


def roof(a, b, c, d, step=.75):
    """a sheet of metal, a b the eaves and c d the ridge (seen from a), with its standing seams"""
    a, b, c, d = (np.array(q, float) for q in (a, b, c, d))
    quad(tuple(a), tuple(b), tuple(c), tuple(d), jit(ROOF, .03), (0, 1, 0))
    n = max(int(np.linalg.norm(b-a)/step), 1)
    for i in range(n+1): t = i/n; beam3(tuple(a+(b-a)*t+(0, .05, 0)), tuple(d+(c-d)*t+(0, .05, 0)), .07, .09, SEAM)


def hip(u0, u1, e0, e1, y, h, inset):
    """a hipped roof, the ridge along e if the box is deeper than wide"""
    p = lambda u, e, v=y: f(u, v, e); m, n = (u0+u1)/2, (e0+e1)/2
    if u1-u0 < abs(e1-e0): r0, r1 = p(m, e0-inset, y+h), p(m, e1+inset, y+h); S = ((p(u0, e1), p(u0, e0), r0, r1), (p(u1, e0), p(u1, e1), r1, r0), (p(u0, e0), p(u1, e0), r0, r0), (p(u1, e1), p(u0, e1), r1, r1))
    else: r0, r1 = p(u0+inset, n, y+h), p(u1-inset, n, y+h); S = ((p(u0, e0), p(u1, e0), r1, r0), (p(u1, e1), p(u0, e1), r0, r1), (p(u0, e1), p(u0, e0), r0, r0), (p(u1, e0), p(u1, e1), r1, r1))
    for a, b, c, d in S: roof(a, b, c, d)


def floor(u0, u1, e0, e1, y, col): quad(f(u0, y, e0), f(u1, y, e0), f(u1, y, e1), f(u0, y, e1), jit(col, .02), (0, 1, 0))


def gable_end(g, y, h, over=.5):
    tri(g(-over, y), g(g.L+over, y), g(g.L/2, y+h), WALL); tri(g(-over, y), g(g.L/2, y+h), g(g.L+over, y), WALL)
    for u in (-over, g.L+over): beam3(g(u, y, .2), g(g.L/2, y+h, .2), .4, .4, WHITE)
    lathe((float(g.p(g.L/2, 0)[0]), float(g.p(g.L/2, 0)[1])), [(.25, y+h), (.12, y+h+.3), (.32, y+h+.7), (0, y+h+1.2)], 8, STO)


def tower(E=-21.5):
    c = f.p(M, E)
    def faces(h):
        for n in (f.o, -f.o, f.d, -f.d):
            t = np.array((-n[1], n[0])); yield W(c+n*h-t*h, c+n*h+t*h)
    for h, y0, y1 in ((2.25, 8.2, 14.1), (2.0, 14.7, 19.7), (1.85, 20.6, 24.1)):
        for g in faces(h):
            w = g.L; rect(g, 0, w, y0, y1, CREAM)
            for u in (.25, w-.25): slab(g, u-.25, u+.25, y0, y1, 0, .14, WHITE)
            if h > 2.1: rect(g, .7, w-.7, y0+1.6, y1-.6, BRICK, .03); opening(g, w/2-.9, w/2+.9, y0+1.8, y1-.8, w/2, .6, y0+3.6, CREAM, deep=.02, spandrel=RED)
            elif h > 1.9:
                rect(g, .7, w-.7, y0+.4, y1-.5, BRICK, .03); opening(g, w/2-.8, w/2+.8, y0+.8, y1-.9, w/2, .5, y0+2.6, CREAM, deep=.02, spandrel=None)
                tri(g(w/2-1., y1-.95, .2), g(w/2+1., y1-.95, .2), g(w/2, y1-.3, .2), STO); tri(g(w/2-1., y1-.95, .2), g(w/2, y1-.3, .2), g(w/2+1., y1-.95, .2), STO)
            else:
                for m in (-.55, .55): opening(g, w/2+m-.55, w/2+m+.55, y0+.4, y1-.4, w/2+m, .36, y0+2.3, CREAM, deep=.3, fill='dark', spandrel=None)
                post(g, w/2, y0+.4, y0+2.3, .09, .12, n=8)
            cornice(g, -.3, w+.3, y1, .5); rect(g, 0, w, y1+.5, y1+.62, STO, 0)
        for g in faces(h+.35): slab(g, 0, g.L, y1+.45, y1+.62, -.7, 0, STO)
    for g in faces(2.1):
        rail(g, (.15, 14.7), (g.L-.15, 14.7), 0, .8)
    for s in (-1, 1):
        for t in (-1, 1): p = c+f.o*s*1.85+f.d*t*1.85; lathe((float(p[0]), float(p[1])), [(.22, 24.6), (.14, 25.1), (.28, 25.5), (0, 26.4)], 8, STO)
    q = (float(c[0]), float(c[1]))
    lathe(q, [(1.7, 24.6), (1.7, 25.3), (1.95, 25.45), (1.8, 25.9), (1.55, 26.7), (1.05, 27.3), (.8, 27.45), (.95, 27.6), (.95, 27.8), (.5, 27.9), (.45, 28.5), (.62, 28.65), (0, 29.3)], 8, SLATE)
    for k in range(8): t = math.tau*k/8; p = (q[0]+.9*math.cos(t), q[1]+.9*math.sin(t)); beam3((p[0], 27.8, p[1]), (p[0], 28.45, p[1]), .06, .06, SLATE)
    beam3((q[0], 29.2, q[1]), (q[0], 30.4, q[1]), .07, .07, SLATE)


def kiosk():
    # the floor of the loggia on its plinth, and the rounded steps
    for u0, u1, e0 in ((0, L, 0), (-3.2, L+3.2, -3.25)):
        g = wall((u0, e0), (u1, e0)); rect(g, 0, g.L, -1.5, FL, BASE, .02); slab(g, 0, g.L, FL-.18, FL, -.1, .14, STO)
        floor(u0, u1, -6.6, e0, FL, (.66, .60, .52)); floor(u0, u1, -6.6, e0, T-.62, (.55, .47, .36))
    for u, e0, e1, way in ((0, -3.25, 0, -1), (L, -3.25, 0, 1), (-3.2, -6.6, -3.25, -1), (L+3.2, -6.6, -3.25, 1)):
        g = wall((u, e0), (u, e1)) if way < 0 else wall((u, e1), (u, e0))
        rect(g, 0, g.L, -1.5, FL, BASE, .02); arch_wall((u, e0 if way < 0 else e1), (u, e1 if way < 0 else e0), 1)
    mid = f.p(M, 0); ang = math.atan2(f.o[1], f.o[0])
    for k in range(5): lathe((float(mid[0]), float(mid[1])), [(3.6-k*.34, k*.2), (3.6-k*.34, k*.2+.2), (0, k*.2+.2)], 24, STO if k % 2 else WHITE, ang-math.pi/2, ang+math.pi/2)
    arch_wall((0, 0), (L, 0), 3, door=(1,))
    arch_wall((-3.2, -3.25), (0, -3.25), 1); arch_wall((L, -3.25), (L+3.2, -3.25), 1)
    U = ((-3.2, L+3.2, -6.6, -3.25), (0, L, -3.25, 0))
    for u0, u1, e0, e1 in U: floor(u0-.3, u1+.3, e0, e1+.3, T+.05, ZN)
    hip(-.4, L+.4, -6.6, .4, T+.45, 1.3, 3.0); hip(-3.6, .2, -6.6, -2.9, T+.45, .9, 1.6); hip(L-.2, L+3.6, -6.6, -2.9, T+.45, .9, 1.6)
    # the hall behind: front with three doors, sides, back
    g = wall((-4, -6.6), (14.8, -6.6))
    rect(g, 0, g.L, -1.5, FL, BASE); d = g.L/2
    edges = [0, d-4.5, d-1.5, d+1.5, d+4.5, g.L]
    rect(g, 0, edges[1], FL, 8.8, WALL); rect(g, edges[4], g.L, FL, 8.8, WALL)
    for a, b in zip(edges[1:4], edges[2:5]): opening(g, a, b, FL, 8.8, (a+b)/2, 1.1, 4.4, WALL, deep=.4, spandrel=RED)
    cornice(g, 0, g.L, 8.3, .5)
    house(wall((14.8, -6.6), (14.8, -16)), 8.8, 2); house(wall((-4, -16), (-4, -6.6)), 8.8, 2)
    house(wall((14.9, -16), (14.9, -31)), 7.6, 2); house(wall((-4, -31), (-4, -16)), 7.6, 2)
    house(wall((14.9, -31), (-4, -31)), 7.6, 2)
    house(wall((10.7, -31), (10.7, -35.5)), 5.0, 1); house(wall((.3, -35.5), (.3, -31)), 5.0, 1); house(wall((10.7, -35.5), (.3, -35.5)), 5.0, 1)
    floor(.3, 10.7, -35.5, -31, 5.05, ZN); hip(0, 11, -35.8, -30.9, 5.0, 1.2, 2.2)
    # the crossing roof over the front of the hall, gables to both sides
    mid_e, y, h = -11.3, 8.8, 2.6
    for e0 in (-6.1, -16.5):
        a, b = (f(-4.5, y, e0), f(15.3, y, e0)); roof(a, b, f(15.3, y+h, mid_e), f(-4.5, y+h, mid_e))
    gable_end(wall((14.8, -6.6), (14.8, -16)), y, h); gable_end(wall((-4, -16), (-4, -6.6)), y, h)
    floor(-4, 14.8, -31, -16, 7.62, ZN); hip(-4.4, 15.3, -31.4, -15.6, 7.6, 2.6, 6.0)
    for u in (-2.5, 13.3):
        for e in (-19, -27): slab(f, u-.3, u+.3, 7.8, 10.4, e-.3, e+.3, BRICK); slab(f, u-.4, u+.4, 10.4, 10.6, e-.4, e+.4, STO)
    tower()
    for u in (-3.0, -.9, L+.9, L+3.0): vase(f, u, T+.45, -3.4, .8)


ZN = (.44, .48, .47)
if __name__ == '__main__':
    kiosk()
    save('felix', views=[((-872, 372, 7), (-864, 398, 8)), ((-835, 370, 30), (-866, 410, 8)), ((-895, 425, 22), (-865, 412, 10))], centre=(-865, 410))

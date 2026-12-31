"""The Geological Institute, Stefánia út 14 (Lechner): blender -b --factory-startup -P tools/blender/geology.py [-- preview_folder]
x and z are the city's own, heights count from the street. The outline and courtyard are the mapped ones; a and b run
along the house, a towards Stefánia út. Brick-framed yellow walls, curved gables, blue tile roofs and the globe."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *

WALL, BRICK, DARKB, BLUE, MID, PALE, DOOR = (.82, .70, .44), (.55, .33, .23), (.43, .26, .19), (.20, .36, .62), (.36, .54, .76), (.66, .76, .86), (.30, .58, .70)
LAND, SEA, STEP = (.42, .29, .20), (.72, .80, .84), (.62, .60, .56)
OUT = [(3174.9, -852.9), (3164.3, -866.2), (3161.2, -863.7), (3158.1, -867.6), (3156.3, -866.2), (3154.5, -865.5), (3152.5, -866.0), (3151.1, -867.7),
       (3150.7, -869.2), (3151.0, -870.8), (3153.1, -873.6), (3150.9, -876.3), (3153.2, -878.4), (3140.4, -893.0), (3175.7, -923.8), (3178.4, -926.2),
       (3184.4, -919.4), (3188.8, -923.3), (3199.6, -910.5), (3210.2, -898.0), (3205.6, -894.2), (3212.3, -885.8)]
YARD = [(3176.3, -911.0), (3167.3, -903.4), (3169.6, -900.7), (3165.9, -897.6), (3164.1, -899.7), (3154.6, -891.6), (3161.2, -883.9), (3162.6, -885.1),
        (3168.4, -878.4), (3166.9, -877.1), (3175.5, -867.0), (3184.7, -874.9), (3182.5, -877.4), (3186.5, -880.8), (3188.4, -878.4), (3197.3, -886.0),
        (3189.4, -895.3), (3184.1, -890.8), (3178.0, -898.1), (3183.4, -902.6)]
H = 16.0
O, AX, BX = np.array((3174.9, -852.9)), np.array((.751, -.660)), np.array((-.660, -.751))


def at(a, b): return O+AX*a+BX*b


def P3(a, y, b):
    q = at(a, b); return (float(q[0]), float(y), float(q[1]))


def face(a, b, col, out):
    quad(*a, col, out) if b is None else quad(a[0], a[1], b[1], b[0], col, out)


def tiles(p0, p1, p2, p3):
    """a roof slope in small glazed tiles: eaves p0-p1, top p3-p2, a lattice of light diamonds on blue"""
    p0, p1, p2, p3 = [np.array(p, float) for p in (p0, p1, p2, p3)]
    n = max(int(np.linalg.norm(p1-p0)/.6), 1); m = max(int(np.linalg.norm((p3+p2)/2-(p0+p1)/2)/.5), 1)
    nor = np.cross(p1-p0, p3-p0 if np.linalg.norm(p3-p0) else p2-p0)
    if nor[1] < 0: nor = -nor
    pt = lambda s, t: tuple((p0*(1-s)+p1*s)*(1-t)+(p3*(1-s)+p2*s)*t)
    for i in range(n):
        for j in range(m):
            d, e = (i+j) % 8, (i-j) % 8
            col = PALE if d == 0 or e == 0 else MID if (d in (4,) and e in (3, 4, 5)) or (e == 4 and d in (3, 5)) else BLUE
            quad(pt(i/n, j/m), pt((i+1)/n, j/m), pt((i+1)/n, (j+1)/m), pt(i/n, (j+1)/m), jit(col, .035), tuple(nor))


def cresting(p, q):
    """the blue ridge ornament"""
    p, q = np.array(p, float), np.array(q, float); beam3(p, q, .3, .3, MID)
    n = max(int(np.linalg.norm(q-p)/.9), 1)
    for i in range(n+1):
        c = p+(q-p)*i/n; lathe((float(c[0]), float(c[2])), [(.2, c[1]), (.08, c[1]+.45), (.17, c[1]+.62), (0, c[1]+.95)], 5, MID, cap=False)


def hip(a0, a1, b0, b1, y, rise):
    """a tiled hipped roof over a rectangle of the plan, ridge along the longer side"""
    C = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
    if a1-a0 >= b1-b0:
        r = min((b1-b0)/2, (a1-a0)/2); R = [(a0+r*.7, (b0+b1)/2), (a1-r*.7, (b0+b1)/2)]
        S = [(0, 1, R[1], R[0]), (1, 2, R[1], R[1]), (2, 3, R[0], R[1]), (3, 0, R[0], R[0])]
    else:
        r = min((a1-a0)/2, (b1-b0)/2); R = [((a0+a1)/2, b0+r*.7), ((a0+a1)/2, b1-r*.7)]
        S = [(0, 1, R[0], R[0]), (1, 2, R[1], R[0]), (2, 3, R[1], R[1]), (3, 0, R[0], R[1])]
    for i, j, r1, r0 in S:
        tiles(P3(C[i][0], y, C[i][1]), P3(C[j][0], y, C[j][1]), P3(r1[0], y+rise, r1[1]), P3(r0[0], y+rise, r0[1]))
    cresting(P3(R[0][0], y+rise, R[0][1]), P3(R[1][0], y+rise, R[1][1]))


def disc(f, u, y, r, e, col, n=12):
    for k in range(n):
        t0, t1 = 2*math.pi*k/n, 2*math.pi*(k+1)/n
        quad(f(u, y, e), f(u+r*math.cos(t0), y+r*math.sin(t0), e), f(u+r*math.cos(t1), y+r*math.sin(t1), e), f(u, y, e), jit(col, .04), up(f))


def rosette(f, u, y, r, e=.08):
    disc(f, u, y, r, e, BLUE, 8); disc(f, u, y, r*.45, e+.04, PALE, 6)


def light(f, u, y, w, h, frame_col=BRICK):
    """a window with a flat arch in a shaped brick frame"""
    r = w/2; arch(f, u, y, y+h-r*.7, r, (.80, .82, .80), frame_col, .02)


def house(f, ground=True):
    L = f.L
    if L < .3: return
    rect(f, 0, L, 0, 3.4, BRICK); rect(f, 0, L, 3.4, H, WALL)
    slab(f, 0, L, 0, .6, 0, .18, STEP)
    for k in range(7): slab(f, 0, L, .75+k*.38, .8+k*.38, 0, .03, DARKB)
    for y, o in ((3.4, .25), (11.6, .18), (15.6, .4)): slab(f, 0, L, y, y+.32, 0, o, BRICK)
    slab(f, 0, L, H-.1, H+.2, 0, .5, DARKB)
    if L < 2.4: return
    n = max(int(L/3.7+.5), 1); w = L/n
    for i in range(n):
        u = w*(i+.5); s = min(1.0, (w-.9)/2.6)
        if ground: light(f, u, 1.0, 1.4*s, 1.9, DARKB)
        light(f, u, 4.6, 1.7*s, 3.0); light(f, u, 8.6, 1.5*s, 2.4); light(f, u, 12.3, 2.1*s, 2.9)
        rosette(f, u, 11.15, .28)
        if i: rosette(f, w*i, 14.0, .36)


def gable(f, c, w, y, h):
    """the curved gable with its brick rim, round window and blue flowers"""
    K = [(1, 0), (1, .2), (.84, .22), (.74, .42), (.54, .48), (.47, .72), (.27, .78), (.2, .94), (0, 1)]
    for (x0, t0), (x1, t1) in zip(K, K[1:]):
        for e, o in ((.28, up(f)), (-.3, (-f.o[0], 0, -f.o[1]))):
            quad(f(c-x0*w/2, y+t0*h, e), f(c+x0*w/2, y+t0*h, e), f(c+x1*w/2, y+t1*h, e), f(c-x1*w/2, y+t1*h, e), jit(WALL, .02), o)
    for s in (-1, 1):
        for (x0, t0), (x1, t1) in zip(K, K[1:]): beam3(f(c+s*x0*w/2, y+t0*h, 0), f(c+s*x1*w/2, y+t1*h, 0), .8, .34, BRICK)
    slab(f, c-w/2, c+w/2, y-.1, y+.2, 0, .5, BRICK)
    r = w*.1; disc(f, c, y+h*.42, r+.3, .3, BRICK); disc(f, c, y+h*.42, r, .34, GLASS)
    for k in range(4):
        t = math.pi*k/4; beam3(f(c-r*math.cos(t), y+h*.42-r*math.sin(t), .38), f(c+r*math.cos(t), y+h*.42+r*math.sin(t), .38), .07, .05, PALE)
    for x, t, q in ((0, .72, .055), (-.3, .16, .045), (.3, .16, .045), (-.27, .48, .035), (.27, .48, .035)): rosette(f, c+x*w, y+t*h, q*w, .34)
    q = f.p(c, 0); lathe((float(q[0]), float(q[1])), [(.25, y+h), (.45, y+h+.5), (.12, y+h+.9), (.22, y+h+1.3), (0, y+h+1.9)], 8, BLUE, cap=False)


def turret(a, b, top=H+3.4):
    """a brick pier at a corner, standing over the eaves with a little cap"""
    q = at(a, b); c = (float(q[0]), float(q[1]))
    lathe(c, [(.85, 0), (.85, 3.4), (.62, 3.6), (.62, top-1.2), (.85, top-1.0), (.85, top-.6), (.55, top-.4), (.55, top+.9), (.8, top+1.1)], 8, BRICK)
    lathe(c, [(.8, top+1.1), (.62, top+1.7), (.18, top+2.1), (.26, top+2.5), (0, top+3.1)], 8, BLUE, cap=False)


def globe(c, y, r):
    n, m = 32, 18
    def p(i, j):
        t, v = 2*math.pi*i/n, -math.pi/2+math.pi*j/m
        return (c[0]+r*math.cos(v)*math.cos(t), y+r*math.sin(v), c[1]+r*math.cos(v)*math.sin(t))
    for i in range(n):
        for j in range(m):
            q = p(i+.5, j+.5); d = (q[0]-c[0], q[1]-y, q[2]-c[1])
            land = math.sin(d[0]*2.3+1)*math.sin(d[1]*2.9)+math.sin(d[2]*2.6+d[1]*1.4)*.8 > .45
            quad(p(i, j), p(i+1, j), p(i+1, j+1), p(i, j+1), jit(LAND if land else SEA, .03), d)


def tower():
    """the middle pavilion: a tall tiled pyramid with the globe held up on its point"""
    a0, a1, b0, b1, y0, y1 = 45.0, 55.6, 21.5, 32.7, 19.5, 32.0
    C = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
    for i in range(4):
        f = F(at(*C[i]), at(*C[(i+1) % 4]), [at(*p) for p in C])
        rect(f, 0, f.L, H-1, y0, WALL); slab(f, 0, f.L, y0-.4, y0, 0, .45, BRICK)
        for u in (.3, .5, .7): light(f, f.L*u, H+.6, 1.2, 2.2)
    m = ((a0+a1)/2, (b0+b1)/2); s = .7
    T = [(m[0]-s, m[1]-s), (m[0]+s, m[1]-s), (m[0]+s, m[1]+s), (m[0]-s, m[1]+s)]
    for i in range(4):
        j = (i+1) % 4; p0, p1, p2, p3 = P3(C[i][0], y0, C[i][1]), P3(C[j][0], y0, C[j][1]), P3(T[j][0], y1, T[j][1]), P3(T[i][0], y1, T[i][1])
        tiles(p0, p1, p2, p3); cresting(p0, p3)
    for a, b in C: turret(a, b, y0+.6)
    q = at(*m); c = (float(q[0]), float(q[1]))
    lathe(c, [(1.3, y1-.3), (1.5, y1+.2), (.7, y1+.6), (.5, y1+2.0)], 12, MID)
    for k in range(3):
        t = 2*math.pi*k/3+.4; d = (math.cos(t), math.sin(t)); o = lambda r, y: (c[0]+d[0]*r, y, c[1]+d[1]*r)
        beam3(o(1.6, y1+.3), o(.8, y1+1.4), .35, .35, MID); beam3(o(.8, y1+1.4), o(1.1, y1+2.6), .6, .5, MID)
        beam3(o(1.1, y1+2.6), o(1.5, y1+3.2), .2, .2, MID)
        lathe((c[0]+d[0]*1.35, c[1]+d[1]*1.35), [(0, y1+2.7), (.3, y1+3.0), (0, y1+3.35)], 8, MID, cap=False)
    globe(c, y1+4.6, 2.1)
    beam3((c[0], y1+6.6, c[1]), (c[0], y1+9.5, c[1]), .08, .08, DARKB)


def geology():
    for p, q in zip(OUT, OUT[1:]+OUT[:1]):
        house(F(p, q, OUT))
    for p, q in zip(YARD, YARD[1:]+YARD[:1]):
        f = F(p, q, YARD); f.a, f.d, f.o = f.p(f.L), -f.d, -f.o      # seen from inside the courtyard
        rect(f, 0, f.L, 0, H, WALL)
        for i in range(max(int(f.L/3.4), 1)):
            for y in (1.4, 5.0, 8.8, 12.4): window(f, f.L*(i+.5)/max(int(f.L/3.4), 1), y, 1.2, 2.3, False, .02)
    roof([OUT, YARD], H, (.28, .30, .33))
    hip(-.3, 10, -.3, 52.8, H+.15, 6.5); hip(39.5, 50.8, -.3, 52.8, H+.15, 6.5)
    hip(4, 45, -.3, 10.2, H+.15, 6.0); hip(4, 45, 42.6, 52.8, H+.15, 6.0)
    hip(46, 56.6, 10.4, 43.9, H+.15, 6.0); hip(-7.2, 5, 20, 36, H+.15, 5.0)
    tower()
    # the fronts: (the two ends on the plan, gables as (place along, width, height))
    for (p, q), G in (((( 56.6, 10.5), (56.6, 43.7)), ((.5, 11.0, 9.0), (.12, 5.6, 5.2), (.88, 5.6, 5.2))),
                      (((0, 0), (49.9, 0)), ((.5, 8.6, 7.4), (.12, 5.4, 4.8), (.88, 5.4, 4.8))),
                      (((.6, 52.9), (47.5, 52.7)), ((.5, 8.6, 7.4), (.14, 5.4, 4.8), (.86, 5.4, 4.8))),
                      (((0, 0), (0, 16)), ((.5, 7.0, 5.6),)), (((0, 37), (0, 53)), ((.5, 7.0, 5.6),))):
        f = F(at(*p), at(*q), [at(25, 26), at(p[0]*.99+.25, p[1]*.99+.26), at(q[0]*.99+.25, q[1]*.99+.26)])
        for t, w, h in G: gable(f, f.L*t, w, H, h)
    for a, b in ((0, 0), (50, 0), (.6, 53), (50.8, 52.7), (56.5, 10.5), (56.6, 43.7), (56.5, 21.5), (56.5, 32.7), (25, 0), (24, 53), (0, 16), (0, 37)):
        turret(a, b)
    # the door to Stefánia út, its steps and the hood over it
    f = F(at(56.6, 22), at(56.6, 32), [at(25, 26), at(56, 23), at(56, 31)]); c = f.L/2
    rect(f, c-2.6, c+2.6, .6, 6.4, WALL, .3)
    arch(f, c, .9, 3.6, 1.7, DOOR, BRICK, .34); rect(f, c-1.7, c+1.7, .9, 3.6, DOOR, .46); slab(f, c-.05, c+.05, .9, 3.6, .46, .5, DARKB)
    for k in range(5): slab(f, c-4+k*.3, c+4-k*.3, k*.18, (k+1)*.18, 0, 2.6-k*.45, STEP)
    for s in (-1, 1): beam3(f(c+s*2.6, 6.2, .4), f(c, 7.2, .4), .4, .3, BRICK)
    rosette(f, c, 9.6, .7, .1)


if __name__ == '__main__':
    geology()
    save('geology', views=[((3262, -958, 22), (3190, -893, 17)), ((3240, -810, 60), (3178, -888, 14)), ((3222, -932, 3), (3198, -908, 12))], centre=(3177, -888))

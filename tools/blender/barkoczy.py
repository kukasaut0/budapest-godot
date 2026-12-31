"""Hadik-Barkoczy palace, Muzeum utca 5: see measures/barkoczy.json. Extras: the pediments of the first floor, the portal (pedestals, door top,
the two reclining figures and the head over the arch), the balcony's stone posts and iron scrolls, the diamond stones, the box frames of the added top floor"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('barkoczy', 3392155); h.build(); f = h.front['0']
PINK, STONE, DARK, IRON = (.68, .52, .43), (.70, .56, .48), (.38, .09, .07), (.08, .08, .08)
AX = [2.7, 5.52, 8.35, 11.28, 14.55, 17.8, 21.22, 24.1, 27.0]; C = 14.55

def tri(u, y, w, hh, e):
    """a pediment: flat cornice, the field, and the two raking mouldings"""
    f.bar(u-w, u+w, y, y+.14, PINK, e+.32, e)
    y += .14; quad(f(u-w+.2, y, e+.12), f(u+w-.2, y, e+.12), f(u, y+hh-.12, e+.12), f(u, y+hh-.12, e+.12), (.58, .43, .36), f.O)
    for k in (-1, 1):
        a, b, c, d = (u+k*w, y), (u, y+hh), (u, y+hh+.14), (u+k*w, y+.12)
        quad(f(*a, e+.3), f(*b, e+.3), f(*c, e+.3), f(*d, e+.3), PINK, f.O)
        quad(f(*d, e), f(*c, e), f(*c, e+.3), f(*d, e+.3), PINK, (0, 1, 0)); quad(f(*a, e), f(*b, e), f(*b, e+.3), f(*a, e+.3), PINK, (0, -1, 0))
        quad(f(*a, e), f(*a, e+.3), f(*d, e+.3), f(*d, e), PINK, (k*f.d[0], 0, k*f.d[1]))

for u in AX:      # first floor: frieze and a wide pediment over each window
    f.bar(u-.82, u+.82, 10.27, 10.6, PINK, .11)
    tri(u, 10.6, 1.2, .66, 0.)
for u in [2.7, 5.75, 8.65, 11.85, 14.85, 17.95, 21.1, 24.05, 27.0]:      # top floor: deep plain box frames, narrowing towards the glass
    for k in (-1, 1): f.bar(*sorted((u+k*.78, u+k*1.02)), 16.05, 18.3, (.86, .84, .79), .24)
    f.bar(u-.78, u+.78, 18.06, 18.3, (.86, .84, .79), .24); f.bar(u-.78, u+.78, 16.05, 16.19, (.72, .70, .66), .2)
    f.bar(u-.64, u+.64, 17.76, 17.9, (.80, .78, .73), .1)

def diamond(u, y, w, hh, e, col):
    """a stone cut to a flat point"""
    p = [(u-w, y-hh), (u+w, y-hh), (u+w, y+hh), (u-w, y+hh)]
    for i in range(4):
        a, b = p[i], p[(i+1) % 4]; quad(f(*a, e), f(*b, e), f(u, y, e+.13), f(u, y, e+.13), jit(col, .03), f.O)
for u in (1.0, 4.1, 6.9, 9.75, 19.8, 22.6, 25.45, 28.2): diamond(u, .88, .52, .27, .09, (.66, .49, .41))
for u in [2.75, 5.52, 8.27, 11.28, 18.05, 21.3, 24.1, 27.0]:      # the brackets under the ground floor sills
    for k in (-1, 1):
        x = u+k*.56; f.bar(x-.11, x+.11, 2.24, 2.45, STONE, .24); f.bar(x-.09, x+.09, 2.02, 2.24, STONE, .15)

# the portal
for u in (12.55, 16.55):
    f.bar(u-.47, u+.47, 0, .55, (.56, .54, .50), .68); f.bar(u-.41, u+.41, .55, 1.48, PINK, .62); f.bar(u-.49, u+.49, 1.48, 1.7, STONE, .7)
    diamond(u, 1.02, .3, .34, .63, STONE)
    f.bar(u-.42, u+.42, 5.6, 5.95, STONE, .66)
    for y in (2.75, 2.95): f.bar(u-.31, u+.31, y, y+.07, STONE, .73, .2)
for k in (-1, 1): f.bar(*sorted((C+k*1.23, C+k*1.66)), 3.56, 3.8, STONE, .18)
g = -.15
f.bar(C-1.225, C+1.225, 3.02, 3.72, DARK, g); f.bar(C-1.225, C+1.225, 3.72, 3.86, DARK, g+.08, g)
f.bar(C-.035, C+.035, 3.86, 4.98, DARK, g+.07, g)      # the upright of the fanlight
for k in (-1, 1):
    x0, x1 = sorted((C+k*.14, C+k*1.06)); f.bar(x0, x1, 3.16, 3.58, (.46, .13, .10), g+.04, g)

def limb(a, b, ra, rb, col):
    """a rounded arm, body or leg between two points (u, h, e)"""
    d = np.subtract(b, a).astype(float); d /= np.linalg.norm(d); p = np.cross(d, (0, 0, 1.)); p /= np.linalg.norm(p); q = np.cross(d, p); n = 7
    ring = lambda c, r, t: f(*(np.add(c, r*(p*math.cos(t)+q*math.sin(t)))))
    for i in range(n):
        t0, t1 = 2*math.pi*i/n, 2*math.pi*(i+1)/n; m = p*math.cos((t0+t1)/2)+q*math.sin((t0+t1)/2)
        quad(ring(a, ra, t0), ring(a, ra, t1), ring(b, rb, t1), ring(b, rb, t0), col, (f.d[0]*m[0]+f.O[0]*m[2], m[1], f.d[1]*m[0]+f.O[2]*m[2]))
def ball(u, y, e, r, col):
    p = f(u, y, e); lathe((p[0], p[2]), [(0, y-r*1.1), (r*.75, y-r*.75), (r, y), (r*.75, y+r*.75), (0, y+r*1.1)], 8, col)

FIG = (.73, .61, .53)
for k in (-1, 1):      # a woman reclining in each spandrel: head towards the keystone, drapery falling towards the column
    P = lambda du, y, e=.14: (C+k*du, y, e)
    CLOTH = (.69, .57, .49)
    for q in (((1.0, 4.98), (1.36, 5.04), (1.68, 4.42), (1.3, 4.36)), ((1.3, 4.36), (1.68, 4.42), (1.66, 3.86), (1.36, 3.86))):      # her cloak behind
        quad(*(f(*P(du, y, .115)) for du, y in q), (.64, .52, .44), f.O)
    ball(C+k*1.02, 5.28, .25, .17, FIG); ball(C+k*1.0, 5.37, .22, .14, (.66, .54, .46))      # face and hair
    limb(P(1.07, 5.12, .2), P(1.15, 5.0, .2), .1, .15, FIG)
    limb(P(1.15, 5.03, .19), P(1.33, 4.62, .2), .25, .22, FIG); ball(C+k*1.34, 4.58, .2, .23, CLOTH)
    limb(P(1.34, 4.58, .2), P(1.26, 4.24, .25), .23, .18, CLOTH); limb(P(1.26, 4.24, .25), P(1.5, 3.9, .15), .19, .15, CLOTH)
    for d in (-.14, .03, .18): limb(P(1.37+d*.5, 4.55, .27), P(1.48+d, 3.86, .15), .06, .1, (.65, .53, .45))      # folds
    limb(P(1.1, 4.96, .3), P(1.16, 4.64, .34), .1, .085, FIG); limb(P(1.16, 4.64, .34), P(.98, 4.72, .28), .085, .065, FIG)
    limb(P(1.24, 5.0, .23), P(1.55, 4.72, .24), .1, .085, FIG); limb(P(1.55, 4.72, .24), P(1.62, 4.36, .2), .085, .065, FIG)
ball(C, 5.12, .2, .19, FIG); f.bar(C-.3, C+.3, 5.34, 5.5, STONE, .26); limb((C, 4.98, .2), (C, 4.72, .2), .12, .05, FIG)

a, c = 1.225, math.cos(math.pi/10)      # the kit leaves a sliver open at the left foot of the arch
quad(f(C-a, 3.775, g+.004), f(C-a*c, 3.775, g+.004), f(C-a*c, 4.154, g+.004), f(C-a, 3.79, g+.004), GLASS, f.O)

# the balcony: stone posts and the scrolls of the iron
for u in (9.98, 12.3, 14.55, 16.8, 19.12):
    f.bar(u-.17, u+.17, 7.65, 8.72, PINK, 1.52, 1.18); f.bar(u-.22, u+.22, 8.72, 8.86, STONE, 1.57, 1.13)
for i in range(29):
    u = 9.98+.16+i*.32
    if min(abs(u-x) for x in (9.98, 12.3, 14.55, 16.8, 19.12)) < .3: continue
    for y in (7.98, 8.42):
        for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            a, b = (u+dx*.14*(dy < 0), y+dy*.18*(dx > 0)), (u+dx*.14*(dy > 0), y+dy*.18*(dx < 0))
            if dx*dy < 0: a, b = (u+dx*.14, y), (u, y+dy*.18)
            else: a, b = (u, y+dy*.18), (u+dx*.14, y)
            quad(f(a[0], a[1]-.016, 1.352), f(b[0], b[1]-.016, 1.352), f(b[0], b[1]+.016, 1.352), f(a[0], a[1]+.016, 1.352), IRON, f.O)
for u in (.45, 9.7, 20.0): f.bar(u-.06, u+.06, 6.8, 15.0, (.45, .46, .46), .14)      # rain pipes
h.save()

"""The Lutheran church on Deák tér (Pollack Mihály), after photographs: cream walls, four Doric pilasters and a
pediment on the square, a lunette over the door, tall arched windows on the sides, gilt cross, a blue vaulted roof."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import quad, P, box, save
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.82, .79, .65), (.72, .69, .56), (.88, .86, .74), (.66, .64, .56)
classical.FRAME, classical.DOOR = (.62, .62, .54), (.42, .42, .32)
from classical import *

GOLD, ROOF, LEAD = (.85, .66, .22), (.28, .37, .52), (.40, .46, .55)
A, B, C, D = np.array((-46.1, 32.0)), np.array((-36.4, 14.9)), np.array((-1.9, 34.9)), np.array((-12.5, 52.7))
MID = (A+B+C+D)/4
TOP, ATT = 13.4, 15.8


def side(a, b, F=.35): return wall(a, b, (a+b)/2-MID, F)


def body(w):
    L = w.L
    w.rect(0, L, -2.5, TOP, classical.STONE, 0)
    w.slab(-.15, L+.15, -2.5, .9, classical.BASE, .2)
    entablature(w, -.3, L+.3, 10.7, TOP)
    for u in np.arange(.9, L-.5, 1.25):      # triglyphs
        for g in (-.17, 0, .17): w.slab(u+g-.055, u+g+.055, 11.3, 12.45, classical.WHITE, .2)
    quad(w(-.2, TOP, .1), w(L+.2, TOP, .1), w(L-.5, TOP, -.75), w(.5, TOP, -.75), LEAD, (0, 1, 0))      # the ledge
    w.rect(.5, L-.5, TOP, ATT, classical.STONE, -.7)
    w.slab(.3, L-.3, ATT-.35, ATT, classical.WHITE, -.35)


def pilaster(w, u, wd=1.55):
    w.slab(u-wd/2, u+wd/2, .9, 10.7, classical.WHITE, .3)
    w.slab(u-wd/2-.12, u+wd/2+.12, .9, 1.35, classical.WHITE, .42)
    w.slab(u-wd/2-.1, u+wd/2+.1, 10.05, 10.25, classical.WHITE, .42)
    w.slab(u-wd/2-.2, u+wd/2+.2, 10.4, 10.7, classical.WHITE, .52)


def gilt(w, u, h, e, s=1.0):
    """a little gilt palm ornament"""
    for k, (x, y) in enumerate(((-.9, .15), (-.55, .45), (-.2, .8), (0, 1.0), (.2, .8), (.55, .45), (.9, .15))):
        w.slab(u+(x-.17)*s, u+(x+.17)*s, h, h+y*s, GOLD, e)


def pediment(w, u0, u1, h0, rise, e):
    c = (u0+u1)/2; o = O(w)
    quad(w(u0, h0, .1), w(u1, h0, .1), w(c, h0+rise, .1), w(c, h0+rise, .1), classical.STONE, o)
    for a, b in ((u0, c), (u1, c)):
        ha, hb = h0, h0+rise
        for lo, hi, ee, col in ((-.35, 0, e, classical.WHITE), (0, .35, e+.2, classical.WHITE)):
            quad(w(a, ha+lo, ee), w(b, hb+lo, ee), w(b, hb+hi, ee), w(a, ha+hi, ee), col, o)
            quad(w(a, ha+hi, -.7), w(b, hb+hi, -.7), w(b, hb+hi, ee), w(a, ha+hi, ee), LEAD, (0, 1, 0))
            quad(w(a, ha+lo, .1), w(b, hb+lo, .1), w(b, hb+lo, ee), w(a, ha+lo, ee), classical.SHADE, (0, -1, 0))


# the front on Deák tér
w = side(A, B); L = w.L; c = L/2
body(w)
for u in (c-8.4, c-3.0, c+3.0, c+8.4): pilaster(w, u)
for s in (-1, 1):
    u = c+s*5.7
    for h0, h1 in ((1.6, 6.8), (7.9, 10.0)):      # sunk panels
        w.rect(u-1.55, u+1.55, h0, h1, classical.SHADE, .04)
        for hh in (h0-.12, h1): w.slab(u-1.67, u+1.67, hh, hh+.12, classical.WHITE, .12)
w.slab(c-2.2, c+2.2, 7.25, 7.65, classical.WHITE, .55)
for s in (-1, 1): w.slab(c+s*1.75-.18, c+s*1.75+.18, 6.6, 7.25, classical.WHITE, .35)
w.rect(c-1.65, c+1.65, .9, 6.55, classical.WHITE, .08)
w.rect(c-1.25, c+1.25, .9, 6.1, classical.DOOR, .12)
w.slab(c-.04, c+.04, .9, 6.1, (.25, .25, .2), .16)
for s in (-1, 1):
    for h0, h1 in ((1.3, 2.6), (2.9, 4.6), (4.9, 5.8)): w.slab(c+s*.65-.4, c+s*.65+.4, h0, h1, (.48, .48, .37), .17)
arch(w, c, 8.0, 8.1, 1.8, GLASS, .1)
archivolt(w, c, 8.1, 1.8, .3, .22)
for k in range(1, 6):      # the lunette's bars
    a = math.pi*k/6
    quad(w(c-.05, 8.1, .16), w(c+.05, 8.1, .16), w(c+1.75*math.cos(a)+.05, 8.1+1.75*math.sin(a), .16), w(c+1.75*math.cos(a)-.05, 8.1+1.75*math.sin(a), .16), classical.FRAME, O(w))
w.slab(c-2.2, c+2.2, 7.85, 8.05, classical.WHITE, .3)
for k in range(5): w.slab(c-3.2+k*.3, c+3.2-k*.3, -1.0, .18*(k+1), classical.BASE, 2.1-k*.4)      # steps
pediment(w, -.6, L+.6, TOP, 2.7, .75)
w.slab(c-.5, c+.5, 16.1, 16.5, classical.WHITE, .7)
gilt(w, c, 16.4, .7, 1.25)
w.slab(c-.1, c+.1, 17.3, 19.9, GOLD, .45); w.slab(c-.75, c+.75, 18.8, 19.02, GOLD, .46)
for u in (.1, L-.1): gilt(w, u, TOP+.3, .8, .75)

# the two long sides and the east end
for a, b, n in ((B, C, 5), (C, D, 3), (D, A, 5)):
    w = side(a, b); L = w.L; body(w)
    for u in (.85, L-.85): pilaster(w, u, 1.3)
    s = (L-3.4)/n
    for k in range(n):
        u = 1.7+(k+.5)*s
        arched(w, u, 3.6, 5.9, 2.3, 0)
        square(w, u, 1.3, 1.3, 1.5, 0, hood=False)
    w.slab(0, L, 2.95, 3.25, classical.WHITE, .18)


# the roof: a long vault, curved on all four sides
def ring(t):
    k = (1-math.cos(t*math.pi/2)); h = ATT+4.4*math.sin(t*math.pi/2); inn = 9.0*k
    ex, ey = (C-B)/np.linalg.norm(C-B), (B-A)/np.linalg.norm(B-A)
    pts = [A+ex*(.5+inn)+ey*(.3+inn), B+ex*(.5+inn)-ey*(.3+inn), C-ex*(.3+inn)-ey*(.3+inn), D-ex*(.3+inn)+ey*(.3+inn)]
    return [P(p[0], h, p[1]) for p in pts], pts, h


N = 9
for i in range(N):
    q0, p0, h0 = ring(i/N); q1, p1, h1 = ring((i+1)/N)
    for k in range(4):
        m = (p0[k]+p0[(k+1) % 4])/2-MID
        quad(q0[k], q0[(k+1) % 4], q1[(k+1) % 4], q1[k], ROOF, (m[0], 3, m[1]))
q, _, _ = ring(1.0); quad(q[0], q[1], q[2], q[3], ROOF, (0, 1, 0))
# round dormers
for t, side_ in ((.3, 0), (.3, 2)):
    _, p, h = ring(t)
    a, b = p[side_], p[(side_+1) % 4]
    for f in (.22, .78):
        m = a+(b-a)*f; v = wall(a+(b-a)*(f-.06), a+(b-a)*(f+.06), m-MID, .25); mid = v.L/2
        arch(v, mid, h-.2, h+.3, .7, LEAD, 0); arch(v, mid, h+.05, h+.3, .4, GLASS, .05)

save('deaktemplom', [((-85, 2, 9), (-30, 34, 9)), ((-20, -25, 25), (-26, 32, 9)), ((-75, -10, 30), (-25, 34, 8))], centre=(-24, 34))

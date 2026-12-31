"""The University Library on Ferenciek tere, after photographs: rusticated ground floor with round-headed openings, the
portico of four Corinthian columns under its pediment, the round corner with its columns and tiled dome, and the long side
on Reáltanoda utca."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import quad, P, box, lathe, save, jit
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.70, .50, .22), (.55, .39, .18), (.81, .71, .49), (.62, .44, .20)
classical.FRAME, classical.DOOR = (.30, .17, .11), (.17, .10, .07)
from classical import *

ST, WH, SH = classical.STONE, classical.WHITE, classical.SHADE
RED, TILE, LEAD, IRON, RELIEF = (.55, .26, .17), (.66, .42, .22), (.22, .24, .26), (.10, .10, .11), (.42, .26, .18)
TOP = 18.6


def ground(w, u0, u1):
    rusticated(w, u0, u1, 7.0); w.rect(u0, u1, 7.0, TOP, ST, 0)
    w.slab(u0, u1, 7.0, 7.3, WH, .35); w.slab(u0, u1, 7.3, 8.1, ST, .14); w.slab(u0, u1, 8.1, 8.35, WH, .3)
    entablature(w, u0, u1, 16.6, TOP)


def bay(w, u):
    arched(w, u, 2.0, 4.1, 1.7, .12); archivolt(w, u, 5.25, .98, .35, .24)
    # first floor: the hooded window between small columns
    arched(w, u, 8.8, 3.9, 1.6, 0)
    for s in (-1, 1): column(w, u+s*1.35, 8.4, 12.9, .14, .3, n=8)
    w.slab(u-1.7, u+1.7, 12.9, 13.3, WH, .5)
    for i in range(6):
        t0, t1 = i/6, (i+1)/6
        w.slab(u-1.7+t0*1.7, u+1.7-t0*1.7, 13.3+t0*.8, 13.3+t1*.8, WH, .3)
    # attic floor: small arched window between painted panels
    arched(w, u, 14.4, 2.1, 1.05, 0)
    for s in (-1, 1): w.slab(u+s*1.05, u+s*1.95, 14.3, 16.3, RELIEF, .07)
    w.slab(u-2.0, u+2.0, 14.05, 14.3, WH, .25)


def portico(w, u0, u1):
    p = (u1-u0)/3
    for i in range(3):
        u = u0+(i+.5)*p
        arch(w, u, -.3, 4.4, 1.55, classical.DOOR, .15); w.rect(u-.05, u+.05, -.3, 5.9, IRON, .18)
        archivolt(w, u, 4.4, 1.55, .5, .28)
        balustrade(w, u-p/2+.6, u+p/2-.6, 8.35, .1, 1.0)
        arched(w, u, 9.6, 6.0, 2.3, 0); w.slab(u-1.25, u+1.25, 12.9, 13.25, WH, .3)
        w.slab(u-1.3, u+1.3, 15.9, 16.4, RELIEF, .08)
    for k in range(4):
        u = u0+k*p
        w.slab(u-.75, u+.75, 8.35, 9.5, WH, .95)
        column(w, u, 9.5, 16.6, .46, .72)
    w.slab(u0-.8, u1+.8, 16.6, 17.15, WH, 1.15); w.slab(u0-.8, u1+.8, 17.15, 17.85, ST, 1.0); w.slab(u0-1.0, u1+1.0, 17.85, TOP, WH, 1.4)
    for u in np.arange(u0+1.2, u1-1.0, .42): w.slab(u, u+.22, 17.3, 17.7, IRON, 1.04)
    um, rise = (u0+u1)/2, 3.0
    quad(w(u0-.8, TOP, 1.0), w(u1+.8, TOP, 1.0), w(um, TOP+rise, 1.0), w(um, TOP+rise, 1.0), ST, O(w))
    for a, b, ha, hb in ((u0-1.0, um, TOP, TOP+rise), (um, u1+1.0, TOP+rise, TOP)):
        quad(w(a, ha, 1.45), w(b, hb, 1.45), w(b, hb+.45, 1.45), w(a, ha+.45, 1.45), WH, O(w))
        quad(w(a, ha+.45, .2), w(b, hb+.45, .2), w(b, hb+.45, 1.45), w(a, ha+.45, 1.45), LEAD, (0, 1, 0))
    statue(xz(w, um, 1.15), TOP+.1, .9)
    for s in (-1, 1):
        statue(xz(w, um+s*1.4, 1.15), TOP+.05, .7); statue(xz(w, um+s*2.7, 1.15), TOP+.02, .48)


nf, ns = np.array((-.816, .578)), np.array((.486, .874))
C, R = np.array((145.0, 572.2)), 5.0

# the front on Ferenciek tere, from north to the round corner
w = wall((122.0, 548.3), (140.9, 575.0), nf, .4); L = w.L
if np.dot(w.d, (1, 1)) < 0: raise SystemExit('front runs the wrong way')
ground(w, 0, L)
for u in (2.4, 7.0): bay(w, u)
portico(w, 10.6, L-7.4); bay(w, L-3.3)
for u in (.35, 4.7, 9.4, L-6.2, L-.35):
    w.slab(u-.4, u+.4, 8.35, 16.6, WH, .12)
balustrade(w, 0, 9.4, TOP, 0); balustrade(w, L-6.0, L, TOP, 0)

# the side on Reáltanoda utca
w = wall((147.4, 576.5), (196.8, 549.0), ns, .4); L = w.L
ground(w, 0, L)
for i in range(11):
    bay(w, (i+.5)*L/11)
for i in range(12):
    u = min(max(i*L/11, .35), L-.35); w.slab(u-.32, u+.32, 8.35, 16.6, WH, .12)
balustrade(w, 0, L, TOP, 0)

# the round corner: five faces with columns between
a0, a1 = math.atan2(nf[1], nf[0]), math.atan2(ns[1], ns[0])
pt = lambda t, r: C+r*np.array((math.cos(t), math.sin(t)))
N = 6
ang = [a0+(a1-a0)*i/N for i in range(N+1)]
for i in range(N):
    m = (ang[i]+ang[i+1])/2; o = (math.cos(m), math.sin(m))
    f = wall(pt(ang[i], R+.4), pt(ang[i+1], R+.4), o, 0.0); FL = f.L
    ground(f, -.05, FL+.05)
    arched(f, FL/2, 2.0, 4.1, 1.0, .12)
    if i % 2 == 1 or i == 0:
        arched(f, FL/2, 8.8, 3.9, 1.0, 0)
        f.slab(FL/2-.8, FL/2+.8, 12.9, 13.2, WH, .4)
        arched(f, FL/2, 13.9, 2.3, .9, 0)
for i in (0, 2, 4, 6):
    o = (math.cos(ang[i]), math.sin(ang[i]))
    f = wall(pt(ang[i]-.08, R+.4), pt(ang[i]+.08, R+.4), o, 0.0)
    f.slab(f.L/2-.5, f.L/2+.5, 8.35, 9.4, WH, .9); column(f, f.L/2, 9.4, 16.6, .34, .65)

# the drum and the tiled dome over the corner
c = (float(C[0]), float(C[1]))
lathe(c, [(5.6, TOP-.05), (0.0, TOP)], 24, LEAD)
lathe(c, [(5.0, TOP), (5.0, 19.0), (5.2, 19.2)], 24, WH)
for k in range(32):
    t = k*math.tau/32
    lathe(tuple(pt(t, 5.0)), [(.09, 19.2), (.17, 19.5), (.08, 19.95)], 6, WH)
lathe(c, [(5.2, 19.95), (5.2, 20.25), (4.9, 20.3)], 24, WH)
lathe(c, [(4.0, TOP), (4.0, 20.6), (4.25, 20.8), (3.95, 21.0), (3.95, 23.6), (4.3, 23.8), (4.5, 24.3), (4.0, 24.45)], 24, ST)
for k in range(8):
    t = (k+.5)*math.tau/8; o = np.array((math.cos(t), math.sin(t))); d = np.array((-o[1], o[0])); base = np.array(c)+o*4.0
    def at(s, h, e=0.0): q = base+d*s+o*e; return P(q[0], h, q[1])
    for r, col, e in ((.72, WH, .02), (.52, IRON, .06)):
        for i in range(10):
            a, b = math.tau*i/10, math.tau*(i+1)/10
            quad(at(0, 22.3, e), at(r*math.cos(a), 22.3+r*math.sin(a), e), at(r*math.cos(b), 22.3+r*math.sin(b), e), at(0, 22.3, e), col, (o[0], 0, o[1]))
    for s in (-1, 1): quad(at(s*1.05-.18, 21.0, .08), at(s*1.05+.18, 21.0, .08), at(s*1.05+.18, 23.6, .08), at(s*1.05-.18, 23.6, .08), WH, (o[0], 0, o[1]))
prof = [(4.15, 24.45), (4.05, 25.3), (3.75, 26.4), (3.2, 27.4), (2.4, 28.3), (1.35, 28.95)]
for j, (p0, p1) in enumerate(zip(prof, prof[1:])):
    for k in range(24):
        lathe(c, [p0, p1], 1, jit(TILE if (j+k) % 2 else RED, .04), k*math.tau/24, (k+1)*math.tau/24)
for k in range(8):
    lathe(c, [(r+.07, h) for r, h in prof], 1, LEAD, k*math.tau/8-.035, k*math.tau/8+.035)
lathe(c, [(1.5, 28.95), (1.6, 29.25), (1.0, 29.4), (1.0, 30.7), (1.35, 30.95), (1.1, 31.4), (.45, 31.9), (.3, 32.4), (.55, 32.8), (0, 33.5)], 12, LEAD)

save('konyvtar', [((88, 610, 14), (136, 566, 14)), ((110, 625, 30), (146, 572, 15)), ((200, 625, 45), (160, 562, 8))], centre=(160, 555))

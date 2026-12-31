"""The Holocaust Memorial Center on Páva utca: the restored corner synagogue (Baumhorn, 1924) and the museum of 2004 round its
court, on their mapped outlines, after photographs on Wikimedia Commons (looked at, not copied). No lettering.
blender -b --factory-startup -P tools/blender/holocaust.py [-- preview_folder]"""
import math, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
from museum import A, F, rect, slab, beam3
from classic import arch, roof

CREAM, PALE, PLINTH, TILE = (.78, .72, .56), (.82, .77, .63), (.55, .46, .44), (.42, .22, .16)
SAND = ((.74, .67, .54), (.68, .59, .46), (.77, .72, .61), (.62, .54, .43), (.71, .62, .49))
DARK, METAL, GLAZE, PAVE = (.10, .10, .11), (.45, .47, .48), (.22, .32, .34), (.30, .29, .29)
MUSEUM = [(1371.1, 1568.2), (1378.9, 1547.4), (1382.9, 1545.8), (1387.2, 1544.0), (1380.1, 1527.7), (1384.0, 1517.1), (1395.1, 1520.4), (1392.5, 1521.7), (1403.0, 1524.9), (1426.2, 1532.0), (1420.5, 1546.9), (1419.8, 1551.3), (1418.7, 1554.7), (1416.5, 1560.5), (1413.6, 1569.6), (1405.3, 1565.7), (1411.9, 1544.6), (1409.0, 1533.8), (1391.5, 1528.9), (1388.4, 1536.5), (1393.4, 1549.8), (1380.8, 1554.4), (1375.7, 1570.4)]
SHUL = [(1380.2, 1575.0), (1383.9, 1576.7), (1387.1, 1570.4), (1385.4, 1565.5), (1392.0, 1562.8), (1399.0, 1559.9), (1400.7, 1565.3), (1405.3, 1565.7), (1413.6, 1569.6), (1411.0, 1576.7), (1403.9, 1596.0), (1377.2, 1581.5)]
ANNEX = [(1371.1, 1568.2), (1369.2, 1567.4), (1365.8, 1574.9), (1377.2, 1581.5), (1380.2, 1575.0), (1381.1, 1573.2), (1375.7, 1570.4)]
MH, SH, TOP = 8.6, 12.4, 17.0
random.seed(7)


def edges(ring): return [F(a, b, ring) for a, b in zip(ring, ring[1:]+ring[:1])]


def ashlar(f, y0, y1, e=0.):
    y = y0
    while y < y1-.05:
        u, h = 0, min(.85, y1-y)
        while u < f.L-.01:
            w = random.uniform(1.0, 2.1); w = f.L-u if f.L-u-w < .5 else w
            rect(f, u+.012, u+w-.012, y+.012, y+h-.012, random.choice(SAND), e+.02); u += w
        rect(f, 0, f.L, y, y+h, (.45, .40, .33), e); y += h


def museum():
    for f in edges(MUSEUM):
        mx, mz = f.p(f.L/2)
        glass = 1400 < mx < 1413 and 1533 < mz < 1566 and f.o[0] < -.5      # the leaning glass wall on the court's east side
        if glass:
            ashlar(f, -3, .6)
            rect(f, 0, f.L, .6, MH, GLAZE, 0)
            for y in np.arange(1.4, MH, .72): slab(f, 0, f.L, y, y+.06, 0, .12, METAL)
            for u in np.linspace(.3, f.L-.3, max(int(f.L/3.2), 2)):
                beam3(f(u, 0, 1.0), f(u, MH+.3, .2), .55, .55, SAND[0])
        else:
            ashlar(f, -3, MH)
            if f.L > 4:
                for u in np.arange(1.8, f.L-1.2, 2.9):
                    rect(f, u, u+.34, 1.6, 4.6, DARK, .05); slab(f, u-.08, u+.42, 1.45, 1.6, 0, .12, SAND[2])
                if f.L > 7:
                    u0, u1 = f.L*.2, f.L*.75; rect(f, u0, u1, 5.6, 7.7, DARK, .05)
                    for y in np.arange(5.7, 7.7, .22): slab(f, u0, u1, y, y+.07, 0, .14, METAL)
        slab(f, -.1, f.L+.1, MH, MH+.3, -.3, .15, SAND[2])
        for u in np.arange(.4, f.L, 1.6): beam3(f(u, MH+.3, -.1), f(u, MH+.95, -.1), .06, .06, METAL)
        beam3(f(0, MH+.95, -.1), f(f.L, MH+.95, -.1), .08, .08, METAL)
    roof([MUSEUM], MH, (.33, .32, .31))
    for x, z in ((1384, 1560.5), (1388.5, 1558.5), (1393, 1556.5), (1397.5, 1554), (1391, 1543), (1400, 1539.5)):      # the standing stones of the court
        for k in range(int((MH+.6)/.85)):
            box((x, z), (.95, -.3), k*.85, k*.85+.83, .8, .8, jit(random.choice(SAND), .03))
    for x, z in ((1387, 1557.5), (1394.5, 1553)):
        box((x, z), (.95, -.3), 0, .5, 2.2, .7, SAND[2])
    box((1396, 1547.5), (.95, -.3), 0, .06, 7, 4.5, SAND[2])


def lancets(f, c):
    """a tall window of the synagogue: three lights, small round heads, under a pointed hood"""
    def light(u, y0, y1, r):
        rect(f, u-r, u+r, y0, y1, DARK, .05)
        for k in range(6):
            a, b = math.pi*k/6, math.pi*(k+1)/6; q = lambda t: f(u-r*math.cos(t), y1+r*math.sin(t), .06)
            quad(q(a), q(b), f(u, y1, .06), f(u, y1, .06), DARK, (f.o[0], 0, f.o[1])); beam3(q(a), q(b), .09, .09, PALE)
        for m in (-r, r): slab(f, u+m-.05, u+m+.05, y0, y1, 0, .12, PALE)
        slab(f, u-r-.1, u+r+.1, y0-.14, y0, 0, .18, PALE)
        for y in np.arange(y0+1.0, y1, 1.0): slab(f, u-r, u+r, y, y+.05, 0, .09, PALE)
    for s, y in ((-.82, 8.2), (0, 9.0), (.82, 8.2)): light(c+s, 5.0, y, .3)
    for s, y in ((-.45, 9.7), (.45, 9.7), (0, 10.4)): light(c+s, y, y+.25, .2)
    for s in (-1, 1):
        beam3(f(c+s*1.55, 4.8, .14), f(c+s*1.55, 9.4, .14), .2, .2, PALE); beam3(f(c+s*1.55, 9.4, .14), f(c, 11.6, .14), .2, .2, PALE)


def synagogue():
    for f in edges(SHUL):
        rect(f, 0, f.L, -3, 3.3, PLINTH, 0); rect(f, 0, f.L, 3.3, SH, CREAM, 0)
        slab(f, 0, f.L, 3.2, 3.4, 0, .14, PALE)
        slab(f, -.15, f.L+.15, SH-.45, SH-.15, 0, .25, PALE); slab(f, -.2, f.L+.2, SH-.15, SH+.15, 0, .5, PALE)
        for u in (.25, f.L-.25): slab(f, u-.25, u+.25, 3.4, SH-.45, 0, .18, PALE)
        mz = f.p(f.L/2)[1]
        if f.L > 20:      # the front to Tűzoltó utca
            for i, c in enumerate((f.L*.2, f.L*.5, f.L*.8)):
                lancets(f, c)
                for u in (c-2.9, c+2.9): slab(f, u-.22, u+.22, 3.4, SH-.45, 0, .16, PALE)
                if i == 1: arch(f, c, 0, 2.6, .65, PALE, PALE, .03)
                else:
                    for s in (-.8, 0, .8): rect(f, c+s-.22, c+s+.22, 1.9, 4.1, DARK, .05); slab(f, c+s-.3, c+s+.3, 1.75, 1.9, 0, .16, PALE)
        elif f.L > 6 and mz < 1566:      # the gable front to the court
            c = f.L/2
            arch(f, c, 0, 2.4, .8, PALE, PALE, .03)
            for s in (-2.3, 0, 2.3): arch(f, c+s, 4.4, 6.9, .75, PALE, PALE, .02)
            for s, sp in ((-1.6, 9.2), (0, 10.0), (1.6, 9.2)): arch(f, c+s, 8.1, sp, .55, PALE, PALE, .02)
        elif f.L > 4:
            arch(f, f.L/2, 5.0, 8.6, .55, PALE, PALE, .02)
    # ---- roof: a ridge from the court gable to the street gable
    W, G0, G1, E, B, S = (np.array(p) for p in ((1380.2, 1575.0), (1385.4, 1565.5), (1399.0, 1559.9), (1413.6, 1569.6), (1403.9, 1596.0), (1377.2, 1581.5)))
    n, s = (G0+G1)/2, (S+B)/2
    at = lambda p, h: P(p[0], h, p[1])
    Y = SH+.15
    for a, b in ((S, W), (W, G0)): quad(at(a, Y), at(b, Y), at(n, TOP), at(s, TOP), jit(TILE, .04), (-.6, 1, 0))
    quad(at(G0, Y), at(n, TOP), at(n, TOP), at(S, Y), jit(TILE, .04), (-.6, 1, 0))
    for a, b in ((G1, E), (E, B)): quad(at(a, Y), at(b, Y), at(s, TOP), at(n, TOP), jit(TILE, .04), (.6, 1, 0))
    for a, m, b, o in ((G0, n, G1, n-s), (S, s, B, s-n)):      # the two gables
        o = o/np.linalg.norm(o)
        quad(at(a, Y), at(b, Y), at(m, TOP), at(m, TOP), jit(CREAM, .02), (o[0], 0, o[1]))
        for p in (a, b): beam3(at(p+o*.12, Y), at(m+o*.12, TOP+.1), .5, .35, PALE)
    roof([SHUL], SH, (.36, .24, .2))
    o = (n-s)/np.linalg.norm(n-s); t = np.array((-o[1], o[0]))      # the two tablets on the court gable
    for k in (-.45, .45):
        c = n+o*.15+t*k
        box(tuple(c), tuple(t), SH+1.0, SH+2.4, .8, .15, PALE)
        for h in (1.35, 1.65, 1.95): box(tuple(c+o*.09), tuple(t), SH+h, SH+h+.06, .55, .05, DARK)


def annex():
    for f in edges(ANNEX):
        ashlar(f, -3, 5.0); slab(f, 0, f.L, 5.0, 5.3, -.3, .15, SAND[2])
    roof([ANNEX], 5.0, (.33, .32, .31))


museum(); synagogue(); annex()
save('holocaust', views=[((1340, 1625, 14), (1395, 1570, 6)), ((1394, 1520, 26), (1396, 1558, 2)), ((1340, 1500, 30), (1400, 1555, 4))], centre=(1395, 1555))

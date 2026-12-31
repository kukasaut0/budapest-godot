"""Europeum, Blaha Lujza tér at the József körút (2007): blender -b --factory-startup -P tools/blender/europeum.py
x and z are the city's own, heights count from the street. Pale travertine over a tall two-floor base of shops,
five floors of narrow windows, the tall stone frame with blue glass at the north-eastern corner, the recessed
entrance on the boulevard and a glass storey on the roof. No signs."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *

STONE, BASE, JOINT = (.72, .66, .55), (.52, .45, .37), (.58, .52, .43)
DARK, STEEL, BLUE, ROOF = (.13, .14, .15), (.55, .57, .60), (.12, .20, .32), (.45, .44, .42)
H = 26.0
OUT = [(1109,192),(1172,189),(1170,150),(1107,144)]


def bays(L, w):
    n = max(int(round(L/w)), 1); return [(L*i/n, L*(i+1)/n) for i in range(n)]


def front(a, b, ring, corner=None, door=None):
    f = F(a, b, ring)
    rect(f, 0, f.L, 0, H, STONE)
    for y in range(10, 26, 1): slab(f, 0, f.L, y-.015, y+.015, 0, .012, JOINT)
    slab(f, 0, f.L, 9.0, 9.7, 0, .45, STONE)
    slab(f, 0, f.L, H-.3, H+.3, -.3, .4, STONE)
    B = bays(f.L, 6.4)
    for u0, u1 in B+[(f.L, f.L)]: slab(f, max(u0-.6, 0), min(u0+.6, f.L), 0, 9.0, 0, .55, BASE)
    for u0, u1 in B:
        rect(f, u0+.6, u1-.6, .1, 3.9, GLASS, .05)
        slab(f, u0+.6, u1-.6, 3.9, 4.8, 0, .3, DARK)
        rect(f, u0+.6, u1-.6, 4.8, 8.6, GLASS, .05)
        for v, _ in bays(u1-u0-1.2, 1.3): slab(f, u0+.6+v, u0+.66+v, .1, 8.6, .05, .11, STEEL)
    for row, y in enumerate((10.4, 13.5, 16.6, 19.7, 22.8)):
        for k, (u0, u1) in enumerate(bays(f.L, 3.2)):
            m = (u0+u1)/2; w = .95 if (k+row) % 3 else .65
            rect(f, m-w, m+w, y, y+2.2, GLASS, .04)
            slab(f, m-.04, m+.04, y, y+2.2, .04, .09, STEEL)
            slab(f, m-w-.08, m+w+.08, y-.14, y, 0, .12, STONE)
    if door:
        u0, u1 = door
        rect(f, u0, u1, .1, 9.0, DARK, .6)
        rect(f, u0+.6, u1-.6, .1, 3.6, GLASS, .65)
        for v, _ in bays(u1-u0-1.2, 1.6): slab(f, u0+.6+v, u0+.67+v, .1, 3.6, .65, .72, STEEL)
        slab(f, u0, u1, 4.2, 4.7, .6, 1.4, STEEL)
        for y in (6.0, 7.5): slab(f, u0, u1, y, y+.1, .6, .7, STEEL)
        for u in (u0, u1): slab(f, u-.5, u+.5, 0, 9.0, 0, .9, BASE)
    if corner:
        u0, u1 = corner
        rect(f, u0+1.4, u1-1.4, 9.7, H+2.4, BLUE, .5)
        for v, _ in bays(u1-u0-2.8, 1.5): slab(f, u0+1.4+v, u0+1.47+v, 9.7, H+2.4, .5, .57, STEEL)
        for y in range(11, 29, 3): slab(f, u0+1.4, u1-1.4, y, y+.1, .5, .58, STEEL)
        for u in (u0, u1-1.4): slab(f, u, u+1.4, 0, H+4.0, -1.0, 1.4, STONE)
        slab(f, u0+1.4, u1-1.4, H+2.4, H+4.0, -1.0, 1.4, STONE)
    return f


n = len(OUT)
for i in range(n):
    a, b = OUT[i], OUT[(i+1) % n]
    f = F(a, b, OUT)
    if i == 1:                                                                 # the boulevard, its right end at the square
        north_first = abs(f.p(0, 0)[1]-150) < 5
        corner, door = ((0, 10.5), (21, 32)) if north_first else ((f.L-10.5, f.L), (f.L-32, f.L-21))
        front(a, b, OUT, corner, door)
    elif i == 2:                                                               # the square
        ne_first = f.p(0, 0)[0] > 1150
        front(a, b, OUT, (0, 7.0) if ne_first else (f.L-7.0, f.L))
    else: front(a, b, OUT)
roof([OUT], H, ROOF)

PENT = [(1112,188),(1158,186),(1156,156),(1111,149)]
for i in range(4):
    f = F(PENT[i], PENT[(i+1) % 4], PENT)
    rect(f, 0, f.L, H, H+3.4, GLASS)
    for u, _ in bays(f.L, 1.8): slab(f, u, u+.08, H, H+3.4, 0, .07, STEEL)
    slab(f, 0, f.L, H+3.4, H+3.8, -.2, .7, STEEL)
roof([PENT], H+3.8, ROOF)
for x, z in ((1122, 162), (1134, 172), (1146, 164), (1128, 178)):
    box((x, z), (1, .06), H+3.8, H+3.8+random.uniform(1.0, 2.0), random.uniform(4, 7), 3.0, jit(STEEL, .08))

save('europeum', [((1220, 130, 12), (1160, 165, 12)), ((1140, 80, 25), (1140, 160, 12)), ((1230, 90, 70), (1140, 170, 10))], (1140, 169))

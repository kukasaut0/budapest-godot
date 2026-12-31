"""Budagyöngye shopping centre, Szilágyi Erzsébet fasor (1993): blender -b --factory-startup -P tools/blender/budagyongye.py [-- preview_folder]
x and z are the city's own, heights count from the street. Two storeys of pale brick with arched windows under a
storey of dark glass, glass corners, a railed roof garden; the bowed glass entrance with its curved white crown,
the row of coloured discs and the white round shapes on the roof. No signs."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *
from numpy import array as A

BRICK, JOINT, WHITE = (.76, .74, .70), (.64, .62, .58), (.88, .88, .86)
STEEL, DARK, ROOF, GREEN = (.52, .54, .57), (.20, .22, .25), (.50, .48, .45), (.18, .30, .12)
OUT = [(-4170,-2115),(-4149,-2094),(-4144,-2098),(-4133,-2084),(-4122,-2067),(-4102,-2087),(-4105,-2090),(-4101,-2094),(-4148,-2141),(-4169,-2116)]


def bays(L, w):
    n = max(int(round(L/w)), 1); return [(L*i/n, L*(i+1)/n) for i in range(n)]


def curtain(f, u0, u1, y0, y1, e=.1):
    rect(f, u0, u1, y0, y1, GLASS, e)
    for a, _ in bays(u1-u0, 1.3): slab(f, u0+a, u0+a+.07, y0, y1, e, e+.08, STEEL)
    for y in np.arange(y0, y1, 1.4): slab(f, u0, u1, y, y+.08, e, e+.09, STEEL)


import numpy as np
for i, a in enumerate(OUT):
    f = F(a, OUT[(i+1) % len(OUT)], OUT)
    rect(f, 0, f.L, 0, 10.4, BRICK)
    for y in np.arange(.5, 6.8, .5): slab(f, 0, f.L, y, y+.025, 0, .02, JOINT)
    if f.L > 8:
        for u0, u1 in bays(f.L-4, 3.4):
            m = 2+(u0+u1)/2
            rect(f, m-.75, m+.75, 1.0, 3.4, GLASS, .06)
            for k in range(8):
                a0, a1 = math.pi*k/8, math.pi*(k+1)/8
                quad(f(m, 3.4, .07), f(m+.75*math.cos(a0), 3.4+.75*math.sin(a0), .07), f(m+.75*math.cos(a1), 3.4+.75*math.sin(a1), .07), f(m, 3.4, .07), GLASS, (f.o[0], 0, f.o[1]))
                beam3(f(m+.83*math.cos(a0), 3.4+.83*math.sin(a0), .12), f(m+.83*math.cos(a1), 3.4+.83*math.sin(a1), .12), .14, .14, WHITE)
            slab(f, m-.04, m+.04, 1.0, 4.15, .06, .12, WHITE); slab(f, m-.75, m+.75, 3.36, 3.44, .06, .12, WHITE)
            slab(f, m-.9, m+.9, .85, 1.0, 0, .2, WHITE)
    slab(f, 0, f.L, 6.9, 7.3, 0, .3, WHITE)
    curtain(f, 0, f.L, 7.3, 10.4)
    slab(f, 0, f.L, 10.4, 10.9, -.3, .35, STEEL)
    for y in (11.4, 11.9): beam3(f(0, y, -.1), f(f.L, y, -.1), .08, .08, STEEL)
    for u, _ in bays(f.L, 2.0): beam3(f(u, 10.9, -.1), f(u, 11.9, -.1), .07, .07, STEEL)
    curtain(f, 0, min(3.2, f.L/2), 0, 10.4, .2)
    curtain(f, f.L-min(3.2, f.L/2), f.L, 0, 10.4, .2)
roof([OUT], 10.4, ROOF)

# the bowed entrance front on the south-western side
E = F((-4122,-2067), (-4149,-2094), OUT)      # the outline is recessed here: u runs from the south-east
m, half = E.L*.55, 10.5
arc = [(m-half+2*half*k/14, 1.0+2.6*math.sin(math.pi*k/14)) for k in range(15)]
for k in range(14):
    (u0, e0), (u1, e1) = arc[k], arc[k+1]
    nrm = (E.o[0], 0, E.o[1])
    for y0, y1, col in ((0, 3.6, GLASS), (3.6, 4.8, DARK), (4.8, 10.6, GLASS), (10.6, 13.2, WHITE)):
        quad(E(u0, y0, e0), E(u1, y0, e1), E(u1, y1, e1), E(u0, y1, e0), col, nrm)
    for y in (3.6, 4.8, 6.6, 8.6, 10.6, 13.2): beam3(E(u0, y, e0+.05), E(u1, y, e1+.05), .25 if y > 10 else .1, .25 if y > 10 else .1, WHITE)
    beam3(E(u0, 0, e0+.05), E(u0, 10.6, e0+.05), .09, .09, STEEL)
    quad(E(u0, 13.2, -5), E(u1, 13.2, -5), E(u1, 13.2, e1), E(u0, 13.2, e0), ROOF, (0, 1, 0))
    for y in (11.2, 11.8): beam3(E(u0, y, e0+.7), E(u1, y, e1+.7), .06, .06, STEEL)
for u, s in ((m-half, -1), (m+half, 1)):      # the ends of the bow, back to the recessed wall
    quad(E(u, 0, -5), E(u, 0, 1.0), E(u, 13.2, 1.0), E(u, 13.2, -5), BRICK, (s*E.d[0], 0, s*E.d[1]))
quad(E(m-half, 10.6, -5), E(m+half, 10.6, -5), E(m+half, 13.2, -5), E(m-half, 13.2, -5), WHITE, (-E.o[0], 0, -E.o[1]))
lathe(tuple(E.p(m, 3.6)), [(2.0, 0), (2.0, 3.2)], 24, GLASS)
lathe(tuple(E.p(m, 3.6)), [(2.2, 3.2), (2.2, 3.5), (0, 3.5)], 24, WHITE)


def disc(u, y, r, e, col, t=.2):
    for k in range(16):
        a0, a1 = TAU*k/16, TAU*(k+1)/16
        p0, p1 = (u+r*math.cos(a0), y+r*math.sin(a0)), (u+r*math.cos(a1), y+r*math.sin(a1))
        quad(E(u, y, e+t), E(*p0, e+t), E(*p1, e+t), E(u, y, e+t), col, (E.o[0], 0, E.o[1]))
        quad(E(*p0, e), E(*p1, e), E(*p1, e+t), E(*p0, e+t), col, (E.d[0]*math.cos(a0), math.sin(a0), E.d[1]*math.cos(a0)))
        quad(E(u, y, e), E(*p0, e), E(*p1, e), E(u, y, e), col, (-E.o[0], 0, -E.o[1]))


u = m+6.0
for r, col, y in ((.75,(.80,.10,.10),12.3), (.65,(.05,.55,.80),11.6), (.5,(.30,.70,.20),11.4), (.38,(.95,.80,.10),11.5), (.28,(.85,.20,.50),11.9),
                  (.33,(.45,.45,.47),12.2), (.42,(.90,.45,.08),12.3), (.55,(.45,.45,.47),12.0), (.6,(.22,.18,.55),11.6)):
    disc(u, y, r, 4.0, col); u -= r*2+.25
# the white round shapes over the roof
disc(m+1.0, 16.2, 2.6, 0, WHITE, .5); disc(m+3.6, 14.4, 2.0, .2, WHITE, .5); disc(m-1.8, 14.0, 1.6, .2, WHITE, .5)
box((-4136, -2103), (1, 1), 10.4, 14.0, 9, 6, WHITE)

# the roof garden
for x, z in ((-4165,-2115),(-4150,-2132),(-4125,-2112),(-4110,-2090),(-4124,-2074),(-4140,-2092)):
    lathe((x, z), [(0, 10.6), (1.1, 11.2), (1.2, 12.0), (.6, 12.8), (0, 13.0)], 8, GREEN)
for x, z in ((-4150,-2115),(-4140,-2122),(-4120,-2095),(-4132,-2110)):
    box((x, z), (1, 1), 10.4, 10.4+random.uniform(.8, 1.8), random.uniform(3, 6), random.uniform(2, 4), jit(STEEL, .08))

save('budagyongye', [((-4180, -2040, 14), (-4136, -2086, 7)), ((-4060, -2040, 30), (-4135, -2100, 6)), ((-4200, -2170, 45), (-4136, -2104, 5))], (-4136, -2104))

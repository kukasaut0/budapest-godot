"""Arena Mall, Kerepesi út 9 (2007): blender -b --factory-startup -P tools/blender/arena.py [-- preview_folder]
x and z are the city's own, heights count from the street. A long low house of white panels and glass ribbons, the
tall dark screen behind its diagonal grid at the western end, the round drum towards the east, plant on the roof and
a glass canopy over the western entrance. No signs."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *

WHITE, GREY, DARK = (.80, .80, .79), (.55, .57, .58), (.21, .23, .26)
STEEL, ROOF, MESH = (.45, .47, .50), (.52, .52, .51), (.68, .70, .73)
H = 16.0
OUT = [(2588.2,-160.8),(2605.7,-160.8),(2605.7,-151.2),(2683.4,-151.0),(2683.5,-160.6),(2740.2,-160.5),(2740.2,-151.1),
    (2827.8,-150.9),(2827.8,-160.2),(2851.0,-160.2),(2851.0,-149.9),(2956.7,-149.7),(2956.4,-38.2),(2586.9,-39.1),
    (2587.0,-67.8),(2584.5,-67.8),(2584.6,-97.0),(2588.0,-97.0),(2588.1,-124.6)]


def bays(L, w):
    n = max(int(round(L/w)), 1); return [(L*i/n, L*(i+1)/n) for i in range(n)]


for i, a in enumerate(OUT):
    f = F(a, OUT[(i+1) % len(OUT)], OUT)
    rect(f, 0, f.L, 0, H, WHITE)
    for y0, y1 in ((.4, 4.4), (6.4, 8.8), (11.0, 13.4)):
        rect(f, .2, f.L-.2, y0, y1, GLASS, .05)
        for u, _ in bays(f.L, 2.4): slab(f, u, u+.07, y0, y1, .04, .1, STEEL)
    slab(f, 0, f.L, 4.8, 5.4, 0, .5, GREY); slab(f, 0, f.L, H-.5, H+.5, -.3, .25, GREY)
    if f.L > 30:
        for u, _ in bays(f.L, 12)[1:]: slab(f, u-.25, u+.25, 0, H, 0, .2, WHITE)
roof([OUT], H, ROOF)

# the screen: a tall dark box, a grid of diagonals standing before all its faces
K = [(2592, -158), (2714, -158), (2714, -134), (2592, -134)]
Y0, Y1 = H, 34.0
for i in range(4):
    f = F(K[i], K[(i+1) % 4], K)
    rect(f, 0, f.L, Y0, Y1, DARK)
    h, step = Y1-Y0, 6.0
    u = -h
    while u < f.L:
        for up in (1, -1):
            # the piece of the line u + t (up or down) that lies on the face
            t0, t1 = max(0., -u), min(h, f.L-u)
            if t1-t0 > .5:
                y = (lambda t: Y0+t) if up > 0 else (lambda t: Y1-t)
                beam3(f(u+t0, y(t0), .35), f(u+t1, y(t1), .35), .22, .16, MESH)
        u += step
    for y in (Y0+.2, Y1-.2): slab(f, 0, f.L, y-.2, y+.2, 0, .5, STEEL)
roof([K], Y1, ROOF)

# the drum
c = (2850.0, -100.0)
lathe(c, [(30, H), (30, H+4)], 40, WHITE, cap=False); lathe(c, [(29.8, H+4), (29.8, H+7)], 40, GLASS, cap=False)
lathe(c, [(30.6, H+7), (30.6, H+8), (26, H+10), (15, H+12), (0, H+13)], 40, (.74, .75, .76))
for k in range(40):
    t = TAU*k/40; box((c[0]+30*math.cos(t), c[1]+30*math.sin(t)), (-math.sin(t), math.cos(t)), H, H+7, .3, .5, STEEL)

# plant and skylights
for x in range(2730, 2815, 17):
    for z in (-130, -103, -72):
        box((x, z), (1, 0), H, H+random.uniform(1.2, 2.6), random.uniform(5, 10), random.uniform(3, 6), jit(GREY, .08))
for z in (-118, -86):
    for s in (-1, 1): quad(P(2600, H+.4, z+s*5), P(2720, H+.4, z+s*5), P(2720, H+3, z), P(2600, H+3, z), GLASS, (0, 1, s))

# the western entrance under its glass canopy
E = F((2588.1, -124.6), (2588.0, -97.0), OUT)
rect(E, 2, E.L-2, .2, 11, GLASS, .2)
for u, _ in bays(E.L-4, 3): slab(E, 2+u, 2.14+u, .2, 11, .2, .3, STEEL)
slab(E, 0, E.L, 11.2, 11.6, 0, 7, STEEL)
quad(E(0, 11.7, 0), E(E.L, 11.7, 0), E(E.L, 13, 7), E(0, 13, 7), GLASS, (E.o[0], 2, E.o[1]))
for u in (1, E.L/2, E.L-1): lathe(tuple(float(v) for v in E.p(u, 6.4)), [(.25, 0), (.25, 11.3), (0, 11.31)], 10, STEEL)

save('arena', [((2540, -300, 45), (2730, -100, 14)), ((2660, -330, 4), (2660, -150, 20)), ((2900, -20, 90), (2780, -100, 10))], (2770, -100))

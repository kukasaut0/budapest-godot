"""Allee, Október huszonharmadika utca (2009): blender -b --factory-startup -P tools/blender/allee.py [-- preview_folder]
x and z are the city's own, heights count from the street. Grey metal sheets cut into slanting fields by strips of
greenish glass and dark joints, a pale stone foot with shop glass, a limestone eastern wing, the tall glass entrance to the square on the north-west with the three
joined discs, a planted roof with skylights and plant. No names."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *

METAL, SEAM, DARK = (.66, .67, .66), (.56, .58, .58), (.22, .23, .24)
TEAL, STONE, ROOF = (.48, .66, .64), (.78, .74, .66), (.50, .50, .46)
H = 17.0
OUT = [(-437,2379),(-392,2389),(-360,2396),(-358,2403),(-368,2449),(-404,2440),(-407,2454),(-374,2462),(-381,2494),
    (-396,2491),(-403,2517),(-388,2521),(-397,2562),(-405,2560),(-416,2614),(-472,2600),(-468,2595),(-485,2584),
    (-494,2588),(-517,2582),(-496,2511),(-491,2512),(-481,2470),(-490,2468),(-480,2425),(-446,2425),(-446,2417),(-437,2379)][:-1]
MID = (-432.0, 2495.0)


def bays(L, w):
    n = max(int(round(L/w)), 1); return [(L*i/n, L*(i+1)/n) for i in range(n)]


def strip(f, u0, y0, u1, y1, w, col, e):
    """a slanting band on the face, from (u0, y0) to (u1, y1)"""
    du = lambda u: min(max(u, 0.), f.L)
    quad(f(du(u0-w), y0, e), f(du(u0+w), y0, e), f(du(u1+w), y1, e), f(du(u1-w), y1, e), col, (f.o[0], 0, f.o[1]))


for i, a in enumerate(OUT):
    f = F(a, OUT[(i+1) % len(OUT)], OUT)
    mx, _, mz = f(f.L/2, 0, 0)
    if mx > -449 and mz < 2441:      # the eastern wing: limestone frames round long rows of windows
        rect(f, 0, f.L, 0, H, STONE)
        rect(f, .4, f.L-.4, .2, 4.0, GLASS, .05)
        for u, _ in bays(f.L, 2.8): slab(f, u, u+.1, .2, 4.0, .05, .14, DARK)
        for y0, y1 in ((5.6, 9.2), (10.4, 14.4)):
            rect(f, 1, f.L-1, y0, y1, GLASS, .06)
            for u, v in bays(f.L-2, 3.2): slab(f, 1+u, 1+u+(v-u)*.3, y0, y1, .06, .25, STONE); slab(f, 1+u+(v-u)*.65, 1+u+(v-u)*.68, y0, y1, .06, .14, DARK)
            slab(f, .6, f.L-.6, y1, y1+.35, 0, .55, STONE); slab(f, .6, f.L-.6, y0-.3, y0, 0, .55, STONE)
        slab(f, 0, f.L, H-.6, H+.6, -.25, .35, STONE)
        continue
    rect(f, 0, f.L, 5.0, H, METAL)
    rect(f, 0, f.L, 0, 5.0, STONE)
    rect(f, .4, f.L-.4, .2, 4.0, GLASS, .05)
    for u, _ in bays(f.L, 2.8): slab(f, u, u+.1, .2, 4.0, .05, .14, DARK)
    slab(f, 0, f.L, 4.85, 5.15, 0, .5, DARK)
    slab(f, 0, f.L, H-.15, H+.35, -.3, .25, DARK)
    for u, _ in bays(f.L, 1.3)[1:]: slab(f, u-.03, u+.03, 5.2, H-.15, 0, .03, SEAM)
    if f.L > 8:
        for u0, u1 in bays(f.L, 9.0):
            lean = random.uniform(-2.2, 2.2); u = (u0+u1)/2+random.uniform(-1.5, 1.5)
            strip(f, u-lean, 5.2, u+lean, H-.15, random.uniform(.3, .9), TEAL, .07)
            y = random.uniform(8, 14)
            strip(f, (u0+u1)/2, y-random.uniform(.6, 2), (u0+u1)/2, y+random.uniform(.6, 2), 0, DARK, .08)
            beam3(f(u0, y-random.uniform(-1.6, 1.6), .1), f(u1, y+random.uniform(-1.6, 1.6), .1), .12, .08, DARK)
roof([OUT], H, ROOF)

# the entrance to the square: a tall front of glass standing over the metal, the three discs on it; a second one on the west
def front(E, u0, u1, top):
    rect(E, u0, u1, .2, top, GLASS, .5)
    for u, _ in bays(u1-u0, 2.4): slab(E, u0+u, u0+u+.07, .2, top, .5, .58, METAL)
    for y, _ in bays(top-4.2, 2.8): slab(E, u0, u1, 4.2+y, 4.27+y, .5, .6, METAL)
    slab(E, u0-.4, u1+.4, top, top+.5, -.4, .9, METAL)
    for u in (u0-.5, u1): slab(E, u, u+.5, 0, top, 0, .9, METAL)
    slab(E, u0+2, u1-2, 4.0, 4.5, .5, 3.0, STONE)
    for u in (u0+2, u1-2.5): slab(E, u, u+.5, 0, 4.0, 2.4, 3.0, STONE)


W = F((-481, 2470), (-496, 2511), OUT)
front(W, 4, W.L-4, H-.4)
E = F((-480, 2425), (-446, 2425), OUT)
u0, u1 = 7.0, E.L-7.0
front(E, u0, u1, 21.0)


def disc(u, y, r, col, e):
    for k in range(20):
        a, b = TAU*k/20, TAU*(k+1)/20
        p, q = E(u+r*math.cos(a), y+r*math.sin(a), e), E(u+r*math.cos(b), y+r*math.sin(b), e)
        quad(E(u, y, e), p, q, E(u, y, e), col, (E.o[0], 0, E.o[1]))


um = (u0+u1)/2
C = [(um-2.2, 8.6, 1.7, (.30, .66, .25)), (um+1.7, 8.4, 1.9, (.05, .55, .82)), (um+.1, 11.8, 1.3, (.05, .55, .82))]
disc(*C[0], .75); disc(*C[1], .76); disc(*C[2], .77)
beam3(E(um+1.7, 8.4, .72), E(um+.1, 11.8, .72), .9, .1, (.05, .55, .82))

for x in range(-402, -376, 4):
    quad(P(x, H+.35, 2408), P(x+3.6, H+.35, 2408), P(x+3.6, H+.35, 2430), P(x, H+.35, 2430), GLASS, (0, 1, 0))
# the planted roof, its skylight over the mall street, the plant
for k in range(9):
    z = 2425+k*18
    for s, x0 in ((-1, -445), (1, -431)):
        quad(P(x0, H+.3, z), P(x0, H+.3, z+14), P(-438, H+2.6, z+14), P(-438, H+2.6, z), GLASS, (s, 1, 0))
    for zz in (z, z+14): quad(P(-445, H+.3, zz), P(-438, H+2.6, zz), P(-438, H+2.6, zz), P(-431, H+.3, zz), METAL, (0, 0, -1 if zz == z else 1))
for x, z in ((-465,2450),(-470,2490),(-470,2530),(-480,2565),(-415,2530),(-418,2565),(-410,2420),(-420,2475)):
    box((x, z), (1, .2), H, H+random.uniform(1.0, 2.4), random.uniform(6, 11), random.uniform(3, 6), jit(METAL, .08))
for x, z in ((-455,2465),(-458,2515),(-462,2560),(-420,2505),(-420,2590),(-445,2590),(-425,2410)):
    box((x, z), (1, .2), H, H+.25, random.uniform(8, 14), random.uniform(6, 12), jit((.34, .46, .22), .12))

save('allee', [((-520, 2340, 40), (-455, 2425, 8)), ((-270, 2350, 40), (-400, 2420, 8)), ((-620, 2650, 100), (-435, 2495, 8))], (-432, 2495))

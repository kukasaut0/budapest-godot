"""Campona, Nagytétényi út (1999): blender -b --factory-startup -P tools/blender/campona.py [-- preview_folder]
x and z are the city's own, heights count from the street. A long two-storey centre of ochre and brick-red walls,
glazed gables with teal steel lattices along the fronts, an arcade, the entrance tower under its gable and a row
of glass pyramids along the roof. No signs."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *
from museum import inside

OCHRE, BRICK, CREAM = (.66, .46, .24), (.50, .23, .16), (.82, .76, .62)
TEAL, DARK, ROOF, STEEL = (.10, .34, .30), (.18, .20, .22), (.52, .50, .47), (.62, .64, .66)
H = 11.0
OUT = [(-3021,10141),(-3005,10126),(-2991,10123),(-2975,10120),(-2943,10125),(-2913,10109),(-2896,10106),(-2885,10090),
       (-2858,10084),(-2844,10075),(-2839,10065),(-2788,10038),(-2801,10037),(-2838,9968),(-2801,9941),(-2774,9934),
       (-2765,9929),(-2696,9888),(-2680,9879),(-2658,9865),(-2638,9899),(-2660,9912),(-2620,9980),(-2598,9993),
       (-2608,10013),(-2697,10065),(-2745,10093),(-2775,10092),(-2826,10123),(-2875,10159),(-2949,10196),(-2964,10205),
       (-2961,10222),(-2997,10245),(-3042,10168),(-3019,10144)]


def bays(L, w):
    n = max(int(round(L/w)), 1); return [(L*i/n, L*(i+1)/n) for i in range(n)]


def gable(f, m, half, y0, y1, top, e=.35):
    """a wall with a glazed gable over it"""
    n = (f.o[0], 0, f.o[1])
    slab(f, m-half, m+half, 0, y1, 0, e, BRICK)
    rect(f, m-half+1.2, m+half-1.2, 4.6, y1-.8, GLASS, e+.03)
    for u, _ in bays(2*half-2.4, 1.6): slab(f, m-half+1.2+u, m-half+1.27+u, 4.6, y1-.8, e+.03, e+.1, STEEL)
    quad(f(m-half, y1, e), f(m+half, y1, e), f(m, top, e), f(m, top, e), GLASS, n)
    for a, b in (((m-half, y1), (m, top)), ((m, top), (m+half, y1)), ((m-half, y1), (m+half, y1))):
        beam3(f(a[0], a[1], e+.1), f(b[0], b[1], e+.1), .4, .4, TEAL)
    zig = [(m-half+2*half*k/8, y1 if k % 2 == 0 else y1+(top-y1)*(1-abs(k-4)/4)) for k in range(9)]
    for a, b in zip(zig, zig[1:]): beam3(f(a[0], a[1], e+.12), f(b[0], b[1], e+.12), .18, .18, TEAL)
    for s in (-1, 1):                                                          # its little roof running back
        quad(f(m+s*half, y1, e), f(m, top, e), f(m, top, -5), f(m+s*half, y1, -5), TEAL, (s*f.d[0], 1, s*f.d[1]))


for i, a in enumerate(OUT):
    f = F(a, OUT[(i+1) % len(OUT)], OUT)
    rect(f, 0, f.L, 0, H, OCHRE)
    for y in (1.1, 2.2): slab(f, 0, f.L, y-.04, y+.04, 0, .03, BRICK)
    slab(f, 0, f.L, H-1.8, H-1.0, 0, .1, BRICK)
    slab(f, 0, f.L, H-.15, H+.35, -.3, .35, CREAM)
    if f.L > 10:
        rect(f, .6, f.L-.6, .2, 3.6, GLASS, .05)
        for u, _ in bays(f.L-1.2, 2.4): slab(f, .6+u, .68+u, .2, 3.6, .05, .12, STEEL)
        slab(f, 0, f.L, 3.8, 4.4, 0, 2.2, CREAM)                               # the arcade
        for u, _ in bays(f.L, 6.0): slab(f, u, u+.4, 0, 3.8, 1.7, 2.1, CREAM)
        for u0, u1 in bays(f.L, 5.0):
            rect(f, (u0+u1)/2-1.1, (u0+u1)/2+1.1, 6.0, 8.0, GLASS, .05)
            slab(f, (u0+u1)/2-1.3, (u0+u1)/2+1.3, 8.0, 8.3, 0, .15, CREAM)
    if f.L > 30:
        for u0, u1 in bays(f.L, 36): gable(f, (u0+u1)/2, 7.0, 0, H+.6, H+5.4)
roof([OUT], H, ROOF)

# the entrance tower on the northern front
E = F((-2765,9929), (-2696,9888), OUT)
slab(E, E.L/2-9, E.L/2+9, H, H+4, -8, .8, DARK)
gable(E, E.L/2, 9.0, 0, H+4, H+11, 1.0)

# glass pyramids along the roof
axis, across = (.87, -.50), (.50, .87)
C = (-2805, 10048)
for k in (-4, -3, -2, -1, 0, 1, 2, 3):
    x, z = C[0]+axis[0]*k*24, C[1]+axis[1]*k*24
    if not all(inside(OUT, (x+dx, z+dz)) for dx in (-9, 9) for dz in (-9, 9)): continue
    q = [(x+axis[0]*u*6+across[0]*v*6, z+axis[1]*u*6+across[1]*v*6) for u, v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    top = P(x, H+4.5, z)
    for i in range(4):
        a, b = q[i], q[(i+1) % 4]
        out = ((a[0]+b[0])/2-x, 3, (a[1]+b[1])/2-z)
        quad(P(a[0], H+.6, a[1]), P(b[0], H+.6, b[1]), top, top, GLASS, out)
        beam3(P(a[0], H+.6, a[1]), top, .25, .25, TEAL)
        beam3(P(a[0], H+.6, a[1]), P(b[0], H+.6, b[1]), .3, .6, TEAL)
for k in range(-4, 4):
    for v in (-28, 26):
        x, z = C[0]+axis[0]*(k*24+9)+across[0]*v, C[1]+axis[1]*(k*24+9)+across[1]*v
        if not all(inside(OUT, (x+dx, z+dz)) for dx in (-7, 7) for dz in (-7, 7)): continue
        box((x, z), axis, H, H+random.uniform(1.0, 2.2), random.uniform(5, 10), random.uniform(3, 6), jit(STEEL, .08))

save('campona', [((-2660, 9800, 25), (-2745, 9925, 8)), ((-2990, 9960, 70), (-2830, 10060, 6)), ((-2640, 10160, 90), (-2830, 10050, 6))], (-2805, 10048))

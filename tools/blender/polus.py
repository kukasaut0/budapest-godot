"""Pólus Center, Szentmihályi út (1996): blender -b --factory-startup -P tools/blender/polus.py [-- preview_folder]
x and z are the city's own, heights count from the street. One very long low white hall, its glazed front to the
car park on the south-east with the great gabled entrance and two smaller ones, loading bays at the back and a
roof full of plant. No signs."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *
from museum import inside

WHITE, GREY, ACC, RED = (.82, .81, .78), (.62, .63, .64), (.16, .36, .52), (.66, .16, .13)
DARK, STEEL, ROOF = (.15, .17, .19), (.58, .60, .63), (.66, .66, .65)
H = 10.0
OUT = [(6271,-6032),(6323,-5993),(6330,-5982),(6337,-5990),(6392,-6061),(6405,-6051),(6425,-6062),(6435,-6053),(6481,-6100),
       (6558,-6197),(6582,-6198),(6605,-6171),(6661,-6131),(6732,-6212),(6689,-6239),(6672,-6254),(6666,-6268),(6685,-6291),
       (6656,-6322),(6635,-6320),(6619,-6313),(6584,-6343),(6560,-6315),(6543,-6329),(6520,-6301),(6509,-6310)]


def bays(L, w):
    n = max(int(round(L/w)), 1); return [(L*i/n, L*(i+1)/n) for i in range(n)]


def entrance(f, m, w, top):
    slab(f, m-w/2, m+w/2, 0, H+1.5, -4, 1.6, WHITE)
    rect(f, m-w/2+1.5, m+w/2-1.5, .1, H, GLASS, 1.63)
    for u, _ in bays(w-3, 2.0): slab(f, m-w/2+1.5+u, m-w/2+1.57+u, .1, H, 1.63, 1.7, STEEL)
    n = (f.o[0], 0, f.o[1])
    quad(f(m-w/2, H+1.5, 1.6), f(m+w/2, H+1.5, 1.6), f(m, top, 1.6), f(m, top, 1.6), GLASS, n)
    for s in (-1, 1):
        beam3(f(m+s*w/2, H+1.5, 1.75), f(m, top, 1.75), .7, .7, ACC)
        quad(f(m+s*w/2, H+1.5, 1.6), f(m, top, 1.6), f(m, top, -5), f(m+s*w/2, H+1.5, -5), ACC, (s*f.d[0], 1, s*f.d[1]))
    for u in (-w/4, 0, w/4): beam3(f(m+u, H+1.5, 1.72), f(m+u, top-(top-H-1.5)*abs(u)/(w/2), 1.72), .2, .2, STEEL)
    slab(f, m-w/2-2, m+w/2+2, 3.8, 4.6, 1.6, 5.5, RED)
    for u, _ in bays(w, 6.0): slab(f, m-w/2+u, m-w/2+u+.35, 0, 3.8, 4.9, 5.25, STEEL)


for i, a in enumerate(OUT):
    f = F(a, OUT[(i+1) % len(OUT)], OUT)
    rect(f, 0, f.L, 0, H, WHITE)
    slab(f, 0, f.L, 0, .6, 0, .1, GREY)
    slab(f, 0, f.L, H-.2, H+.5, -.3, .3, STEEL)
    if f.L < 7: continue
    for u, _ in bays(f.L, 6.0): slab(f, u, u+.08, .6, H-.2, 0, .04, GREY)
    front = f.o[0]+f.o[1] > .7                                                 # to the south-east
    if front and f.L > 20:
        slab(f, 0, f.L, H-2.4, H-1.2, 0, .15, ACC)
        rect(f, 1, f.L-1, .3, 4.0, GLASS, .05)
        for u, _ in bays(f.L-2, 3.0): slab(f, 1+u, 1.08+u, .3, 4.0, .05, .13, STEEL)
        slab(f, 0, f.L, 4.2, 4.9, 0, 2.4, GREY)
    elif f.L > 25:
        for u0, u1 in bays(f.L, 22.0):
            m = (u0+u1)/2
            rect(f, m-2.0, m+2.0, .3, 4.2, DARK, .05); slab(f, m-2.4, m+2.4, 4.3, 4.6, 0, 1.2, STEEL)
roof([OUT], H, ROOF)

fronts = sorted((F(OUT[i], OUT[(i+1) % len(OUT)], OUT) for i in range(len(OUT))), key=lambda f: -f.L*(f.o[0]+f.o[1] > .7))
main = fronts[0]
entrance(main, main.L/2, 24, H+9)
for f in fronts[1:3]: entrance(f, f.L/2, min(14, f.L*.6), H+5)

d = (.62, -.78)
for x in range(6280, 6730, 15):
    for z in range(-6335, -5990, 15):
        px, pz = x+random.uniform(-3, 3), z+random.uniform(-3, 3)
        if random.random() < .45 or not all(inside(OUT, (px+dx, pz+dz)) for dx in (-5, 5) for dz in (-5, 5)): continue
        if random.random() < .15: box((px, pz), d, H, H+.9, 9, 3, DARK, GLASS)
        else: box((px, pz), d, H, H+random.uniform(.8, 2.0), random.uniform(2.5, 6), random.uniform(2, 4), jit(STEEL, .1))

save('polus', [((6720, -5940, 90), (6520, -6170, 5)), ((6520, -6000, 30), (6500, -6140, 5)), ((6300, -6330, 200), (6500, -6170, 0))], (6500, -6170))

"""MOM Park, Alkotás út 53 (2001, Puhl Antal): blender -b --factory-startup -P tools/blender/momp.py [-- preview_folder]
x and z are the city's own, heights count from the street. A house of pale stone slabs with jointed faces, shop glass
under a canopy, bands of dark windows, a set-back top of greenish glass behind a railing, bronze mesh screens over the
glass of the eastern entrance, roof plant and a glass roof over the middle. No signs."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *

STONE, JOINT, DARK = (.74, .68, .58), (.60, .55, .47), (.20, .19, .18)
GREEN, BRONZE, ROOF = (.36, .50, .47), (.45, .37, .27), (.52, .51, .49)
H = 16.0
OUT = [(-2481.1,754.4),(-2479.0,788.7),(-2439.6,792.4),(-2440.9,801.5),(-2418.6,804.4),(-2417.7,794.6),(-2402.7,796.0),
    (-2403.7,805.9),(-2370.6,809.1),(-2368.3,786.5),(-2348.3,786.3),(-2339.7,789.2),(-2328.4,804.1),(-2334.0,740.8),
    (-2336.5,702.2),(-2342.1,698.3),(-2381.4,698.6),(-2381.3,706.6),(-2431.0,706.9),(-2431.1,699.0),(-2468.1,699.3),
    (-2473.3,707.3),(-2473.1,733.0),(-2458.0,732.8),(-2457.9,755.9),(-2481.1,754.4)][:-1]
MID = (-2405.0, 750.0)


def bays(L, w):
    n = max(int(round(L/w)), 1); return [(L*i/n, L*(i+1)/n) for i in range(n)]


for i, a in enumerate(OUT):
    f = F(a, OUT[(i+1) % len(OUT)], OUT)
    rect(f, 0, f.L, 0, H, STONE)
    for y in (6.4, 7.6, 10.0, 11.2, 13.6, 14.8): slab(f, 0, f.L, y-.025, y+.025, 0, .03, JOINT)
    for u, _ in bays(f.L, 1.8)[1:]: slab(f, u-.02, u+.02, 5.2, H, 0, .025, JOINT)
    # shops under a canopy
    rect(f, .3, f.L-.3, .2, 4.2, GLASS, .05)
    for u, _ in bays(f.L, 2.6): slab(f, u, u+.09, .2, 4.2, .05, .14, DARK)
    slab(f, 0, f.L, 4.4, 4.75, 0, 1.3, DARK)
    # windows: paired openings in two storeys, a dark attic band
    if f.L > 6:
        for u0, u1 in bays(f.L-1, 3.6):
            for y in (8.0, 11.6):
                rect(f, u0+1.2, u1+.0, y, y+1.7, GLASS, .06)
                slab(f, u0+1.15, u1+.05, y-.12, y, 0, .18, JOINT)
                slab(f, (u0+u1)/2+.55, (u0+u1)/2+.63, y, y+1.7, .06, .12, DARK)
    slab(f, 0, f.L, H-.35, H+.15, 0, .35, JOINT)

# the set-back top of greenish glass, its railing and flat roof
def inset(p, d):
    x, z = p; dx, dz = MID[0]-x, MID[1]-z; n = math.hypot(dx, dz); return (x+dx/n*d, z+dz/n*d)


TOP = [inset(p, 4.5) for p in OUT]
roof([OUT], H, ROOF)
for i, a in enumerate(TOP):
    f = F(a, TOP[(i+1) % len(TOP)], TOP)
    rect(f, 0, f.L, H, H+4, GREEN)
    for u, _ in bays(f.L, 1.6): slab(f, u, u+.06, H, H+4, 0, .06, DARK)
    slab(f, 0, f.L, H+4, H+4.5, -.2, .9, DARK)
for i, a in enumerate(OUT):
    f = F(a, OUT[(i+1) % len(OUT)], OUT)
    slab(f, 0, f.L, H+1.2, H+1.28, -.4, -.3, DARK)
    for u, _ in bays(f.L, 2.0): slab(f, u, u+.05, H, H+1.2, -.38, -.32, DARK)
roof([TOP], H+4.4, ROOF)

# the eastern entrance: tall glass between stone, bronze mesh hung before it
E = F((-2334.0, 740.8), (-2328.4, 804.1), OUT)
u0, u1 = E.L*.28, E.L*.72
rect(E, u0, u1, .2, 13.5, GLASS, .25)
for u, _ in bays(u1-u0, 3.0): slab(E, u0+u, u0+u+.12, .2, 13.5, .25, .35, DARK)
for y in (4.6, 9.0): slab(E, u0, u1, y, y+.25, .25, .45, DARK)
for a0, a1 in bays(u1-u0, 5.5):
    for k in range(int((a1-a0-.4)/.22)):
        u = u0+a0+.2+k*.22; slab(E, u, u+.04, 6.0, 12.6, .9, .94, BRONZE)
    for y in (6.0, 8.2, 10.4, 12.55): slab(E, u0+a0+.2, u0+a1-.2, y, y+.08, .88, .98, BRONZE)
slab(E, u0-1, u1+1, 4.5, 4.9, 0, 4.5, DARK)
for u in (u0-1.2, u1+1.2): slab(E, u-.8, u+.8, 0, H+1, 0, 1.0, STONE)

# the glass roof over the hall and the plant around it
for x in range(-2440, -2380, 6):
    a, b = (x, 738), (x+6, 764)
    for s, z0, z1 in ((-1, 738, 751), (1, 764, 751)):
        quad(P(x, H+4.6, z0), P(x+6, H+4.6, z0), P(x+6, H+7, z1), P(x, H+7, z1), GLASS, (0, 1, s))
    beam3(P(x, H+4.7, 738), P(x, H+7.05, 751), .15, .1, DARK); beam3(P(x, H+7.05, 751), P(x, H+4.7, 764), .15, .1, DARK)
for x, z in ((-2455,772),(-2430,778),(-2395,780),(-2365,770),(-2355,730),(-2370,715),(-2405,720),(-2448,718),(-2360,752)):
    box((x, z), (1, 0), H+4.4, H+4.4+random.uniform(1.0, 2.2), random.uniform(5, 9), random.uniform(3, 5), jit(ROOF, .1))

save('momp', [((-2230, 860, 50), (-2390, 755, 8)), ((-2270, 790, 3), (-2335, 770, 9)), ((-2520, 620, 70), (-2400, 750, 10))], (-2405, 750))

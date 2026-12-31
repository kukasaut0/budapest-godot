"""Árkád, Örs vezér tere (2002): blender -b --factory-startup -P tools/blender/arkad.py [-- preview_folder]
x and z are the city's own, heights count from the street. A sandy stone house with square window fields and shop
glass, a rounded glass corner and a rounded glass entrance bay towards the square, cars parked on the roof behind a
parapet, and the long glazed vaults with their round domes over the mall street. No signs."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *
from museum import inside

SAND, JOINT, DARK = (.74, .65, .50), (.62, .54, .42), (.20, .20, .21)
STEEL, PALE, ASPHALT = (.55, .57, .60), (.78, .76, .72), (.27, .27, .29)
H = 16.0
OUT = [(6511,-679),(6520,-624),(6534,-542),(6462,-530),(6455,-570),(6395,-560),(6275,-540),(6177,-524),(6163,-614),
    (6173,-624),(6245,-636),(6247,-623),(6433,-652),(6441,-653),(6439,-667),(6460,-671)]


def bays(L, w):
    n = max(int(round(L/w)), 1); return [(L*i/n, L*(i+1)/n) for i in range(n)]


for i, a in enumerate(OUT):
    f = F(a, OUT[(i+1) % len(OUT)], OUT)
    rect(f, 0, f.L, 0, H, SAND)
    for y in (6.9, 9.4, 11.9, 14.4): slab(f, 0, f.L, y-.03, y+.03, 0, .03, JOINT)
    rect(f, .3, f.L-.3, .2, 4.6, GLASS, .05)
    for u, _ in bays(f.L, 2.8): slab(f, u, u+.1, .2, 4.6, .05, .14, STEEL)
    slab(f, 0, f.L, 4.9, 5.4, 0, 1.0, DARK)
    if f.L > 9:
        for u0, u1 in bays(f.L-2, 8.0):
            v0, v1 = u0+2.0, u1
            rect(f, v0, v1, 7.0, 13.6, GLASS, .06)
            for k in range(1, 4): slab(f, v0+(v1-v0)*k/4-.04, v0+(v1-v0)*k/4+.04, 7.0, 13.6, .06, .12, DARK)
            slab(f, v0, v1, 10.2, 10.45, .06, .15, DARK)
            slab(f, v0-.15, v1+.15, 13.6, 13.85, 0, .2, PALE)
    slab(f, 0, f.L, H-.3, H+.2, 0, .5, PALE)
    slab(f, 0, f.L, H+1.0, H+1.2, -.3, 0, PALE)
    for u, _ in bays(f.L, 3.0): slab(f, u, u+.12, H, H+1.0, -.2, -.08, STEEL)
roof([OUT], H, ASPHALT)


def drum(cx, cz, r, h):
    c = (cx, cz)
    lathe(c, [(r, 0), (r, h)], 28, GLASS, cap=False)
    for y in (.1, 4.9, 8.4, 11.9, 15.4, h):
        lathe(c, [(r+.05, y), (r+.7, y+.05), (r+.7, y+.4), (r+.05, y+.45)], 28, PALE, cap=False)
    for k in range(28):
        t = TAU*k/28; box((cx+(r+.1)*math.cos(t), cz+(r+.1)*math.sin(t)), (-math.sin(t), math.cos(t)), .2, h, .12, .2, STEEL)
    lathe(c, [(r+.8, h+.4), (r*.6, h+1.8), (0, h+2.4)], 28, PALE)


west = lambda z: 6163+(z+614)*14/90
drum(west(-608)+3, -610, 13, 18.0)   # the rounded northern corner
drum(west(-562)+1, -562, 9, 20.0)    # the entrance bay
slab(F((6177, -524), (6163, -614), OUT), 36, 62, 4.4, 4.9, 0, 9, DARK)

# the vaults and domes over the mall street, running east
zc = lambda x: -582-(x-6190)*.09


def vault(x0, x1, r=8.0):
    n = 8
    for k in range(int((x1-x0)/4)):
        a0, a1 = x0+k*4, x0+k*4+4
        q = lambda x, t: P(x, H+.5+4.2*math.sin(t), zc(x)-r*math.cos(t))
        for j in range(n):
            a, b = math.pi*j/n, math.pi*(j+1)/n
            quad(q(a0, a), q(a1, a), q(a1, b), q(a0, b), GLASS, (0, math.sin((a+b)/2), -math.cos((a+b)/2)))
            beam3(q(a0, a), q(a0, b), .25, .2, PALE)


for x0, x1 in ((6205, 6252), (6276, 6336), (6360, 6440)):
    vault(x0, x1)
for x in (6264, 6348):
    c = (x, zc(x))
    lathe(c, [(12, H), (12, H+1.6)], 24, PALE, cap=False)
    lathe(c, [(11.8, H+1.6), (9, H+4.4), (5, H+6.0), (1.2, H+6.7), (0, H+6.8)], 24, GLASS)
    for k in range(12):
        t = TAU*k/12
        pts = [P(x+r*math.cos(t), y+.1, c[1]+r*math.sin(t)) for r, y in ((11.8, H+1.6), (9, H+4.4), (5, H+6.0), (1.2, H+6.7))]
        for p, q in zip(pts, pts[1:]): beam3(p, q, .25, .2, PALE)

# cars on the roof, in rows either side of the vaults
CARS = [(.75, .76, .78), (.12, .13, .15), (.55, .08, .07), (.10, .20, .45), (.85, .85, .83), (.35, .37, .40)]
for off in (-36, -28, -19, 19, 28):
    for x in range(6200, 6500, 3):
        z = zc(x)+off
        if random.random() < .55 and inside(OUT, (x, z-3)) and inside(OUT, (x, z+3)):
            col = random.choice(CARS)
            box((x, z), (1, -.09), H+.25, H+.95, 1.8, 4.2, col)
            box((x, z-.3), (1, -.09), H+.95, H+1.5, 1.65, 2.2, GLASS, col)
for x, z in ((6235,-615),(6300,-625),(6370,-640),(6480,-655),(6490,-560),(6320,-555)):
    box((x, z), (1, -.09), H, H+random.uniform(2.6, 3.6), random.uniform(8, 13), random.uniform(5, 8), jit(PALE, .08))

save('arkad', [((6030, -520, 40), (6200, -580, 10)), ((6090, -600, 4), (6170, -585, 11)), ((6560, -420, 120), (6340, -590, 8))], (6340, -590))

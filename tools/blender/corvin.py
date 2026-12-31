"""Corvin Plaza, Futó utca (2010): blender -b --factory-startup -P tools/blender/corvin.py [-- preview_folder]
x and z are the city's own, heights count from the street. A block of dark red-brown brick with tall dark windows,
shop glass under it, a set-back glass top with a sun screen of thin blades, the tall glass entrance facing the
promenade with the mall's mark of coloured discs, roof plant and skylights. No names."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *

BRICK, BAND, DARK = (.36, .19, .15), (.25, .14, .12), (.17, .17, .18)
STEEL, PALE, ROOF = (.55, .57, .60), (.70, .68, .64), (.50, .50, .48)
H = 18.0
OUT = [(1281.5,1229.9),(1279.5,1293.4),(1328.9,1296.4),(1327.4,1326.3),(1335.5,1326.6),(1334.8,1340.4),(1383.3,1343.6),
    (1389.1,1287.6),(1398.4,1288.3),(1396.7,1322.2),(1465.7,1326.1),(1467.7,1313.4),(1464.2,1309.5),(1463.6,1288.7),
    (1468.1,1288.9),(1470.9,1239.9),(1431.2,1237.5),(1431.5,1229.3),(1404.3,1228.2),(1401.5,1267.1),(1387.8,1265.8),
    (1391.1,1227.3),(1359.5,1225.0),(1357.0,1249.7),(1315.0,1247.4),(1316.2,1232.9)]
MID = (1372.0, 1275.0)


def bays(L, w):
    n = max(int(round(L/w)), 1); return [(L*i/n, L*(i+1)/n) for i in range(n)]


for i, a in enumerate(OUT):
    f = F(a, OUT[(i+1) % len(OUT)], OUT)
    rect(f, 0, f.L, 0, H, BRICK)
    for y in (5.4, 9.6, 13.8): slab(f, 0, f.L, y-.12, y+.12, 0, .08, BAND)
    rect(f, .3, f.L-.3, .2, 4.4, GLASS, .05)
    for u, _ in bays(f.L, 3.0): slab(f, u, u+.1, .2, 4.4, .05, .14, DARK)
    slab(f, 0, f.L, 4.6, 5.0, 0, 1.0, DARK)
    if f.L > 4:
        for n, (u0, u1) in enumerate(bays(f.L-.8, 3.2)):
            for k, y in enumerate((5.9, 10.1, 14.3)):
                v = u0+.8+.45*((n+k) % 3)  # the windows step from storey to storey
                rect(f, v, v+1.5, y, y+3.0, GLASS, .06)
                slab(f, v-.08, v, y, y+3.0, 0, .2, DARK); slab(f, v+1.5, v+1.58, y, y+3.0, 0, .2, DARK)
                slab(f, v, v+1.5, y+2.2, y+2.28, .06, .12, DARK)
    slab(f, 0, f.L, H-.2, H+.3, -.2, .25, DARK)
roof([OUT], H, ROOF)


def inset(p, d):
    x, z = p; dx, dz = MID[0]-x, MID[1]-z; n = math.hypot(dx, dz); return (x+dx/n*d, z+dz/n*d)


TOP = [inset(p, 5.0) for p in OUT]
for i, a in enumerate(TOP):
    f = F(a, TOP[(i+1) % len(TOP)], TOP)
    rect(f, 0, f.L, H, H+3.6, GLASS)
    for u, _ in bays(f.L, 1.8): slab(f, u, u+.07, H, H+3.6, 0, .08, STEEL)
    slab(f, 0, f.L, H+3.6, H+3.9, 0, .3, PALE)
    for k in range(3): slab(f, 0, f.L, H+4.05+k*.02, H+4.12+k*.02, .6+k*.65, 1.0+k*.65, STEEL)
    for u, _ in bays(f.L, 6): beam3(f(u+.1, H+3.9, 0), f(u+.1, H+4.1, 2.3), .14, .2, STEEL)
roof([TOP], H+3.9, ROOF)

# the entrance: a glass front standing out to the north, where the promenade comes in, under a brick frame
E = F((1359.5, 1225.0), (1391.1, 1227.3), OUT)
u0, u1 = 4.0, E.L-4.0
for u in (u0-1.6, u1): slab(E, u, u+1.6, 0, 23.0, 0, 3.0, BRICK)
slab(E, u0-1.6, u1+1.6, 20.6, 23.0, 0, 3.0, BAND)
rect(E, u0, u1, .2, 20.6, GLASS, 2.4)
for u, _ in bays(u1-u0, 3.4): slab(E, u0+u, u0+u+.1, .2, 20.6, 2.4, 2.52, STEEL)
for y in (4.4, 9.6, 14.8): slab(E, u0, u1, y, y+.12, 2.4, 2.56, STEEL)
slab(E, u0, u1, 3.9, 4.2, 2.4, 4.8, DARK)
beam3(E(u0, 17.6, 2.7), E(u1, 18.8, 2.7), .16, .16, PALE); beam3(E(u0, 10.2, 2.7), E(u1, 8.0, 2.7), .16, .16, PALE)
um = (u0+u1)/2


def disc(u, y, col, r=1.15):
    for k in range(20):
        a, b = TAU*k/20, TAU*(k+1)/20
        p, q = E(u+r*math.cos(a), y+r*math.sin(a), 2.8), E(u+r*math.cos(b), y+r*math.sin(b), 2.8)
        quad(E(u, y, 2.8), p, q, E(u, y, 2.8), col, (E.o[0], 0, E.o[1]))


disc(um, 13.5, (.95, .55, .08))
for k in range(7):
    t = TAU*k/7+math.pi/2; disc(um+3.1*math.cos(t), 13.5+3.1*math.sin(t), (.85, .08, .20) if k % 2 else (.80, .10, .38))

# plant and skylights
for x, z in ((1295,1248),(1295,1275),(1320,1270),(1345,1310),(1360,1325),(1420,1300),(1445,1305),(1448,1260),(1418,1255),(1340,1262)):
    box((x, z), (1, 0), H+3.9, H+3.9+random.uniform(1.0, 2.4), random.uniform(5, 9), random.uniform(3, 6), jit(PALE, .08))
for x in range(1348, 1402, 9):
    for s, z0 in ((-1, 1274), (1, 1288)):
        quad(P(x, H+4.0, z0), P(x+7, H+4.0, z0), P(x+7, H+5.8, 1281), P(x, H+5.8, 1281), GLASS, (0, 1, s))

save('corvin', [((1330, 1120, 45), (1375, 1250, 10)), ((1372, 1170, 3), (1376, 1226, 11)), ((1560, 1420, 80), (1380, 1285, 10))], (1372, 1282))

"""Duna Plaza, Váci út (1996): blender -b --factory-startup -P tools/blender/dunaplaza.py [-- preview_folder]
x and z are the city's own, heights count from the street. On Váci út: the limestone front with its rising top,
small square windows and tall dark entrance, the silver cone with blue balls at the northern corner, the round
office tower of blue glass with white bands, the low southern wing; steel trusses along the back. No signs."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *

STONE, JOINT, CREAM = (.73, .69, .61), (.62, .58, .52), (.80, .76, .66)
WHITE, DARK, STEEL = (.86, .87, .88), (.16, .19, .24), (.68, .70, .73)
SILVER, BLUE, ROOF = (.80, .82, .85), (.10, .22, .55), (.54, .53, .50)
H = 17.0
OUT = [(1378,-5923),(1381,-5945),(1330,-5958),(1325,-5943),(1318,-5945),(1307,-5908),(1285,-5812),(1266,-5749),
       (1271,-5739),(1323,-5726),(1334,-5720),(1338,-5729),(1337,-5730),(1350,-5781),(1365,-5806),(1358,-5813),
       (1363,-5831),(1355,-5833),(1367,-5880),(1373,-5878),(1377,-5893),(1371,-5894)]


def bays(L, w):
    n = max(int(round(L/w)), 1); return [(L*i/n, L*(i+1)/n) for i in range(n)]


def panels(f, y0, y1, col):
    rect(f, 0, f.L, y0, y1, col)
    for u, _ in bays(f.L, 3.0)[1:]: slab(f, u-.04, u+.04, y0, y1, 0, .03, JOINT)
    y = y0+2.4
    while y < y1-.5: slab(f, 0, f.L, y-.04, y+.04, 0, .03, JOINT); y += 2.4


for i, a in enumerate(OUT):
    f = F(a, OUT[(i+1) % len(OUT)], OUT)
    panels(f, 0, H, CREAM)
    slab(f, 0, f.L, H-.2, H+.4, -.2, .25, STEEL)
roof([OUT], H, ROOF)

# the front on Váci út: limestone, its top rising towards the north
N, S = (1312, -5928), (1292, -5848)
W = F(S, N, OUT)
top = lambda u: 23+6*u/W.L
for u0, u1 in bays(W.L, 3.0):
    quad(W(u0, 0, 2), W(u1, 0, 2), W(u1, top(u1), 2), W(u0, top(u0), 2), jit(STONE, .025), (W.o[0], 0, W.o[1]))
    beam3(W(u0, top(u0)+.2, 1.7), W(u1, top(u1)+.2, 1.7), .9, .5, STEEL)
    slab(W, u0-.04, u0+.04, 0, top(u0), 2, 2.03, JOINT)
for y in [2.4*k for k in range(1, 10)]: slab(W, 0, W.L, y-.04, y+.04, 2, 2.03, JOINT)
for u, side in ((0, -1), (W.L, 1)):
    quad(W(u, 0, -1), W(u, 0, 2), W(u, top(u), 2), W(u, top(u), -1), STONE, (side*W.d[0], 0, side*W.d[1]))
quad(W(0, top(0), -1), W(W.L, top(W.L), -1), W(W.L, top(W.L), 2), W(0, top(0), 2), ROOF, (0, 1, 0))
for y in (15.5, 18.5, 21.2):
    for u, _ in bays(W.L-6, 3.6): rect(W, 3+u+.8, 3+u+2.2, y, y+1.4, GLASS, 2.08)
m = W.L*.5
rect(W, m-10, m+10, 0, 13.5, DARK, 2.1); rect(W, m-9, m+9, 4.6, 12.8, GLASS, 2.14); rect(W, m-7, m+7, .2, 3.6, GLASS, 2.14)
for u in (-10, -6, -2, 2, 6, 10): slab(W, m+u-.1, m+u+.1, 0, 13.5, 2.1, 2.35, STEEL)
slab(W, m-11, m+11, 3.8, 4.5, 2, 5.0, WHITE)
for u in (-7, 0, 7): beam3(W(m+u, 13.0, 2.3), W(m+u*.3, 4.6, 4.8), .12, .12, WHITE)

# the dark glass wall round the northern corner
G = F((1318, -5945), (1330, -5958), OUT)
for a, b in (((1330, -5958), (1381, -5945)), ((1307, -5908), (1318, -5945))):
    f = F(a, b, OUT)
    rect(f, 0, f.L, 0, 24, GLASS, .5)
    for u, _ in bays(f.L, 2.0): slab(f, u-.05, u+.05, 0, 24, .5, .6, DARK)
    for y in range(3, 25, 3): slab(f, 0, f.L, y-.1, y+.1, .5, .65, STEEL)
    for u, _ in bays(f.L, 2.0): lathe((f.p(u+1, 1.0)), [(0, 23.6), (.45, 24.0), (.45, 24.3), (0, 24.7)], 8, SILVER)

# the silver cone with its blue balls
C = (1308, -5936)
lathe(C, [(8.5, 0), (7.6, 4), (.35, 33), (.15, 37)], 16, SILVER, cap=True)
for k in range(1, 9):
    y = 3.3*k; r = 7.6*(33-y)/29+.15
    for j in range(6):
        t = TAU*j/6+k*.5
        lathe((C[0]+r*math.cos(t), C[1]+r*math.sin(t)), [(0, y-.7), (.6, y-.35), (.7, y), (.6, y+.35), (0, y+.7)], 8, BLUE)

# the round office tower
T, R = (1305, -5826), 23.0
lathe(T, [(R-1.5, 0), (R-1.5, 4.2)], 56, GLASS)
for k in range(8):
    y = 4.2+3.6*k
    lathe(T, [(R-1.5, y), (R+.35, y), (R+.35, y+.55), (R, y+.55)], 56, WHITE)
    lathe(T, [(R, y+.55), (R, y+3.6)], 56, GLASS)
lathe(T, [(R, 33.0), (R+.4, 33.0), (R+.4, 34.2), (R-.8, 34.2)], 56, WHITE, cap=True)
for j in range(56):
    t = TAU*j/56; p = (T[0]+R*1.002*math.cos(t), T[1]+R*1.002*math.sin(t))
    beam3(P(p[0], 4.7, p[1]), P(p[0], 33.0, p[1]), .1, .12, STEEL)
box((1305, -5826), (1, 0), 34.2, 36.5, 14, 10, STEEL)

# the back: steel truss towers and the girder between them
back = F((1367, -5880), (1355, -5833), OUT)
us = [3+k*10.5 for k in range(5)]
for u in us:
    for du in (0, 2.2):
        for e in (.4, 2.4): beam3(back(u+du, 0, e), back(u+du, 20, e), .28, .28, STEEL)
    for y in range(0, 19, 2):
        beam3(back(u, y, 2.4), back(u+2.2, y+2, 2.4), .14, .14, STEEL)
        beam3(back(u, y, 2.4), back(u+2.2, y, 2.4), .14, .14, STEEL)
for y in (12.0, 14.0): beam3(back(us[0], y, 2.4), back(us[-1]+2.2, y, 2.4), .25, .25, STEEL)
for k in range(int((us[-1]-us[0])//2)):
    u = us[0]+2*k
    beam3(back(u, 12+2*(k % 2), 2.4), back(u+2, 14-2*(k % 2), 2.4), .12, .12, STEEL)

# plant on the roof
for x, z in ((1345,-5920),(1355,-5890),(1335,-5870),(1345,-5850),(1310,-5770),(1300,-5750),(1320,-5790),(1340,-5905)):
    box((x, z), (1, .25), H, H+random.uniform(1.2, 2.6), random.uniform(6, 11), random.uniform(3, 6), jit(STEEL, .08))

save('dunaplaza', [((1140, -5850, 40), (1310, -5850, 14)), ((1190, -5990, 60), (1320, -5870, 12)), ((1480, -5780, 50), (1340, -5850, 8))], (1315, -5840))

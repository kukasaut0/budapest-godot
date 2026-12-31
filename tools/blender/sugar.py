"""Sugár, Örs vezér tere (1980, rebuilt since): blender -b --factory-startup -P tools/blender/sugar.py [-- preview_folder]
x and z are the city's own, heights count from the street. A long box of pale ribbed metal with glass shop fronts,
an orange band over them, the taller blank cinema block at the south-western end, the long glazed barrel roof over
the mall street and plant on the roof. No signs."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *

METAL, RIB, DARK = (.70, .71, .72), (.60, .62, .64), (.24, .25, .27)
ORANGE, STEEL, ROOF = (.86, .45, .10), (.48, .50, .53), (.55, .54, .51)
H = 16.0
OUT = [(6200,-718),(6247,-719),(6343,-735),(6332,-801),(6314,-798),(6263,-790),(6262,-796),(6190,-784)]


def bays(L, w):
    n = max(int(round(L/w)), 1); return [(L*i/n, L*(i+1)/n) for i in range(n)]


def cladding(f, y0, y1):
    rect(f, 0, f.L, y0, y1, METAL)
    for u, _ in bays(f.L, 1.5)[1:]: slab(f, u-.09, u+.09, y0, y1, 0, .12, RIB)
    for y in (y0+3.5, y0+7.0):
        if y < y1-1: slab(f, 0, f.L, y-.05, y+.05, .1, .15, DARK)


for i, a in enumerate(OUT):
    f = F(a, OUT[(i+1) % len(OUT)], OUT)
    cladding(f, 5.4, H)
    rect(f, 0, f.L, 0, 5.4, DARK)
    rect(f, .3, f.L-.3, .2, 4.2, GLASS, .05)
    for u, _ in bays(f.L, 2.5): slab(f, u, u+.09, .2, 4.2, .05, .14, STEEL)
    slab(f, 0, f.L, 4.5, 5.1, 0, .9, ORANGE)
    slab(f, 0, f.L, H-.2, H+.5, -.3, .3, STEEL)
roof([OUT], H, ROOF)

# the western front: a band of glass under the metal
W = F((6190, -784), (6200, -718), OUT)
rect(W, 3, W.L-3, 6.2, 10.4, GLASS, .2)
for u, _ in bays(W.L-6, 2.2): slab(W, 3+u, 3.08+u, 6.2, 10.4, .2, .28, STEEL)
slab(W, 2, W.L-2, 10.4, 10.8, 0, .7, ORANGE)
for u in (8, 22, 36, 50): slab(W, u, u+.5, .2, 5.0, .9, 1.4, STEEL)

# the cinema block
K = [(6193, -746), (6221, -750), (6225, -722), (6199, -718)]
for i in range(4):
    f = F(K[i], K[(i+1) % 4], K)
    cladding(f, H, 21.0)
    slab(f, 0, f.L, 20.8, 21.4, -.2, .3, STEEL)
roof([K], 21.0, ROOF)

# the barrel roof over the mall street
n = 10
for k in range(20):
    x0, x1 = 6228+k*5.0, 6233+k*5.0
    z = lambda x: -758-(x-6228)*.05
    for j in range(n):
        a, b = math.pi*j/n, math.pi*(j+1)/n
        q = lambda x, t: P(x, H+.6+6*math.sin(t), z(x)-8*math.cos(t))
        quad(q(x0, a), q(x1, a), q(x1, b), q(x0, b), GLASS, (0, math.sin((a+b)/2), -math.cos((a+b)/2)))
        beam3(q(x0, a), q(x0, b), .25, .2, METAL)
    for t in (.02, math.pi-.02): beam3(P(x0, H+.6, z(x0)-8*math.cos(t)), P(x1, H+.6, z(x1)-8*math.cos(t)), .5, .6, METAL)
for x in (6228, 6328):
    zz = -758-(x-6228)*.05
    for j in range(n):
        a, b = math.pi*j/n, math.pi*(j+1)/n
        p, q_ = P(x, H+.6+6*math.sin(a), zz-8*math.cos(a)), P(x, H+.6+6*math.sin(b), zz-8*math.cos(b))
        quad(P(x, H+.6, zz), p, q_, P(x, H+.6, zz), METAL, (-1 if x == 6228 else 1, 0, 0))

for x, z in ((6235,-735),(6255,-735),(6280,-738),(6305,-742),(6325,-750),(6245,-780),(6275,-778),(6300,-783),(6320,-785)):
    box((x, z), (1, -.1), H, H+random.uniform(1.2, 2.6), random.uniform(6, 11), random.uniform(3, 6), jit(METAL, .08))

save('sugar', [((6080, -680, 45), (6240, -755, 10)), ((6100, -750, 4), (6195, -752, 10)), ((6420, -900, 90), (6270, -760, 10))], (6265, -758))

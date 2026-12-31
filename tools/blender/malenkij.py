"""The Málenkij Robot memorial on Fék utca: a wartime concrete bunker with a freight wagon standing out from its lower block and
a second wagon on a dark stone base, on the mapped outline, after photographs on Wikimedia Commons (looked at, not copied). The
figures are only shapes. No lettering.  blender -b --factory-startup -P tools/blender/malenkij.py [-- preview_folder]"""
import math, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
from museum import F, rect, slab, beam3
from classic import roof

CON = ((.52, .47, .38), (.47, .43, .35), (.56, .51, .42), (.43, .39, .32))
PLANK, IRON, GRANITE, RUST, BRONZE, GRAVEL = (.34, .14, .09), (.07, .065, .06), (.07, .08, .09), (.36, .17, .08), (.20, .17, .12), (.78, .76, .70)
RING = [(2533.4, 3117.2), (2534.2, 3130.5), (2535.6, 3131.8), (2541.4, 3131.8), (2547.8, 3131.1), (2549.1, 3129.6), (2548.5, 3117.7), (2547.0, 3114.8), (2534.9, 3115.4)]
ANNEX = [(2533.6, 3129.0), (2540.0, 3129.0), (2540.0, 3136.4), (2533.6, 3136.4)]
random.seed(5)


def concrete(ring, H):
    for a, b in zip(ring, ring[1:]+ring[:1]):
        f = F(a, b, ring); y = -3.0
        while y < H-.01:
            h = min(.75, H-y); u = 0
            while u < f.L-.01:
                w = random.uniform(2, 5); w = f.L-u if f.L-u-w < 1 else w
                rect(f, u, u+w, y, y+h-.025, random.choice(CON), 0); u += w
            rect(f, 0, f.L, y+h-.025, y+h, (.30, .27, .22), 0); y += h
        slab(f, -.1, f.L+.1, H-.4, H, -.2, .18, CON[1])
    roof([ring], H, (.35, .33, .29))


def wagon(c, d, y):
    """a two-axle goods wagon, its floor at y + 1.15, its length along d"""
    d = np.array(d, float)/np.linalg.norm(d); n = np.array((-d[1], d[0])); c = np.array(c, float)
    at = lambda s, t, h: P(*(lambda q: (q[0], y+h, q[1]))(c+d*s+n*t))
    box(tuple(c), tuple(d), y+.85, y+1.15, 7.2, 2.7, IRON)
    box(tuple(c), tuple(d), y+1.15, y+3.3, 7.0, 2.6, PLANK)
    for h, w, col in ((3.3, 2.85, IRON), (3.45, 2.3, (.16, .13, .11))): box(tuple(c), tuple(d), y+h, y+h+.15, 7.2, w, col)
    for t in (-1.33, 1.33):
        for h in np.arange(1.4, 3.3, .22): beam3(at(-3.5, t, h), at(3.5, t, h), .02, .03, IRON)
        for s in (-3.48, -1.2, 1.2, 3.48): beam3(at(s, t, 1.0), at(s, t, 3.3), .1, .1, IRON)
        for s0, s1 in ((-3.48, -1.2), (1.2, 3.48)): beam3(at(s0, t, 1.2), at(s1, t, 3.2), .09, .09, IRON)
        for s in (-2.3, 2.3):
            for k in range(14):
                a, b = TAU*k/14, TAU*(k+1)/14
                beam3(at(s+.48*math.cos(a), t*.6, .48+.48*math.sin(a)), at(s+.48*math.cos(b), t*.6, .48+.48*math.sin(b)), .14, .1, IRON)
                if k % 2 == 0: beam3(at(s, t*.6, .48), at(s+.45*math.cos(a), t*.6, .48+.45*math.sin(a)), .06, .06, IRON)
    for s in (-2.3, 2.3): beam3(at(s, -.85, .48), at(s, .85, .48), .14, .14, IRON)
    for s in (-1, 1):
        for t in (-.85, .85): beam3(at(s*3.6, t, 1.0), at(s*4.0, t, 1.0), .14, .14, IRON); beam3(at(s*3.98, t, 1.0), at(s*4.08, t, 1.0), .42, .42, IRON)


concrete(RING, 15.0)
concrete(ANNEX, 9.0)
wagon((2536.8, 3135.2), (0, 1), 8.9)      # on the lower block, standing out over the ground
# the wagon on its base before the west wall, the figures at its south end
base = (2529.0, 3124.0)
box(base, (0, 1), -1, .35, 8.6, 4.0, RUST); box(base, (0, 1), .35, 1.9, 8.0, 3.2, GRANITE)
box(base, (0, 1), 1.9, 2.0, 7.8, 2.0, IRON)
wagon(base, (0, 1), 2.0)
for x, z, h, k in ((2528.4, 3128.3, 3.1, 1.0), (2529.5, 3128.4, 3.7, 1.15), (2529.0, 3128.6, 4.7, .9)):
    lathe((x, z), [(.34*k, h), (.24*k, h+.9*k), (.29*k, h+1.35*k), (.1*k, h+1.5*k), (.19*k, h+1.66*k), (.17*k, h+1.84*k), (.02, h+1.94*k)], 10, BRONZE)
    beam3((x, h+1.3*k, z), (x+(x-2529.0)*1.2, h+1.7*k, z+.3), .12, .12, BRONZE)
for x in (2531.2, 2531.6): beam3((x, .1, 3123.0), (2533.2, 12.0, 3123.0), .1, .1, RUST)      # the chains
for u in np.arange(0, 12, .5): beam3((2533.0, 1+u, 3117.6), (2533.0, 1+u, 3118.4), .05, .05, IRON)      # the ladder
for z in (3117.6, 3118.4): beam3((2533.0, 0, z), (2533.0, 15.6, z), .06, .06, IRON)
box((2529.0, 3126.0), (0, 1), -1, .05, 24, 8.4, GRAVEL)
for i in range(11):
    box((2523.6+random.uniform(-.3, .3), 3115+i*2.3), (random.random()-.5, 1), 0, random.uniform(.35, .6), random.uniform(.6, 1), .7, CON[0])
save('malenkij', views=[((2505, 3155, 9), (2538, 3126, 6)), ((2506, 3112, 12), (2538, 3124, 6)), ((2555, 3160, 18), (2538, 3128, 7))], centre=(2540, 3125))

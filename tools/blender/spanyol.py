"""Spanish embassy, Eötvös street: see measures/spanyol.json. Extras: the red roof over the low wing, the two balustrades, the flags"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('spanyol', 258723440); h.build(); f = h.front['3']; o = f.out(5.); T = (.74, .70, .62)
f.bar(0, 10.35, 6.95, 9.8, (.42, .16, .11), o+.06, o)
for i in range(6): y = 7.3+i*.45; f.bar(0, 10.35, y, y+.06, (.30, .11, .08), o+.09, o+.06)
o = f.out(15.)
for y in (3.45, 6.4): f.rail(10.4, f.L, y, .7, .45, T)
# Spain and Europe on poles leaning out over the gate, the cloth hanging from them
def lerp(a, b, t): return tuple(x+(y-x)*t for x, y in zip(a, b))
RED, YEL, BLUE, GOLD = (.66, .07, .07), (.86, .62, .08), (.13, .11, .28), (.85, .66, .12)
for side, cloth in ((-1, ((RED, 0, .25), (YEL, .25, .75), (RED, .75, 1))), (1, ((BLUE, 0, 1),))):
    a = (9.7+side*.35, 3.35, o+.1); b = (9.7+side*1.75, 4.75, o+1.45)
    n = 8
    def at(t, w, lift=0.):      # t along the pole, w down the cloth
        u, y, e = lerp(a, b, .12+.86*t); return f(u, y-1.25*w, e+.09*math.sin(t*7+w*3)+lift)
    for j in range(n):
        t0, t1 = j/n, (j+1)/n
        for col, w0, w1 in cloth:
            for lift, g in ((.012, 1), (-.012, -1)): quad(at(t0, w0, lift), at(t1, w0, lift), at(t1, w1, lift), at(t0, w1, lift), col, (g*f.O[0], g*f.O[1], g*f.O[2]) if len(f.O) == 3 else (g*f.O[0], 0, g*f.O[1]))
    for j in range(10):
        t0, t1 = j/10, (j+1)/10; p, q = lerp(a, b, t0), lerp(a, b, t1)
        quad(f(p[0], p[1]-.03, p[2]), f(q[0], q[1]-.03, q[2]), f(q[0], q[1]+.04, q[2]), f(p[0], p[1]+.04, p[2]), (.8, .8, .8), (f.O[0], 0, f.O[1]))
    if side == 1:
        for k in range(12):
            t, w = .5+.26*math.cos(k*math.pi/6), .5+.3*math.sin(k*math.pi/6)
            quad(at(t-.025, w-.04, .06), at(t+.025, w-.04, .06), at(t+.025, w+.04, .06), at(t-.025, w+.04, .06), GOLD, (f.O[0], 0, f.O[1]))
h.save()

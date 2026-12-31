"""Flórián Üzletközpont, Flórián tér, Óbuda (1976): blender -b --factory-startup -P tools/blender/florian.py [-- preview_folder]
x and z are the city's own, heights count from the street. Two floors: glazed shops, over them white pleated sun
blinds and ribbon windows in two tiers; dark red stair towers at the corners and in the middle of the long sides. No signs."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *
from numpy import array as A

RED, REDD = (.50, .07, .10), (.36, .05, .08)
WHITE, GREY, DARK, ROOF = (.85, .84, .80), (.60, .60, .60), (.16, .17, .19), (.45, .45, .44)
H = 11.0
OUT = [(-1099,-5044),(-1109,-4994),(-1113,-4971),(-1096,-4968),(-1075,-4963),(-1055,-4959),(-1050,-4958),
       (-1040,-5007),(-1035,-5032),(-1067,-5038)]


def bays(L, w):
    n = max(int(round(L/w)), 1); return [(L*i/n, L*(i+1)/n) for i in range(n)]


for i, a in enumerate(OUT):
    f = F(a, OUT[(i+1) % len(OUT)], OUT)
    rect(f, 0, f.L, 0, H, GREY)
    rect(f, .3, f.L-.3, .2, 3.3, GLASS, .05)
    for u, _ in bays(f.L, 2.0): slab(f, u, u+.09, .2, 3.3, .05, .14, WHITE)
    slab(f, 0, f.L, 3.4, 4.0, 0, 1.3, WHITE)                                   # the canopy
    for u0, u1 in bays(f.L, 1.2):                                              # the pleated blinds
        m = (u0+u1)/2
        quad(f(u0, 4.3, .15), f(m, 4.3, .75), f(m, 6.4, .15), f(u0, 6.4, .15), WHITE, (f.o[0], .3, f.o[1]))
        quad(f(m, 4.3, .75), f(u1, 4.3, .15), f(u1, 6.4, .15), f(m, 6.4, .15), jit(GREY, .03), (f.o[0], .3, f.o[1]))
    for y in (6.6, 8.6):
        rect(f, .2, f.L-.2, y, y+1.6, GLASS, .1)
        for u, _ in bays(f.L, 1.2): slab(f, u, u+.1, y, y+1.6, .1, .22, WHITE)
        slab(f, 0, f.L, y+1.6, y+2.0, 0, .35, WHITE)
    slab(f, 0, f.L, H-.3, H+.3, -.3, .2, DARK)
roof([OUT], H, ROOF)

for (x, z), (dx, dz), h in (((-1109,-4973),(1,.2),15.0), ((-1054,-4963),(1,.2),14.5), ((-1081,-4966),(1,.2),13.5),
                            ((-1097,-5040),(1,.18),14.0), ((-1039,-5030),(1,.18),14.0), ((-1108,-4999),(.2,-1),13.0),
                            ((-1042,-4995),(.2,-1),13.0)):
    box((x, z), (dx, dz), 0, h, 7.6, 7.6, RED, REDD)
    ring = []
    d = A((dx, dz))/math.hypot(dx, dz); s = A((-d[1], d[0]))
    for u, v in ((-1,-1),(1,-1),(1,1),(-1,1)): ring.append(tuple(A((x, z))+d*u*3.8+s*v*3.8))
    for i in range(4):
        f = F(ring[i], ring[(i+1) % 4], ring)
        for u in (1.3, 3.8, 6.3): slab(f, u-.05, u+.05, .2, h, 0, .04, REDD)
        for y in (3.4, 7.0, 10.6): slab(f, 0, f.L, y-.04, y+.04, 0, .04, REDD)
        rect(f, 2.6, 5.0, 4.4, h-3.6, GLASS, .06)
        for y in range(5, int(h-3.6)): slab(f, 2.6, 5.0, y, y+.06, .06, .09, WHITE)
        rect(f, .8, f.L-.8, h-2.8, h-1.2, GREY, .05)
        for k in range(7): slab(f, .8, f.L-.8, h-2.7+k*.22, h-2.62+k*.22, .05, .12, DARK)
    # a blank board in a frame on top
    for i in (0, 2):
        f = F(ring[i], ring[(i+1) % 4], ring)
        for u in (1.0, f.L-1.0): beam3(f(u, h, -.4), f(u, h+2.6, -.4), .2, .2, DARK)
        slab(f, .5, f.L-.5, h+.8, h+2.6, -.45, -.3, WHITE)

# the entrance on the square: a red hood over revolving door
f = F((-1075,-4963), (-1055,-4959), OUT)
slab(f, 3, 11, 3.3, 5.0, 0, 2.4, RED)
for u in (3.4, 10.6): slab(f, u-.15, u+.15, 0, 3.3, 1.9, 2.2, WHITE)
lathe(tuple(f.p(7, .6)), [(1.6, 0), (1.6, 2.6)], 20, GLASS)
lathe(tuple(f.p(7, .6)), [(1.7, 2.6), (1.7, 3.0), (0, 3.0)], 20, WHITE)

for x, z in ((-1090,-5025),(-1070,-5015),(-1055,-5020),(-1090,-4990),(-1070,-4985),(-1055,-4995),(-1080,-5030)):
    box((x, z), (1, .2), H, H+random.uniform(.8, 2.0), random.uniform(4, 9), random.uniform(2.5, 5), jit(GREY, .08))

save('florian', [((-1080, -4890, 18), (-1075, -4990, 7)), ((-1170, -4930, 35), (-1075, -5000, 6)), ((-980, -5100, 60), (-1075, -5000, 5))], (-1074, -5000))

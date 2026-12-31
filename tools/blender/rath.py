"""The Ráth György villa, Városligeti fasor 12: blender -b --factory-startup -P tools/blender/rath.py [-- preview_folder]
x and z are the city's own, heights count from the street. A sage green villa: raised basement, two storeys divided by
pilasters, a frieze of rosettes between them, three narrow lights in the middle of each front, a low roof, and the garden
terrace with its stone parapet on the north-western side."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *
from museum import FRAME

WALL, TRIM, DEEP = (.62, .68, .53), (.73, .76, .64), (.47, .52, .41)
STONE, IRON, ZINC = (.76, .72, .62), (.13, .13, .14), (.36, .38, .40)
OUT = [(1419.0, -1284.0), (1433.6, -1293.5), (1445.9, -1274.6), (1431.4, -1265.1)]


def light(f, u, y, w, h, bars=False):
    rect(f, u-w/2-.14, u+w/2+.14, y-.14, y+h+.14, TRIM, .05)
    window(f, u, y, w, h, 0, .07)
    slab(f, u-w/2-.25, u+w/2+.25, y-.26, y-.14, 0, .22, TRIM)
    if bars:      # the leaded lattice of the ground floor
        for k in range(1, int(h/.4)): slab(f, u-w/2, u+w/2, y+k*.4, y+k*.4+.025, .1, .12, STONE)


def face(f):
    L, c = f.L, f.L/2
    rect(f, 0, L, 0, 1.7, DEEP); slab(f, -.15, L+.15, 0, .35, 0, .15, DEEP); slab(f, -.2, L+.2, 1.55, 1.75, 0, .22, TRIM)
    rect(f, 0, L, 1.7, 10.9, WALL)
    for u in (c-6.2, c-3.0, c+3.0, c+6.2): rect(f, u-.6, u+.6, .45, 1.25, GLASS, .03)
    for u in (.3, c-3.6, c+3.6, L-.3):      # pilasters on both floors
        for y0, y1 in ((1.75, 6.2), (7.2, 10.7)):
            slab(f, u-.27, u+.27, y0, y1, 0, .14, TRIM); slab(f, u-.38, u+.38, y1-.28, y1, 0, .22, TRIM); slab(f, u-.36, u+.36, y0, y0+.35, 0, .2, TRIM)
    for m in (-1.95, 0, 1.95): light(f, c+m, 2.7, 1.05, 2.9, True); light(f, c+m, 7.75, 1.05, 2.3)
    s = (c-3.6)/2+.15
    for u in (s, L-s): light(f, u, 2.8, 2.5, 2.8, True); light(f, u, 7.75, 1.6, 2.3)
    rect(f, 0, L, 6.2, 6.85, TRIM, .08)
    for k in range(int(L/.62)):
        u = .45+k*.62
        if u < L-.3: lathe(tuple(float(v) for v in f.p(u, .12)), [(.0, 6.3), (.2, 6.52), (.0, 6.74)], 6, DEEP)
    cornice(f, 0, L, 6.85, .4, True)
    rect(f, 0, L, 10.9, 11.3, TRIM, .06); cornice(f, -.2, L+.2, 11.3, .65, True)


def terrace(f):
    c = f.L/2
    for k in range(3): slab(f, c-4.0+k*.45, c+4.0-k*.45, k*.45, (k+1)*.45, 0, 2.6-k*.5, STONE)
    slab(f, c-3.0, c+3.0, 1.35, 1.6, 0, 1.6, STONE)
    for u in (c-3.0, c+2.7): slab(f, u, u+.3, 1.6, 2.6, 1.1, 1.6, STONE)
    slab(f, c-2.7, c+2.7, 2.5, 2.58, 1.45, 1.52, IRON)
    for i in range(31): u = c-2.7+i*.18; slab(f, u-.02, u+.02, 1.6, 2.5, 1.47, 1.5, IRON)
    for u in (c-3.3, c+3.3):      # lanterns
        slab(f, u-.03, u+.03, 4.3, 4.36, 0, .45, IRON); slab(f, u-.14, u+.14, 3.9, 4.3, .3, .55, IRON)


def rath():
    for i, (p, q) in enumerate(zip(OUT, OUT[1:]+OUT[:1])):
        f = F(p, q, OUT); face(f)
        if i == 0: terrace(f)
    cx, cz = sum(p[0] for p in OUT)/4, sum(p[1] for p in OUT)/4
    big = [(cx+(x-cx)*1.07, cz+(z-cz)*1.07) for x, z in OUT]; top = [(cx+(x-cx)*.45, cz+(z-cz)*.55) for x, z in OUT]
    for i in range(4):
        j = (i+1) % 4
        m = ((big[i][0]+big[j][0])/2-cx, 1, (big[i][1]+big[j][1])/2-cz)
        quad((big[i][0], 11.85, big[i][1]), (big[j][0], 11.85, big[j][1]), (top[j][0], 13.2, top[j][1]), (top[i][0], 13.2, top[i][1]), jit(ZINC, .02), m)
    roof([top], 13.2, ZINC)


if __name__ == '__main__':
    rath()
    save('rath', views=[((1418, -1312, 7), (1426, -1289, 6)), ((1405, -1305, 18), (1432, -1280, 6)), ((1421, -1299, 3), (1426, -1289, 4))], centre=(1432, -1279))

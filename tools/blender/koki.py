"""KÖKI, Vak Bottyán utca at Kőbánya-Kispest (2011): blender -b --factory-startup -P tools/blender/koki.py [-- preview_folder]
x and z are the city's own, heights count from the street. A long red brick centre of four floors with grey metal
panels, cream stone bands, taller brick stair towers, the square clock tower at its western end, a glazed box with
braces over the western entrance, a canopy on stone pillars on the south and a garden on the roof. No signs."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *
from museum import inside

BRICK, DEEP, PANEL = (.44, .19, .14), (.34, .15, .11), (.50, .53, .55)
CREAM, DARK, ROOF = (.78, .72, .60), (.17, .19, .21), (.50, .49, .47)
STEEL, GREEN = (.60, .62, .64), (.22, .36, .16)
H = 18.0
OUT = [(6856,3923),(6855,3934),(6976,3942),(6993,3893),(7026,3908),(7104,3931),(7122,3887),(7133,3890),(7139,3872),
       (6903,3789),(6903,3783),(6807,3775),(6803,3821),(6671,3809),(6662,3876),(6703,3881),(6700,3914),(6755,3920),(6756,3913)]
YARD = [(6897,3891),(6925,3894),(6923,3917),(6895,3914)]


def bays(L, w):
    n = max(int(round(L/w)), 1); return [(L*i/n, L*(i+1)/n) for i in range(n)]


for i, a in enumerate(OUT):
    f = F(a, OUT[(i+1) % len(OUT)], OUT)
    rect(f, 0, f.L, 0, H, BRICK)
    slab(f, 0, f.L, H-.2, H+.6, -.3, .3, CREAM)
    for y in (4.6, H-3.2): slab(f, 0, f.L, y-.25, y+.25, 0, .25, CREAM)
    if f.L < 8: continue
    rect(f, .5, f.L-.5, .1, 4.1, DARK, .04)                                    # shopfronts
    for u, _ in bays(f.L-1, 2.6): slab(f, .5+u, .58+u, .1, 4.1, .04, .1, STEEL)
    for u, _ in bays(f.L, 7.8): slab(f, u, u+.7, 0, 4.4, 0, .5, DEEP)
    for k, (u0, u1) in enumerate(bays(f.L, 15.0)):
        if u1-u0 < 7: continue
        if k % 2 == 0:                                                         # brick with small square windows
            for y in (6.0, 9.6, 13.2):
                for v0, v1 in bays(u1-u0, 3.6):
                    m = u0+(v0+v1)/2
                    rect(f, m-.65, m+.65, y, y+1.5, GLASS, .05)
                    slab(f, m-.75, m+.75, y-.15, y, 0, .12, CREAM)
        else:                                                                  # grey panels with ribbon windows
            slab(f, u0+.6, u1-.6, 5.2, H-.7, 0, .35, PANEL)
            for y in (6.4, 10.0, 13.6):
                rect(f, u0+1.6, u1-1.6, y, y+2.0, GLASS, .38)
                for v, _ in bays(u1-u0-3.2, 2.2): slab(f, u0+1.6+v, u0+1.67+v, y, y+2.0, .38, .45, STEEL)
            for y in (9.2, 12.8): slab(f, u0+.6, u1-.6, y, y+.08, .35, .4, DARK)
    if f.L > 80:                                                               # stair towers
        for u in (f.L*.3, f.L*.72):
            slab(f, u-4, u+4, 0, H+4.5, -5, .9, BRICK)
            slab(f, u-4.2, u+4.2, H+4.3, H+4.8, -5.2, 1.1, CREAM)
            rect(f, u-.9, u+.9, 4.8, H+2.5, GLASS, .93)
            for y in range(6, 21, 2): slab(f, u-.9, u+.9, y, y+.08, .93, 1.0, STEEL)
roof([OUT, YARD], H, ROOF)
for i, a in enumerate(YARD):
    f = F(a, YARD[(i+1) % 4], YARD); f.o = -f.o
    rect(f, 0, f.L, 0, H, PANEL)

# the western end: the glazed box over the door and the clock tower
W = F((6671,3809), (6662,3876), OUT)
a, b = W.L*.28, W.L*.78
slab(W, a, b, 11.0, H-1.0, 0, 2.6, STEEL)
rect(W, a+.4, b-.4, 11.5, H-1.5, GLASS, 2.63)
for u0, u1 in bays(b-a-.8, 8.0):
    for y0, y1 in ((11.5, H-1.5), (H-1.5, 11.5)):
        beam3(W(a+.4+u0, y0, 2.7), W(a+.4+u1, y1, 2.7), .18, .18, DARK)
    slab(W, a+.3+u0, a+.55+u0, 11.0, H-1.0, 2.6, 2.75, STEEL)
rect(W, (a+b)/2-4, (a+b)/2+4, .1, 11.0, GLASS, .08)
for u, _ in bays(8, 1.6): slab(W, (a+b)/2-4+u, (a+b)/2-3.93+u, .1, 11.0, .08, .15, STEEL)

TX, TZ = 6671, 3814
TOWER = [(TX-4, TZ-5.5), (TX+4.5, TZ-4.8), (TX+3.5, TZ+4), (TX-5, TZ+3.3)]
for i in range(4):
    f = F(TOWER[i], TOWER[(i+1) % 4], TOWER)
    rect(f, 0, f.L, 0, 27, BRICK)
    slab(f, 0, f.L, 26.6, 27.3, -.3, .25, CREAM)
    m = f.L/2
    slab(f, m-2.7, m+2.7, 20.4, 25.8, 0, .2, CREAM)
    rect(f, m-2.2, m+2.2, 20.9, 25.3, PANEL, .23)
    for u, y in ((m, 24.9), (m, 21.3), (m-1.8, 23.1), (m+1.8, 23.1)): slab(f, u-.12, u+.12, y-.12, y+.12, .23, .3, DARK)
    beam3(f(m, 23.1, .33), f(m+1.0, 24.0, .33), .2, .12, DEEP)
    beam3(f(m, 23.1, .33), f(m-.3, 25.0, .33), .14, .1, DEEP)
roof([TOWER], 27, ROOF)

# the canopy and the stair on the south side
S = F((6976,3942), (6855,3934), OUT)
slab(S, 40, 64, 10.6, 12.0, 0, 7.5, DARK)
slab(S, 40, 64, 11.9, 12.2, 0, 7.7, STEEL)
for u in (43, 61): slab(S, u-.6, u+.6, 0, 10.6, 5.6, 6.8, CREAM)
for k in range(24):
    slab(S, 46+k*.55, 46.6+k*.55, 0, 4.6-k*.19, .5, 4.5, PANEL)
beam3(S(46, 5.6, 4.5), S(59.2, 1.0, 4.5), .12, .12, STEEL)

# the roof: the garden, skylights and plant
for x, z, w, t in ((6820, 3858, 52, 34), (6750, 3850, 36, 24)):
    box((x, z), (1, .06), H, H+.5, w, t, GREEN)
    for _ in range(int(w*t/45)):
        px, pz = x+random.uniform(-w/2+2, w/2-2), z+random.uniform(-t/2+2, t/2-2)
        r = random.uniform(.8, 1.8)
        lathe((px, pz), [(.25, H+.4), (r, H+1.4), (r*.8, H+2.4), (.1, H+3.0)], 6, jit(GREEN, .06))
for x in range(6700, 7120, 24):
    for z in (3815, 3855, 3895):
        if not all(inside(OUT, (x+dx, z+dz)) for dx in (-9, 9) for dz in (-9, 9)) or x < 6860: continue
        if random.random() < .4: box((x, z), (.95, .31), H, H+1.0, 12, 5, DARK, GLASS)
        else: box((x, z), (.95, .31), H, H+random.uniform(1.2, 2.6), random.uniform(5, 10), random.uniform(3, 6), jit(STEEL, .08))

save('koki', [((6590, 3790, 12), (6675, 3850, 12)), ((6840, 4040, 60), (6880, 3900, 8)), ((7000, 3660, 140), (6880, 3860, 0))], (6880, 3860))

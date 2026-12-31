"""Westend, Váci út 1-3 (1999): blender -b --factory-startup -P tools/blender/westend.py [-- preview_folder]
x and z are the city's own, heights count from the street. Dark granite piers and three storeys of glass along Váci út,
pink stone to the north and east with blocks of it standing higher behind, a roof with parking, gardens and glass
ridges, and the great tilted glass canopy on its steel grid over the entrance facing Nyugati. No signs."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *
from museum import inside

PINK, PINK2, GRANITE = (.62, .43, .36), (.70, .54, .45), (.19, .17, .17)
STEEL, PANEL, ROOF, GREEN, LIGHT = (.34, .36, .39), (.82, .83, .84), (.47, .47, .46), (.22, .34, .14), (.45, .62, .66)
H = 17.0
OUT = [(406.7,-1912.6),(418.3,-1897.7),(422.2,-1900.3),(428.7,-1893.9),(424.1,-1890.0),(432.8,-1879.9),(443.5,-1867.4),(448.2,-1870.5),
    (456.4,-1862.3),(452.5,-1859.0),(464.2,-1846.1),(420.0,-1808.6),(416.5,-1805.7),(414.3,-1803.9),(407.5,-1798.1),(379.3,-1774.2),
    (365.6,-1762.6),(363.3,-1760.5),(337.7,-1738.8),(329.0,-1731.4),(324.8,-1727.9),(323.1,-1726.5),(320.9,-1724.6),(318.6,-1722.6),
    (227.4,-1645.2),(201.0,-1622.7),(197.3,-1616.6),(179.9,-1590.4),(165.6,-1599.4),(159.1,-1603.5),(175.6,-1635.0),(185.0,-1653.0),
    (186.3,-1655.6),(187.6,-1658.1),(193.3,-1655.4),(206.8,-1680.6),(228.3,-1720.9),(231.7,-1719.2),(234.9,-1725.0),(236.9,-1728.7),
    (233.1,-1730.6),(240.8,-1747.5),(249.2,-1766.1),(265.2,-1759.0),(269.2,-1766.5),(273.1,-1773.9),(258.2,-1781.6),(262.2,-1789.3),
    (272.2,-1808.6),(302.4,-1867.2),(309.9,-1881.6),(329.0,-1871.8),(331.2,-1870.6),(335.1,-1877.8),(337.6,-1882.3),(342.8,-1881.0),
    (346.3,-1886.8),(350.6,-1893.9),(359.6,-1889.4),(370.6,-1897.7)]


def bays(L, w):
    n = max(int(round(L/w)), 1); return [(L*i/n, L*(i+1)/n) for i in range(n)]


def glazed(f, u0, u1, y0, y1, e=0.):
    rect(f, u0, u1, y0, y1, GLASS, e+.04)
    for a, b in bays(u1-u0, 1.6)[1:]: slab(f, u0+a-.03, u0+a+.03, y0, y1, e+.03, e+.09, STEEL)
    slab(f, u0, u1, (y0+y1)/2-.04, (y0+y1)/2+.04, e+.03, e+.09, STEEL)


def granite(f):
    """the Váci út front"""
    rect(f, 0, f.L, 0, H, PANEL)
    for a, b in bays(f.L, 9.6):
        for y0, y1 in ((.3, 4.6), (5.6, 10.6), (11.6, 15.2)): glazed(f, a, b, y0, y1)
        slab(f, a, b, 4.8, 5.4, 0, .9, STEEL)
    for u, _ in bays(f.L, 9.6)+[(f.L, 0)]: slab(f, max(u-.7, 0), min(u+.7, f.L), 0, H+.6, 0, .55, GRANITE)
    slab(f, 0, f.L, 15.6, H+.4, 0, .4, GRANITE)


def stone(f, h0=0., h=H, e=0.):
    rect(f, 0, f.L, h0, h, PINK, e)
    y = h0+.4 if h0 else 5.6
    if not h0 and f.L > 3: glazed(f, .5, f.L-.5, .3, 4.2, e); slab(f, 0, f.L, 4.6, 5.1, e, e+.25, GRANITE)
    while y+2.4 < h-.6:
        for a, b in bays(f.L, 3.2):
            if b-a > 2: m = (a+b)/2; rect(f, m-.85, m+.85, y+.5, y+2.4, GLASS, e+.04); slab(f, m-.95, m+.95, y+.34, y+.5, e, e+.12, PINK2)
        slab(f, 0, f.L, y+2.9, y+3.05, e, e+.08, PINK2); y += 3.2
    slab(f, 0, f.L, h-.4, h+.3, e-.3, e+.2, PINK2)


for i, a in enumerate(OUT):
    f = F(a, OUT[(i+1) % len(OUT)], OUT)
    west = f.o[0] < -.5 and -1875 < f.p(f.L/2)[1] < -1590
    (granite if west and f.L > 6 else stone)(f)
roof([OUT], H, ROOF)


def block(K, h0, h, glassy=3.4):
    """a part standing higher than the mall: stone below, two floors of glass and sun blades on top"""
    for i in range(4):
        f = F(K[i], K[(i+1) % 4], K)
        stone(f, h0, h-glassy*2)
        rect(f, 0, f.L, h-glassy*2, h, PANEL)
        for k in (0, 1): y = h-glassy*(2-k); glazed(f, .3, f.L-.3, y+.5, y+glassy-.2); slab(f, 0, f.L, y, y+.14, 0, .7, STEEL)
        slab(f, 0, f.L, h, h+.25, -.2, 1.1, STEEL)
    roof([K], h, ROOF)


def inland(a, b, e0, e1):
    """a rectangle along the wall a-b, from e0 to e1 metres inside it"""
    f = F(a, b, OUT); return [tuple(float(v) for v in f.p(u, -e)) for u, e in ((1, e0), (f.L-1, e0), (f.L-1, e1), (1, e1))]


block(inland((272.2,-1808.6), (302.4,-1867.2), 3, 19), H, 34)
block(inland((193.3,-1655.4), (228.3,-1720.9), 3, 17), H, 30)
block(inland((337.7,-1738.8), (407.5,-1798.1), 3, 20), H, 27)

# the roof: the glass ridge over the inner street, parking with lamps, gardens
for p, q in (((196, -1628), (262, -1722)), ((262, -1722), (322, -1800)), ((322, -1800), (385, -1868))):
    p, q = np.array(p, float), np.array(q, float); d = (q-p)/np.linalg.norm(q-p); n = np.array((-d[1], d[0]))
    for s in (-1, 1):
        a, b = p+n*5*s, q+n*5*s
        quad(P(a[0], H+.6, a[1]), P(b[0], H+.6, b[1]), P(q[0], H+3.4, q[1]), P(p[0], H+3.4, p[1]), GLASS, (n[0]*s, 1, n[1]*s))
        box((a+b)/2, d, H, H+.6, np.linalg.norm(q-p), .5, STEEL)
        for k in range(int(np.linalg.norm(q-p)/3.5)+1):
            t = d*3.5*k; beam3(P(a[0]+t[0], H+.62, a[1]+t[1]), P(p[0]+t[0], H+3.46, p[1]+t[1]), .14, .1, STEEL)
    beam3(P(p[0], H+3.45, p[1]), P(q[0], H+3.45, q[1]), .3, .2, STEEL)
for x, z, w, t in ((262, -1680, 22, 12), (296, -1745, 26, 14), (290, -1822, 16, 16), (240, -1662, 16, 9)):
    box((x, z), (.6, -.8), H, H+.45, w, t, PANEL, False); box((x, z), (.6, -.8), H, H+.5, w-1, t-1, GREEN)
    for k in range(9):
        cx, cz = x+random.uniform(-t, t)*.3, z+random.uniform(-t, t)*.3
        lathe((cx, cz), [(.1, H+.4), (.9, H+1.0), (.7, H+1.8), (0, H+2.3)], 7, jit(GREEN, .2))
for x in range(350, 440, 18):
    for z in (-1868, -1840, -1815):
        if not inside(OUT, np.array((x, z), float)): continue
        lathe((x, z), [(.12, H), (.08, H+5.5)], 6, GRANITE); box((x, z), (1, 1), H+5.5, H+5.8, 1.1, 1.1, GRANITE)

# the entrance towards Nyugati: a wall of glass between two granite pylons, the canopy on its grid high above
E = F((165.6,-1599.4), (179.9,-1590.4), OUT)
if E.a[0] > E.p(E.L)[0]: E.a, E.d = E.p(E.L), -E.d      # u runs to the right as one looks at it: to the south-east
rect(E, 0, E.L, 0, H, PANEL, .05)
glazed(E, 1.6, E.L-1.6, .3, 4.4, .05); glazed(E, 1.6, E.L-1.6, 12.6, 16.6, .05)
for u0, u1, col in ((1.8, 9.6, (.74, .30, .32)), (10.2, E.L-1.8, (.20, .42, .66))): rect(E, u0, u1, 5.8, 12.0, col, .1)
slab(E, 1.2, E.L-1.2, 4.6, 5.2, 0, 2.2, STEEL)
for u in (.7, E.L-.7): slab(E, u-.9, u+.9, 0, H+3, 0, 1.0, GRANITE)


def canopy(u, v):
    """v from the wall outwards; it widens and climbs, further to the left than to the right"""
    a, b = -2-15*v, E.L+1+7*v
    return np.array(E(a+(b-a)*u, H+2+12*v-2.5*v*u, -3+22*v))


for i in range(13):
    u = i/12; beam3(canopy(u, 0), canopy(u, 1), .24, .4, STEEL)
for j in range(9):
    v = j/8; beam3(canopy(0, v), canopy(1, v), .2 if 0 < j < 8 else .5, .3 if 0 < j < 8 else .7, STEEL)
for i in range(12):      # every other pane, so the sky shows through it
    for j in range(8):
        if (i+j) % 2: continue
        K = [canopy(i/12, j/8), canopy((i+1)/12, j/8), canopy((i+1)/12, (j+1)/8), canopy(i/12, (j+1)/8)]
        quad(*[tuple(k+(0, .2, 0)) for k in K], GLASS, (0, 1, 0))
for u in (.2, .8):
    foot = np.array(E(E.L*u, H-1, .8)); beam3(foot, canopy(u, .65), .45, .45, STEEL); beam3(E(E.L*u, 9, .9), canopy(u, .35), .35, .35, STEEL)

save('westend', [((60, -1520, 45), (230, -1680, 10)), ((100, -1530, 4), (175, -1600, 16)), ((130, -1800, 30), (290, -1790, 10))], (310, -1750))

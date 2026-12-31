"""The Museum of Military History, a barracks of the 1840s on the north edge of the Castle Hill: blender -b --factory-startup -P tools/blender/military.py [-- preview_folder]
x and z are the city's own, heights count from the promenade. The outline is the mapped one: pale plaster over a rusticated
ground floor, round-headed windows below, tall ones above, red tiles; old gun barrels stand along the front."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *

WALL, LOW, TRIM, TILE, IRONW, GUN = (.86, .76, .55), (.72, .65, .52), (.90, .85, .72), (.62, .30, .22), (.17, .20, .22), (.14, .17, .14)
BODY = [(-2055.3, -810.7), (-2046.0, -797.9), (-2077.9, -773.4), (-2063.6, -753.9), (-2053.7, -761.0), (-2045.6, -750.6), (-2055.4, -743.2), (-2049.0, -735.1), (-2003.4, -768.6), (-2029.5, -801.6), (-2026.9, -803.5),
        (-2017.3, -810.3), (-2005.4, -791.6), (-1984.5, -758.7), (-2006.4, -742.9), (-2038.4, -719.9), (-2018.4, -693.4), (-2034.4, -680.9), (-2065.8, -723.9), (-2099.0, -767.4), (-2097.5, -768.7), (-2101.9, -774.9)]
H = 11.0


def side(f):
    L = f.L
    if L < .3: return
    rect(f, 0, L, 0, 4.6, LOW); rect(f, 0, L, 4.6, H, WALL)
    for k in range(5): slab(f, 0, L, .7+k*.75, .76+k*.75, 0, .07, TRIM)
    slab(f, 0, L, 0, .6, 0, .2, LOW); cornice(f, 0, L, 4.6, .35, False); cornice(f, 0, L, H-.55, .7)
    if L < 2.6: return
    n = max(int(L/3.9+.5), 1); w = L/n
    for i in range(n):
        u = w*(i+.5); arch(f, u, 1.0, 2.8, min(.85, w*.25), IRONW, TRIM, .02); window(f, u, 5.6, min(1.35, w*.38), 2.7, True, .02); window(f, u, 8.9, min(1.1, w*.3), 1.1, False, .02)


def hip(a, b, c, d):
    """tiles over a wing with the corners a b (one long side) c d (the other)"""
    a, b, c, d = (np.array(p, float) for p in (a, b, c, d))
    m0, m1 = (a+d)/2, (b+c)/2; w = float(np.linalg.norm(a-d)); t = (m1-m0)/np.linalg.norm(m1-m0); r0, r1 = m0+t*w/2, m1-t*w/2
    V3 = lambda p, y: (float(p[0]), float(y), float(p[1])); top = H+w*.24; mid = (a+b+c+d)/4
    for p, q, r, s_ in ((a, b, r1, r0), (c, d, r0, r1), (b, c, r1, r1), (d, a, r0, r0)):
        o = (p+q)/2-mid; o = o/np.linalg.norm(o)
        quad(V3(p, H), V3(q, H), V3(r, top), V3(s_, top), jit(TILE, .05), (float(o[0]), .8, float(o[1])))
    beam3(V3(r0, top), V3(r1, top), .3, .25, (.45, .22, .17))


def military():
    for a, b in zip(BODY, BODY[1:]+BODY[:1]): side(F(a, b, BODY))
    roof([BODY], H, (.45, .24, .19))
    for w in (((-2099.0, -767.4), (-2034.4, -680.9), (-2018.4, -693.4), (-2083.0, -780.0)), ((-2040.0, -718.0), (-1984.5, -758.7), (-1997.0, -778.0), (-2052.0, -735.0)),
              ((-1984.5, -758.7), (-2005.4, -791.6), (-2022.0, -781.0), (-2001.0, -748.0)), ((-2003.4, -768.6), (-2029.5, -801.6), (-2043.0, -791.0), (-2017.0, -758.0)),
              ((-2046.0, -797.9), (-2077.9, -773.4), (-2066.0, -758.0), (-2035.0, -782.0))):
        hip(*w)
    for u in range(6):      # the guns on the promenade side
        a, b = np.array((-2099.0, -767.4)), np.array((-2065.8, -723.9)); p = a+(b-a)*(u+.5)/6; d = (b-a)/np.linalg.norm(b-a); o = np.array((-d[1], d[0]))
        if o[0] > 0: o = -o
        c = p+o*3.0
        beam3((float(c[0]-d[0]*1.1), .9, float(c[1]-d[1]*1.1)), (float(c[0]+d[0]*1.3), 1.1, float(c[1]+d[1]*1.3)), .34, .34, GUN)
        for s in (-.5, .5): beam3((float(c[0]-d[0]*s), 0, float(c[1]-d[1]*s)), (float(c[0]-d[0]*s), .9, float(c[1]-d[1]*s)), .22, .5, (.33, .22, .14))


if __name__ == '__main__':
    military()
    save('military', views=[((-2150, -700, 20), (-2060, -745, 6)), ((-2130, -860, 90), (-2045, -755, 5)), ((-2100, -725, 3), (-2070, -735, 5))], centre=(-2045, -755))

"""The Museum of Applied Arts (Lechner and Pártos, 1896) on Üllői út: blender -b --factory-startup -P tools/blender/applied.py [-- preview_folder]
x and z are the city's own, heights count from the street. The outline is the mapped one; dark stone, yellow brick, the
green and gold Zsolnay roofs and the domes from photographs on Wikimedia Commons."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *
import numpy as np
import sheets

STONE_D, BRICK, TRIM, GREEN, GREEN2, GOLDT, CERA, IRONW, GOLD = (.30, .27, .23), (.79, .70, .48), (.40, .36, .29), (.14, .44, .27), (.19, .52, .33), (.80, .66, .24), (.55, .62, .50), (.17, .19, .20), (.86, .68, .24)
BODY = [(1019.0, 1260.5), (1021.1, 1257.2), (1013.9, 1252.0), (1006.6, 1246.7), (1004.5, 1249.8), (982.3, 1233.1), (978.4, 1232.7), (949.0, 1254.5), (916.0, 1278.8), (920.0, 1284.5), (922.6, 1282.6), (941.1, 1308.7),
        (951.6, 1301.8), (934.9, 1278.6), (952.3, 1265.4), (957.5, 1272.4), (961.3, 1272.4), (962.6, 1268.7), (957.3, 1261.1), (975.4, 1249.0), (983.8, 1255.7), (982.0, 1258.6), (982.5, 1262.5), (962.0, 1291.4),
        (962.2, 1295.7), (990.2, 1314.9), (994.5, 1314.0), (1014.2, 1286.9), (1018.1, 1287.6), (1021.1, 1283.9), (1030.0, 1290.2), (997.8, 1319.5), (995.9, 1317.4), (985.5, 1326.0), (994.4, 1336.6), (1023.8, 1310.4),
        (1049.8, 1287.2), (1050.5, 1283.5)]
M, D, O = (1013.9, 1252.0), (.805, .594), (.594, -.805)      # middle of the entrance, along the front, out of it
H, RIDGE = 17.7, 28.0


def at(u, y, e): return (M[0]+D[0]*u+O[0]*e, y, M[1]+D[1]*u+O[1]*e)


def pinnacle(x, y, z, h, col=TRIM):
    lathe((x, z), [(.42, y), (.34, y+h*.45), (.55, y+h*.5), (.05, y+h*.86)], 6, col); lathe((x, z), [(.05, y+h*.8), (.26, y+h*.9), (.0, y+h)], 6, GOLD)


PINK = (1., 0., 1.)      # joined.py lays the repeated piece of photographed wall on this
BAY = 4.42
ARCH = ((2.21, 1.9, (9.9, 11.5, 12.35), .3), (1.62, .8, (5.55, 7.1, 7.45), .25), (2.82, .8, (5.55, 7.1, 7.45), .25), (1.46, .72, (15.15, 16.3, 16.9), .2), (2.64, .72, (15.15, 16.3, 16.9), .2))


def wallof(p, q, poly_):
    """sheets.wall with its outward side the polygon's"""
    f = F(p, q, poly_); g = sheets.wall(p, q)
    return g if float(np.dot(g.o, f.o)) > 0 else sheets.wall(q, p)


def side(f):
    """the photographed bay repeated, small ceramic gables and pinnacles over the eaves; the ground floor stays modelled"""
    L = f.L
    if L < .3: return
    rect(f, 0, L, 0, 5.2, PINK); slab(f, 0, L, 0, 1.0, 0, .3, STONE_D)
    if L < 2.4: sheets.pane('front', f, 0, L, 5.2, H, 0, min(L, .7), 5.2, H); return
    n = max(int(L/BAY+.5), 1); w = L/n
    for i in range(n):
        u0 = w*i; u = u0+w/2; r = min(.85, w*.2)
        sheets.pane('front', f, u0, u0+w, 5.2, H, 0, BAY, 5.2, H, e=.02, holes=ARCH)
        arch(f, u, 1.3, 3.5, r, IRONW, STONE_D, .02)
        if i % 2 == 0:
            sheets.poly('front', f, [(u-1.1, H), (u+1.1, H), (u+1.1, H+1.9), (u, H+3.4), (u-1.1, H+1.9)], lambda x, h: (29.6+(x-u)*.95, .1+(h-H)), .25)
            p = f(u, H+3.2, .2); pinnacle(float(p[0]), H+3.2, float(p[2]), 1.4)
    slab(f, 0, L, H-.15, H+.15, 0, .4, STONE_D)
    for i in range(n+1):
        p = f(min(max(w*i, .4), L-.4), H, .2); pinnacle(float(p[0]), H, float(p[2]), 2.4)


def slope(a, b, c, d, s0, s1, k0, k1):
    """the quad a-b (below) d-c (above) shows s0..s1, k0..k1 of the sheet"""
    for p, q in (((a, b, c), ((s0, k0), (s1, k0), (s1, k1))), ((a, c, d), ((s0, k0), (s1, k1), (s0, k1)))):
        if np.linalg.norm(np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))) < 1e-4: continue
        sheets.V.append([tuple(map(float, v)) for v in p]); sheets.UV.append(list(q)); sheets.K.append(sheets.NAMES.index('front'))


def tiles(a, b, c, d, out):
    """a roof slope from eave a-b to ridge d-c laid with the photographed meander tiles"""
    a, b, c, d = (np.array(v, float) for v in (a, b, c, d))
    n = max(int(np.linalg.norm(b-a)/3.6+.5), 1)
    if np.dot(np.cross(b-a, d-a), out) < 0: a, b, c, d = b, a, d, c
    for i in range(n):
        s, t = i/n, (i+1)/n
        slope(a+(b-a)*s, a+(b-a)*t, d+(c-d)*t, d+(c-d)*s, 24.02, 27.58, .1, 12.9)


def hip(c0, c1, c2, c3, r0, r1):
    """eaves c0-c1 (one long side) and c2-c3 (the other), ridge r0-r1; all as (u, e)"""
    C0, C1, C2, C3 = (np.array(at(u, H, e)) for u, e in (c0, c1, c2, c3)); R0, R1 = (np.array(at(u, RIDGE, e)) for u, e in (r0, r1))
    mid = (C0+C1+C2+C3)/4
    for a, b, c, d in ((C0, C1, R1, R0), (C2, C3, R0, R1), (C1, C2, R1, R1), (C3, C0, R0, R0)):
        o = (a+b)/2-mid; o = o/(np.linalg.norm(o)+1e-9)
        tiles(a, b, c, d, (float(o[0]), .7, float(o[2])))
    beam3(tuple(R0), tuple(R1), .35, .4, GOLD)
    n = int(np.linalg.norm(R1-R0)/1.8)
    for i in range(n+1):
        p = R0+(R1-R0)*i/max(n, 1); lathe((float(p[0]), float(p[2])), [(.16, RIDGE), (.28, RIDGE+.6), (.0, RIDGE+1.2)], 5, GOLD)


def dome(x, z, prof, turn=math.pi/8):
    """an eight-sided tiled dome with gilt ribs; prof is (radius, height) from the eaves up"""
    ang = [turn+TAU*k/8 for k in range(9)]
    ring = lambda r, h, a: (x+r*math.cos(a), h, z+r*math.sin(a))
    for j, ((r0, h0), (r1, h1)) in enumerate(zip(prof, prof[1:])):
        for k in range(8):
            for i in range(5):
                a, b = ang[k]+(ang[k+1]-ang[k])*i/5, ang[k]+(ang[k+1]-ang[k])*(i+1)/5
                def P_(r, h, t): 
                    p, q = np.array(ring(r, h, ang[k])), np.array(ring(r, h, ang[k+1])); return tuple(p+(q-p)*t)
                slope(P_(r0, h0, i/5), P_(r0, h0, (i+1)/5), P_(r1, h1, (i+1)/5), P_(r1, h1, i/5), 24.1+i*.5, 24.6+i*.5, 1.0+(j % 3)*2.0, 3.0+(j % 3)*2.0)
        for k in range(8): beam3(ring(r0+.1, h0, ang[k]), ring(r1+.1, h1, ang[k]), .25, .25, GOLD)


def drum(x, z, r, h0, h1, turn=math.pi/8):
    pts = [(x+r*math.cos(turn+TAU*k/8), z+r*math.sin(turn+TAU*k/8)) for k in range(8)]
    for a, b in zip(pts, pts[1:]+pts[:1]):
        f = F(a, b, pts); rect(f, 0, f.L, h0, h1, BRICK); slab(f, 0, f.L, h1-.6, h1, 0, .45, STONE_D); slab(f, 0, .45, h0, h1, 0, .3, STONE_D)
        arch(f, f.L/2, h0+1.4, h1-2.9, f.L*.27, IRONW, STONE_D, .02)
        quad(f(.2, h1, .3), f(f.L-.2, h1, .3), f(f.L/2, h1+2.6, .3), f(f.L/2, h1+2.6, .3), jit(STONE_D, .02), (f.o[0], 0, f.o[1]))
        beam3(f(.2, h1, .3), f(f.L/2, h1+2.6, .3), .28, .28, CERA); beam3(f(f.L-.2, h1, .3), f(f.L/2, h1+2.6, .3), .28, .28, CERA)
        p = f(0, h1, .1); pinnacle(float(p[0]), h1, float(p[2]), 4.0)


TOWER = ((-6.2, .6), (6.2, .6), (9, -3.8), (9, -11), (6.2, -15), (-6.2, -15), (-9, -11), (-9, -3.8))


def entrance():
    pts = [(at(u, 0, e)[0], at(u, 0, e)[2]) for u, e in TOWER]
    f = wallof(pts[0], pts[1], pts); L = f.L; s = lambda u: 5+u*12.4/L
    ring = [(0, 3.3), (L, 3.3), (L, 26), (L*.71, 26), (L*.71, 29), (L*.5, 31.2), (L*.29, 29), (L*.29, 26), (0, 26)]
    sheets.poly('front', f, ring, lambda u, h: (s(u), h))
    rect(f, 0, L, 0, 3.3, PINK); arch(f, L/2, 0, 3.2, 2.6, IRONW, STONE_D, .05)
    for u in (.3, L-.3): p = f(u, 26, .1); pinnacle(float(p[0]), 26, float(p[2]), 4.0)
    p = f(L/2, 31, .1); pinnacle(float(p[0]), 31, float(p[2]), 2.2)
    for i in range(1, 8):      # the other faces take the photographed left chamfer
        g = wallof(pts[i], pts[(i+1) % 8], pts); flip = i != 1; low = 3.3 if i in (1, 7) else H-1
        sheets.pane('front', g, 0, g.L, low, 26, 23.15 if flip else 18.05, 18.05 if flip else 23.15, low, 26)
        if i in (1, 7): rect(g, 0, g.L, 0, 3.3, PINK); arch(g, g.L/2, 0, 3.1, 1.3, IRONW, STONE_D, .05)
        p = g(0, 26, .1); pinnacle(float(p[0]), 26, float(p[2]), 3.6)
    roof([pts], 26, (.30, .28, .24))


def applied():
    sheets.NAMES.append('front')
    B2 = [BODY[0]]+[(at(u, 0, .4)[0], at(u, 0, .4)[2]) for u in (6.2, -6.2)]+BODY[4:]
    for i, (a, b) in enumerate(zip(B2, B2[1:]+B2[:1])):
        if i > 2: side(wallof(a, b, B2))
    roof([B2], H-.1, (.34, .36, .36))
    hip((-39, -5), (48, -5), (45, -21), (-34, -21), (-30, -13), (38, -13))
    hip((-61, -78), (-39, -7), (-32.5, -21), (-47.5, -69), (-54, -72), (-38, -19))
    hip((48, -8), (34, -78), (27, -64), (35.5, -21), (42.5, -18), (32, -68))
    hip((-18, -23), (-18, -63), (20, -63), (20, -23), (1, -28), (1, -58))
    hip((-60, -80), (-25, -88), (-21, -77), (-48, -69), (-50, -76), (-28, -80))
    entrance()
    c = at(0, 0, -7)
    dome(c[0], c[2], [(7.3, 26), (7.8, 29.5), (7.5, 33), (6.6, 36.5), (5.0, 39.6), (2.9, 41.6), (2.3, 42.2)])
    lathe((c[0], c[2]), [(2.9, 42.2), (2.9, 42.8), (2.0, 42.8), (2.0, 45.6), (2.7, 45.8), (2.7, 46.3), (1.5, 46.5), (2.2, 48.0), (1.7, 49.2), (.5, 50.2), (.35, 51.2), (.7, 51.8), (.0, 53.5)], 8, GOLD)
    for k in range(8):
        p = (c[0]+2.45*math.cos(TAU*k/8), c[2]+2.45*math.sin(TAU*k/8)); pinnacle(p[0], 42.8, p[1], 4.2, GOLD)
    pavilion(46, -8)


def pavilion(u0, e0):
    """the eight-sided domed pavilion on the street corner: the wings' bay on each face"""
    p = at(u0, 0, e0); r = 5.8
    pts = [(p[0]+r*math.cos(math.pi/8+TAU*k/8), p[2]+r*math.sin(math.pi/8+TAU*k/8)) for k in range(8)]
    for a, b in zip(pts, pts[1:]+pts[:1]):
        side(wallof(a, b, pts)); f = wallof(a, b, pts); rect(f, 0, f.L, H, 20, PINK); slab(f, 0, f.L, 19.8, 20.3, 0, .4, STONE_D)
        q = f(0, 20, .1); pinnacle(float(q[0]), 20, float(q[2]), 3.4)
    dome(p[0], p[2], [(5.5, 20), (5.8, 22.5), (5.2, 25.1), (3.6, 27.3), (1.5, 28.7), (.5, 29.7)])
    pinnacle(p[0], 29.5, p[2], 3.6, GOLD)

if __name__ == '__main__':
    applied()
    v = lambda u, h, e: (at(u, h, e)[0], at(u, h, e)[2], h)
    sheets.save_panels('applied')
    save('applied_base', views=[(v(0, 12, 95), (at(0, 0, -10)[0], at(0, 0, -10)[2], 20)), (v(-90, 30, 45), (at(-5, 0, -15)[0], at(-5, 0, -15)[2], 16)), (v(30, 110, 40), (at(0, 0, -40)[0], at(0, 0, -40)[2], 10))], centre=(1000, 1275))

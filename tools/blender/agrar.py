"""The Ministry of Agriculture on Kossuth square (Bukovics, 1885-87): blender -b --factory-startup -P tools/blender/agrar.py [-- preview_folder]
x and z are the city's own, heights count from the ground at the front. The outline, the courtyards and the front's
projecting middle are the mapped ones; heights, ornament and colours from photographs on Wikimedia Commons."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
import museum as M
from museum import F, rect, slab, cornice, window, column, figure, beam3, inside      # after stone's: same names
from mathutils.geometry import tessellate_polygon

WALL, BASE, STO, STO2, WHITE = (.76, .73, .65), (.68, .65, .57), (.83, .80, .72), (.66, .63, .56), (.85, .83, .76)
ROOF, DARK, DOOR = (.27, .27, .29), (.20, .18, .16), (.22, .13, .08)
M.WALL, M.STO, M.STO2, M.WHITE, M.FRAME = WALL, STO, STO2, WHITE, (.83, .80, .72)
OUT = [(-464.6, -1070.0), (-458.3, -999.3), (-453.7, -943.7), (-516.5, -933.7), (-516.6, -937.6), (-516.9, -971.8), (-517.1, -1022.0), (-519.0, -1061.4)]
YARDS = [[(-500.0, -1022.0), (-478.7, -1023.1), (-480.6, -1045.6), (-500.4, -1044.7)], [(-499.3, -985.2), (-476.0, -986.3), (-478.1, -1010.3), (-499.6, -1009.1)], [(-498.0, -955.0), (-473.3, -957.3), (-474.3, -973.6), (-498.4, -972.0)]]
G, H, TOP = 9.0, 19.0, 24.8      # the arcade's cornice, the main one, the attic's
RISE = 4.6


def arcade(f, u0, u1, deep=1.6, bay=4.0, at=None, photo=False):
    """the ground floor: rusticated piers and round arches, dark behind"""
    """at: the arches' centres, where they were measured; photo: the face gets the photograph, so no windows"""
    n = max(int((u1-u0)/bay+.5), 1); w = (u1-u0)/n; spring = 5.4
    at = at or [u0+w*(i+.5) for i in range(n)]; r = 1.55 if photo else w*.34
    rect(f, u0, u1, 0, G, DARK, -deep)
    quad(f(u0, spring+r+.4, -deep), f(u1, spring+r+.4, -deep), f(u1, spring+r+.4, 0), f(u0, spring+r+.4, 0), jit(STO2, .02), (0, -1, 0))
    edges = [u0]+[(a+b)/2 for a, b in zip(at, at[1:])]+[u1]
    for c, a, b in zip(at, edges, edges[1:]):
        for p, q in ((a, c-r), (c+r, b)):
            rect(f, p, q, 0, spring, BASE)
            for k in range(8): slab(f, p, q, .5+k*.6, .5+k*.6+.48, 0, .09, BASE)
        for s in (-1, 1):
            x = c+s*r; rect_ = quad(f(x, 0, 0), f(x, spring, 0), f(x, spring, -deep), f(x, 0, -deep), jit(STO2, .02), (-s*f.d[0], 0, -s*f.d[1]))
            slab(f, x-.3, x+.3, spring-.25, spring, 0, .18, STO)
        rect(f, a, c-r, spring, G, WALL); rect(f, c+r, b, spring, G, WALL)
        arc = [(c-r*math.cos(math.pi*k/12), spring+r*math.sin(math.pi*k/12)) for k in range(13)]
        for (p, y), (q, z) in zip(arc, arc[1:]):
            quad(f(p, y, 0), f(q, z, 0), f(q, G, 0), f(p, G, 0), jit(WALL, .02), (f.o[0], 0, f.o[1]))
            quad(f(p, y, 0), f(q, z, 0), f(q, z, -deep), f(p, y, -deep), jit(STO2, .02), (0, -1, 0))
            beam3(f(p, y+.12, .02), f(q, z+.12, .02), .16, .3, STO)
        slab(f, c-.22, c+.22, spring+r-.1, spring+r+.55, 0, .22, STO)
        rect(f, c-.9, c+.9, 0, 3.6, DOOR, -deep+.05)
        if not photo: window(f, c, 4.3, 1.8, 1.7, 0, -deep+.05)
    slab(f, u0, u1, 0, .5, -.1, .15, STO2)


def upper(f, u0, u1, bay=3.6, e=0., photo=False):
    """two storeys over the arcade, the attic with its small windows, the two cornices"""
    rect(f, u0, u1, G, TOP, WALL, e)
    cornice(f, u0, u1, G-.3, .5+e, False); slab(f, u0, u1, 14.0, 14.25, e, e+.2, STO)
    cornice(f, u0, u1, H-.6, .8+e); cornice(f, u0, u1, TOP-.62, .55+e, False)
    n = max(int((u1-u0)/bay+.5), 1); w = (u1-u0)/n
    for i in range(0 if photo else n):
        u = u0+w*(i+.5); k = min(1., w/bay)
        window(f, u, 10.3, 1.45*k, 2.6, 2 if i % 2 else 1, e); window(f, u, 14.9, 1.4*k, 2.2, 1, e); window(f, u, 19.3, 1.1*k, 1.4, 0, e)


def balusters(f, u0, u1, y, e):
    slab(f, u0, u1, y, y+.18, e-.3, e+.1, STO); slab(f, u0, u1, y+.95, y+1.15, e-.32, e+.12, STO)
    n = max(int((u1-u0)/.55), 1)
    for i in range(n): u = u0+(u1-u0)*(i+.5)/n; slab(f, u-.11, u+.11, y+.18, y+.95, e-.18, e-.02, WHITE)


def pavilion(f, u0, u1, e):
    """an end of the front: paired columns round a tall window, a pediment, a raised attic with urns"""
    upper(f, u0, u1, (u1-u0)/2.6, e, True)
    for u in (u0+.7, u0+1.9, u1-1.9, u1-.7):
        slab(f, u-.5, u+.5, G+.2, G+1.3, e, e+1.0, STO); column(f.p(u, e+.55), G+1.3, H-.75, .38)
    slab(f, u0, u1, H-.7, H-.1, e, e+1.15, WHITE)
    c = (u0+u1)/2; half = (u1-u0)/2+.2; y = H+.02
    quad(f(c-half, y, e+.85), f(c+half, y, e+.85), f(c, y+2.6, e+.85), f(c, y+2.6, e+.85), jit(STO, .02), (f.o[0], 0, f.o[1]))
    for s in (-1, 1): beam3(f(c+s*(half+.2), y+.1, e+.9), f(c, y+2.75, e+.9), .9, .3, WHITE)
    for du, h in ((-1.4, 1.1), (0, 1.8), (1.4, 1.1)): figure(f, c+du, y+.1, h, e+1.1)
    slab(f, u0+.6, u1-.6, TOP, TOP+2.2, e-1.6, e+.1, WALL); cornice(f, u0+.6, u1-.6, TOP+2.2, .35+e, False)
    for u in (u0+1.0, u1-1.0):
        q = f.p(u, e-.3); lathe((float(q[0]), float(q[1])), [(.45, TOP+2.8), (.2, TOP+3.2), (.55, TOP+3.7), (.15, TOP+4.2), (0, TOP+4.6)], 10, STO)


def front(solid):
    """the face to the square: two end pavilions, and between them the projecting middle with its colonnade"""
    f = F((-516.9, -971.8), (-517.1, -1022.0), solid)      # u runs along the middle
    L, E = f.L, 8.2; P = 8.5
    arcade(Shift(f, E), 0, L, 4.0, at=[L/2+p for p in (-21., -14.4, -9.6, -4.8, 0, 4.8, 9.6, 14.4, 21.)], photo=True)
    for u, s in ((0, -1), (L, 1)):      # the projection's two sides
        g = F(tuple(f.p(u, E)), tuple(f.p(u, 0)), [tuple(f.p(0, 0)), tuple(f.p(L, 0)), tuple(f.p(L, E)), tuple(f.p(0, E))])
        arcade(g, 0, g.L, 1.0, g.L/2)
    # the terrace over the arcade, the loggia's wall behind the columns
    quad(f(0, G, 0), f(L, G, 0), f(L, G, E), f(0, G, E), jit(STO2, .02), (0, 1, 0))
    cornice(Shift(f, E), -.3, L+.3, G-.3, .55, True)
    for u0, u1 in ((0, P), (L-P, L)):
        g = Shift(f, E-.9); rect(g, u0, u1, G, G+.01, WALL)
        pavilion(f, u0, u1, E-1.0)
        for u in (u0, u1):
            box(f.p(u, (E-1.0)/2), f.o, G, TOP, E-1.0, .2, WALL)
    upper(f, P, L-P, (L-2*P)/9, 3.4, True)
    balusters(f, P, L-P, G+.2, E)
    n = 9; w = (L-2*P)/n
    for u in [L/2+s*p for p in (2.4, 7.1, 11.9) for s in (-1, 1)]+[L/2+s*p for p in (16.9, 18.1) for s in (-1, 1)]:
            slab(f, u-.45, u+.45, G+.2, G+1.2, E-1.2, E-.3, STO); column(f.p(u, E-.75), G+1.2, H-.7, .36)
    quad(f(P, H-.7, 3.4), f(L-P, H-.7, 3.4), f(L-P, H-.7, E-.3), f(P, H-.7, E-.3), jit(STO2, .02), (0, -1, 0))
    slab(f, P, L-P, H-.7, H+.02, E-1.3, E-.2, WHITE); cornice(f, P, L-P, H+.02, E-.1+.4)
    quad(f(P, H+.6, 3.4), f(L-P, H+.6, 3.4), f(L-P, H+.6, E), f(P, H+.6, E), jit(STO2, .02), (0, 1, 0))
    balusters(f, P, L-P, H+.64, E-.1)
    for i in range(n+1):
        u = P+.3+(L-2*P-.6)*i/n; figure(f, u, H+1.8, 1.9, E-.25); slab(f, u-.3, u+.3, H+.64, H+1.8, E-.55, E+.05, STO)
    for u, col in ((L/2-5, (.0, .2, .6)), (L/2, None), (L/2+5, (.0, .2, .6))):
        beam3(f(u, G+1.4, E), f(u, G+4.6, E+2.4), .08, .08, DARK)
        for k, c in enumerate(((.8, .1, .15), (.92, .92, .9), (.1, .42, .2)) if col is None else (col, col, col)):
            a = G+4.5-k*.55; e = E+2.3-k*.4
            for s in (-1, 1): quad(f(u, a, e), f(u, a-.55, e-.4), f(u, a-1.9, e-.4), f(u, a-1.35, e), c, (s*f.d[0], 0, s*f.d[1]))


class Shift(F):
    """the same wall, moved out by e"""
    def __init__(s, f, e): s.a, s.d, s.o, s.L = f.a+f.o*e, f.d, f.o, f.L


def inset(ring, k):
    """the ring moved k into itself (k < 0: out)"""
    ring = [np.array(p, float) for p in ring]; lines = []
    for a, b in zip(ring, ring[1:]+ring[:1]):
        d = (b-a)/np.linalg.norm(b-a); n = np.array((-d[1], d[0]))
        if not inside([tuple(p) for p in ring], (a+b)/2+n*.3): n = -n
        lines.append((a+n*k, d))
    out = []
    for i in range(len(ring)):
        (p, d), (q, e) = lines[i-1], lines[i]; x = d[0]*e[1]-d[1]*e[0]
        out.append(q if abs(x) < .12 else p+d*(((q-p)[0]*e[1]-(q-p)[1]*e[0])/x))
    return out


def roofs():
    hi = TOP+RISE; loops = []
    for ring, k in [(OUT, 6.5)]+[(y, -4.0) for y in YARDS]:
        lo = inset(ring, .4 if k > 0 else -.4); up = inset(ring, k); loops.append(up)
        for i in range(len(ring)):
            j = (i+1) % len(ring); a, b, c, d = lo[i], lo[j], up[j], up[i]
            m = (a+b)/2-(c+d)/2
            quad(P(a[0], TOP, a[1]), P(b[0], TOP, b[1]), P(c[0], hi, c[1]), P(d[0], hi, d[1]), jit(ROOF, .04), (m[0], abs(k), m[1]))
    V3 = [[Vector((p[0], p[1], 0)) for p in r] for r in loops]; flat = [v for l in V3 for v in l]
    for t in tessellate_polygon(V3):
        quad(*[P(flat[i].x, hi, flat[i].y) for i in t], P(flat[t[2]].x, hi, flat[t[2]].y), jit(ROOF, .05), (0, 1, 0))
    # dormers on the slope to the square, and chimneys
    f = F((-516.9, -934.0), (-519.0, -1061.4), OUT)
    for i in range(22):
        u = 5+i*(f.L-10)/21; c = f.p(u, -2.4)
        box(c, f.d, TOP+1.0, TOP+2.6, 1.3, 1.4, STO); window(Shift(f, -1.7), u, TOP+1.3, .8, 1.0); box(c, f.d, TOP+2.6, TOP+2.85, 1.7, 1.8, ROOF)
    random.seed(7)
    for i in range(30):
        x, z = random.uniform(-508, -465), random.uniform(-1062, -942)
        if any(inside(y, (x, z)) for y in YARDS): continue
        if inside([tuple(p) for p in loops[0]], (x, z)) and not any(inside([tuple(p) for p in l], (x, z)) for l in loops[1:]): box((x, z), (1, .05), hi, hi+1.4, 1.6, .8, BASE)


def agrar():
    front(OUT)
    # the two corners of the front, outside the middle part
    for a, b in (((-516.5, -933.7), (-516.9, -971.8)), ((-517.1, -1022.0), (-519.0, -1061.4))):
        f = F(a, b, OUT); zc = -996.9
        at = [(p+zc-f.a[1])/f.d[1] for p in [s*(25.1+(53-25.1)/5*(k+.5)) for k in range(5) for s in (-1, 1)]+[-60.5, 60.5]]
        arcade(f, 0, f.L, 3.0, at=sorted(u for u in at if 0 < u < f.L), photo=True)
        corner = 0 if abs(f.a[1]+933.7) < 1 or abs(f.a[1]+1061.4) < 1 else f.L-10
        other = (10, f.L) if corner == 0 else (0, f.L-10)
        pavilion(f, corner, corner+10, .5); upper(f, *other, photo=True)
    for i, (a, b) in enumerate(zip(OUT, OUT[1:]+OUT[:1])):
        if i in (3, 4, 5, 6): continue      # the front
        f = F(a, b, OUT)
        if f.L < 1: continue
        arcade(f, 0, f.L, .7, 4.2); upper(f, 0, f.L)
    for yard in YARDS:
        for a, b in zip(yard, yard[1:]+yard[:1]):
            f = F(a, b, yard); f.a, f.d, f.o = f.p(f.L), -f.d, -f.o
            rect(f, 0, f.L, 0, G, BASE); upper(f, 0, f.L, 3.9)
    roofs()


if __name__ == '__main__':
    agrar()
    eye = lambda x, z, h: (x, z, h)
    # the face to the square takes the photograph (tools/hybrid/agrar.json); the rest keeps its colours
    import stone, sheets
    V_, C_ = stone.V[:], stone.C[:]; stone.V.clear(); stone.C.clear(); sheets.NAMES.append('front')
    for i, c in enumerate(C_):
        t = np.array(V_[3*i:3*i+3], float); n = np.cross(t[2]-t[0], t[1]-t[0]); ar = np.linalg.norm(n); n = n/max(ar, 1e-9)
        x, y, z = t.mean(0); high = t[:, 1].max()
        if ar > .02 and x < -510 and (n[0] < -.97 and (high <= TOP+.05 or abs(z+996.9) > 52 and high <= TOP+2.3) or n[0] < -.45 and high <= H) and tuple(c) != DARK and tuple(c) != DOOR:
            sheets.V.append(t); sheets.UV.append([(p[2]+996.9, p[1]) for p in t]); sheets.K.append(0)
        else: stone.V.extend(V_[3*i:3*i+3]); stone.C.append(c)
    sheets.save_panels('agrar')
    save('agrar_base')

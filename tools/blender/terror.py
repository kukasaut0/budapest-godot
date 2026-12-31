"""The House of Terror, Andrássy út 60: blender -b --factory-startup -P tools/blender/terror.py [-- preview_folder]
x and z are the city's own, heights count from the street. The outline and courtyard are the mapped ones, with the street
corner cut as the building has it. The two street fronts and the cut corner wear straightened photographs
(tools/hybrid/terror_flat.py); the black blade round the eaves has the word cut through it, so the sun writes it on the wall.
Writes terror_base.npz and terror_panels.npz; tools/hybrid/terror_model.py joins them."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *
import sheets

WALL, LOW, TRIM, BLACK, IRONW, ROOF = (.52, .55, .61), (.43, .46, .52), (.55, .58, .64), (.06, .06, .07), (.15, .17, .19), (.40, .41, .43)
SHADE = (.36, .38, .42)
OUT = [(741.7, -1049.8), (752.6, -1060.7), (758.1, -1065.9), (779.3, -1042.4), (761.9, -1026.9), (752.7, -1037.3)]
YARD = [(760.3, -1058.4), (755.0, -1053.3), (762.7, -1045.3), (764.3, -1046.7), (765.6, -1045.4), (769.3, -1049.0)]
CUT = 2.7      # the street corner OUT[4] is cut this far back along both fronts


def toward(p, q, d):
    L = math.dist(p, q); return (p[0]+(q[0]-p[0])*d/L, p[1]+(q[1]-p[1])*d/L)


A, B = toward(OUT[4], OUT[5], CUT), toward(OUT[4], OUT[3], CUT)
RING = OUT[:4]+[B, A]+OUT[5:]
H, EAVES, BLADE, W = 21.2, 22.3, 22.5, 2.8      # top of the photographs, top of the great cornice, the blade and how far it stands out
FOOT = 3.5
FONT = {'T': ('11111', '00100', '00100', '00100', '00100', '00100', '00100'), 'E': ('11111', '10000', '10000', '11110', '10000', '10000', '11111'),
        'R': ('11110', '10001', '10001', '11110', '10100', '10010', '10001'), 'O': ('01110', '10001', '10001', '10001', '10001', '10001', '01110')}


def eaves(f, a=0., b=0.):
    """the great cornice on its brackets; a, b: how much the ends widen per metre out (mitred corners)"""
    for y0, y1, e in ((21.2, 21.6, .25), (21.95, EAVES, .95), (EAVES, BLADE, .5)):
        slab(f, -a*e, f.L+b*e, y0, y1, 0, e, SHADE if e != .95 else TRIM)
    for i in range(int(f.L/.85)):
        u = .4+.85*i; slab(f, u, u+.25, 21.6, 21.95, 0, .8, TRIM)


def house(f):
    """a back side, which no street sees"""
    L = f.L
    if L < .3: return
    rect(f, 0, L, 0, H, WALL); cornice(f, 0, L, 6.6, .3, False); slab(f, 0, L, 21.2, BLADE, 0, .3, SHADE)
    if L < 2.6: return
    n = max(int(L/3.4+.5), 1); w = L/n
    for i in range(n):
        for y, h, hood in ((3.4, 2.4, False), (8.4, 2.7, True), (12.8, 2.6, True), (17.3, 2.0, False)): window(f, w*(i+.5), y, min(1.35, w*.42), h, hood, .02)


def front(p, q, name, s0, columns, door=None, a=0., b=0.):
    """a street front from p (left) to q: the photographed sheet from FOOT up over a plinth with its ledge and cellar grilles"""
    f = sheets.wall(p, q); L = f.L
    sheets.pane(name, f, 0, L, FOOT, H, s0, s0+L, FOOT, H)
    rect(f, 0, L, 0, FOOT, LOW)
    slab(f, 0, L, 0, .35, 0, .22, SHADE); slab(f, 0, L, 2.15, 2.4, 0, .28, TRIM); slab(f, 0, L, FOOT-.12, FOOT+.08, 0, .14, TRIM)
    for k in range(3): slab(f, 0, L, 2.62+.28*k, 2.66+.28*k, 0, .03, SHADE)
    for u in columns:
        if door is None or abs(u-door) > 1.2: rect(f, u-.55, u+.55, .55, 1.6, IRONW, .24); slab(f, u-.62, u+.62, 1.6, 1.75, 0, .26, TRIM)
    if door is not None:
        rect(f, door-.9, door+.9, 0, 3.3, IRONW, .32)
        for u in (door-1.15, door+.9): slab(f, u, u+.25, 0, 3.5, 0, .5, TRIM)
        slab(f, door-1.2, door+1.2, 3.3, 3.55, 0, .55, TRIM)
    for y, e in ((6.6, .3), (16.45, .22), (20.55, .2)): slab(f, 0, L, y, y+.14, 0, e, TRIM)      # the ledges between the storeys
    eaves(f, a, b)
    return f


def blade(p, q, word, k0, k1):
    """the flat black blade standing out over a front, pierced by the word (left to right from outside); k0, k1: the slant of
    its ends, metres of length per metre out"""
    f = sheets.wall(p, q); L = f.L; y = BLADE
    if word:
        pu = (L-1.0)/(7*len(word)-1); pe = (W-1.25)/7; x0 = .5
        us = [0.]+[x0+pu*i for i in range(7*len(word))]+[L]
        es = [0., 1.05]+[1.05+pe*r for r in range(1, 8)]+[W]      # clear of the cornice below
        for i, (u0, u1) in enumerate(zip(us, us[1:])):
            for r, (e0, e1) in enumerate(zip(es, es[1:])):
                k, c = divmod(i-1, 7); row = 7-r      # the letters' tops outward, so they read from the street
                if 0 <= i-1 < 7*len(word) and c < 5 and 0 <= row < 7 and FONT[word[k]][row][c] == '1': continue
                m0 = [f(u0-(k0*e if i == 0 else 0), y, e) for e in (e0, e1)]; m1 = [f(u1+(k1*e if i == len(us)-2 else 0), y, e) for e in (e1, e0)]
                for side in (-1, 1): quad(m0[0], m1[1], m1[0], m0[1], BLACK, (0, side, 0))
    else:
        for side in (-1, 1): quad(f(0, y, 0), f(L, y, 0), f(L+k1*W, y, W), f(-k0*W, y, W), BLACK, (0, side, 0))
    slab(f, -k0*W, L+k1*W, y-.14, y+.24, W-.14, W, BLACK); slab(f, -k0*W, L+k1*W, y+.16, y+.24, W, W+.03, (.8, .8, .8))


def terror():
    for a, b in zip(RING, RING[1:]+RING[:1]):
        if (a, b) in ((OUT[3], B), (B, A), (A, OUT[5]), (OUT[5], OUT[0])): continue
        house(F(a, b, RING))
    k = math.tan(math.pi/8)      # the mitre at each end of the cut corner
    front(OUT[0], A, 'csen', -30.5, [2.75, 6.7, 9.3, 11.9, 14.5, 17.1, 19.7, 22.3, 25.9], b=k)
    front(A, B, 'cham', 0, [1.91], a=k, b=k)
    front(B, OUT[3], 'andr', 2.7, [u-2.7 for u in (4.95, 7.45, 9.9, 12.35, 14.8)], door=17.25-2.7, a=k)
    f = sheets.wall(B, OUT[3]); u0, u1 = 8.6, 13.4      # the balcony over the middle of the Andrássy front
    slab(f, u0, u1, 7.0, 7.35, 0, 1.15, TRIM); slab(f, u0, u1, 8.25, 8.4, .95, 1.15, TRIM)
    for i in range(20): u = u0+.08+(u1-u0-.26)*i/19; slab(f, u, u+.1, 7.35, 8.25, 1.0, 1.1, TRIM)
    for u in (u0+.3, u1/2+u0/2-.2, u1-.7): slab(f, u, u+.4, 6.3, 7.0, 0, .8, SHADE)
    for a, b in zip(YARD, YARD[1:]+YARD[:1]):
        f = F(a, b, YARD); f.a, f.d, f.o = f.p(f.L), -f.d, -f.o      # seen from inside the courtyard
        rect(f, 0, f.L, 0, H, LOW)
        for i in range(max(int(f.L/3), 1)):
            for y in (2.0, 8.4, 12.8, 17.3): window(f, f.L*(i+.5)/max(int(f.L/3), 1), y, 1.1, 2.2, False, .02)
    roof([RING, YARD], H, ROOF)
    blade(B, OUT[3], 'TERROR', k, 0)      # Andrássy út (south-east)
    blade(OUT[0], A, 'TERROR', 0, k)      # Csengery utca (south-west)
    blade(A, B, '', k, k)
    for p, q, end in ((B, OUT[3], 1), (OUT[0], A, 0)):      # the black side walls at the far ends, from the pavement to the blade
        f = sheets.wall(p, q); u = f.L*end-.35*end
        slab(f, u, u+.35, 0, BLADE+.24, 0, W, BLACK)


if __name__ == '__main__':
    terror()
    sheets.save_panels('terror')
    save('terror_base', views=[((795, -1005, 14), (765, -1037, 12)), ((720, -1000, 35), (760, -1045, 12)), ((784, -1012, 3), (768, -1034, 16))], centre=(760, -1046))

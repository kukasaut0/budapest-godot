"""Récsei Center, the former Récsei bus garage (1920s): blender -b --factory-startup -P tools/blender/recsei.py [-- preview_folder]
x and z are the city's own, heights count from the street. A wide hall of pale yellow plaster with white pilasters,
tall small-paned windows and stepped gables, under rows of low pitched roofs with glazed lanterns. No signs."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *

YELLOW, WHITE, BASE = (.82, .70, .42), (.86, .84, .78), (.56, .52, .44)
IRON, ROOF, TIN = (.20, .21, .22), (.34, .33, .34), (.50, .52, .54)
H = 9.0
OUT = [(2793,-881),(2882,-882),(2882,-778),(2809,-778),(2809,-769),(2793,-769)]


def bays(L, w):
    n = max(int(round(L/w)), 1); return [(L*i/n, L*(i+1)/n) for i in range(n)]


def window_(f, u, w, y0, y1, e=.05):
    rect(f, u-w/2, u+w/2, y0, y1, GLASS, e)
    for k in range(1, int(w/.8)+1): slab(f, u-w/2+k*w/(int(w/.8)+1)-.03, u-w/2+k*w/(int(w/.8)+1)+.03, y0, y1, e, e+.05, IRON)
    for k in range(1, int((y1-y0)/.9)+1): slab(f, u-w/2, u+w/2, y0+k*.9, y0+k*.9+.05, e, e+.05, IRON)
    slab(f, u-w/2-.3, u+w/2+.3, y1, y1+.35, 0, .22, WHITE)
    slab(f, u-w/2-.2, u+w/2+.2, y0-.2, y0, 0, .2, WHITE)


for i, a in enumerate(OUT):
    f = F(a, OUT[(i+1) % len(OUT)], OUT)
    rect(f, 0, f.L, 0, H, YELLOW)
    slab(f, 0, f.L, 0, .9, 0, .12, BASE)
    slab(f, 0, f.L, H-1.0, H-.6, 0, .35, WHITE)
    slab(f, 0, f.L, H-.1, H+.35, -.3, .3, WHITE)
    if f.L > 8:
        bs = bays(f.L, 6.4)
        for u0, u1 in bs:
            slab(f, u0, u0+.7, .9, H+.9, 0, .3, WHITE); slab(f, u0-.1, u0+.8, H+.9, H+1.15, -.1, .4, WHITE)
            window_(f, (u0+u1)/2+.35, (u1-u0)*.62, 1.4, 6.6)
        slab(f, f.L-.7, f.L, .9, H+.9, 0, .3, WHITE)
roof([OUT], H, ROOF)

# the stepped gables in the middle of the western and southern fronts
for a, b in (((2793,-881), (2793,-769)), ((2882,-778), (2809,-778))):
    f = F(a, b, OUT); m = f.L/2
    for half, y1 in ((11.0, H+2.6), (7.5, H+4.4), (3.5, H+5.6)):
        slab(f, m-half, m+half, H, y1, -.4, .45, YELLOW)
        slab(f, m-half-.3, m+half+.3, y1, y1+.35, -.5, .65, WHITE)
    for u in (-11, -7.5, -3.5, 3.5, 7.5, 11):
        slab(f, m+u-.35, m+u+.35, .9, H+(2.6 if abs(u) > 8 else 4.4 if abs(u) > 4 else 5.6), .45, .65, WHITE)
    slab(f, m-7.5, m+7.5, 0, H, 0, .45, YELLOW)
    window_(f, m, 5.6, 4.2, H+2.4, .5)
    rect(f, m-2.6, m+2.6, .1, 3.4, GLASS, .52)
    for u in (-2.6, -.9, .9, 2.6): slab(f, m+u-.06, m+u+.06, .1, 3.4, .52, .6, IRON)
    slab(f, m-4, m+4, 3.5, 3.8, .45, 2.2, IRON)
    for u in (-5.4, 5.4): window_(f, m+u, 2.4, 1.4, 6.6, .5)

# the roofs: rows of low gables running east and west, a glazed lantern on each
x0, x1 = 2796.0, 2879.0
n = 6
for k in range(n):
    z0 = -879+k*(99/n); z1 = z0+99/n; m = (z0+z1)/2
    y = H+2.6
    for za, zb, nz in ((z0, m-2.0, -1), (z1, m+2.0, 1)):
        quad(P(x0, H+.2, za), P(x1, H+.2, za), P(x1, y, zb), P(x0, y, zb), jit(ROOF, .02), (0, 1, .25*nz))
        rows = 30
        for j in range(rows+1):
            x = x0+(x1-x0)*j/rows
            beam3(P(x, H+.25, za), P(x, y+.05, zb), .07, .07, TIN)
    for za, nz in ((m-2.0, -1), (m+2.0, 1)):
        quad(P(x0, y, za), P(x1, y, za), P(x1, y+1.3, za), P(x0, y+1.3, za), GLASS, (0, 0, nz))
        quad(P(x0, y+1.3, za+.3*nz), P(x1, y+1.3, za+.3*nz), P(x1, y+2.1, m), P(x0, y+2.1, m), TIN, (0, 1, .4*nz))
        for j in range(43):
            x = x0+(x1-x0)*j/42
            beam3(P(x, y, za+.02*nz), P(x, y+1.3, za+.02*nz), .09, .09, WHITE)
    for x, nx in ((x0, -1), (x1, 1)):
        quad(P(x, H, z0), P(x, H+.2, z0), P(x, y, m-2.0), P(x, H, m-2.0), YELLOW, (nx, 0, 0))
        quad(P(x, H, m-2.0), P(x, y, m-2.0), P(x, y, m+2.0), P(x, H, m+2.0), YELLOW, (nx, 0, 0))
        quad(P(x, H, m+2.0), P(x, y, m+2.0), P(x, H+.2, z1), P(x, H, z1), YELLOW, (nx, 0, 0))
        quad(P(x, y, m-2.0), P(x, y+1.3, m-2.0), P(x, y+2.1, m), P(x, y+1.3, m+2.0), WHITE, (nx, 0, 0))
        quad(P(x, y, m-2.0), P(x, y+1.3, m+2.0), P(x, y, m+2.0), P(x, y, m), WHITE, (nx, 0, 0))

save('recsei', [((2700, -790, 25), (2805, -825, 7)), ((2760, -690, 40), (2835, -810, 6)), ((2960, -960, 70), (2840, -830, 6))], (2838, -828))

"""The Continental hotel on Dohány utca (the former Hungária bath, Ágoston brothers, 1909; rebuilt 2010) on its mapped outline, after
photographs on Wikimedia Commons (looked at, not copied): the stone front with its bronze doorway, the reclining bathers on blue mosaic,
the tall five-light window between thin iron masts, the narrow slit windows and the two pointed pylons; beside it the plain new wing.
No lettering.
blender -b --factory-startup -P tools/blender/continental.py [-- preview_folder]"""
import json, math, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import gresham
from gresham import *
from classic import roof

STONE3, PALE3, BASE, CREAM = (.70, .62, .48), (.80, .73, .60), (.36, .36, .37), (.80, .76, .68)
BRONZE, BLUE, GREEN, PANE, WOOD = (.19, .12, .08), (.36, .47, .70), (.22, .34, .28), (.10, .14, .18), (.46, .22, .10)
SLATE3 = (.36, .38, .40)
gresham.PALE = PALE3


def grid(f, u0, u1, y0, y1, e, step=.42):
    """dark glass behind a fine bronze lattice"""
    rect(f, u0, u1, y0, y1, PANE, e)
    for u in np.arange(u0, u1+.01, (u1-u0)/max(round((u1-u0)/step), 1)): slab(f, u-.025, u+.025, y0, y1, e, e+.05, BRONZE)
    for y in np.arange(y0, y1+.01, (y1-y0)/max(round((y1-y0)/step), 1)): slab(f, u0, u1, y-.025, y+.025, e, e+.04, BRONZE)


def spire(f, u, e, y0, y1, r, col):
    p = f.p(u, e); lathe((float(p[0]), float(p[1])), [(r, y0), (r, y0+(y1-y0)*.45), (r*1.35, y0+(y1-y0)*.5), (r, y0+(y1-y0)*.55), (.02, y1)], 4, col)


def bather(f, u, y, s):
    """a reclining figure sitting up at the outer end: head, raised arms, trunk and legs stretched to the middle"""
    def limb(a, b, t, e=.32):
        n = max(int(math.dist(a, b)/(t*.22)), 2)
        for k in range(n+1): w = k/n; ball(f, u+s*(a[0]+(b[0]-a[0])*w), e, y+a[1]+(b[1]-a[1])*w, t*.55, PALE3)
    limb((.35, .65), (.1, 1.55), .5); limb((.05, 1.6), (.02, 1.85), .2); ball(f, u, .4, y+2.05, .27, PALE3)
    for e in (.18, .5): limb((.12, 1.6), (-.45, 1.9), .14, e); limb((-.45, 1.9), (-.05, 2.2), .12, e)
    limb((.3, .65), (1.2, .5), .42); limb((1.2, .5), (1.75, .95), .26); limb((1.75, .95), (2.5, .35), .2)
    limb((.4, .45), (2.4, .2), .22, .55)
    for du in np.arange(-.6, 2.6, .28): ball(f, u+s*du, .2, y+random.uniform(0, .25), random.uniform(.16, .3), jit(PALE3, .05))


def front(f):
    L = f.L; m = L/2
    rect(f, 0, L, 0, 23.0, STONE3, 0)
    for y in np.arange(1.9, 21.4, 1.05): slab(f, 0, L, y, y+.035, 0, .012, BASE)
    slab(f, 0, L, 0, 1.3, 0, .14, BASE)
    # the doorway
    for s in (-1, 1):
        slab(f, m+s*3.0-.45, m+s*3.0+.45, 0, 8.3, 0, .42, PALE3)
        slab(f, m+s*3.0-.25, m+s*3.0+.25, 6.6, 8.1, .42, .46, GREEN)
        for y in (6.9, 7.35, 7.8): ball(f, m+s*3.0, .46, y, .15, GOLD)
    grid(f, m-2.55, m+2.55, 4.9, 7.2, .1, .3)
    grid(f, m-2.55, m-1.35, .2, 4.3, .1, .3); grid(f, m+1.35, m+2.55, .2, 4.3, .1, .3)
    slab(f, m-2.55, m+2.55, 4.3, 5.6, .1, .28, BRONZE)
    for s in (-1, 0, 1): relief_dark(f, m+s*1.75, 4.95, 1.1 if s else 1.8, .95, .28)
    rect(f, m-1.0, m+1.0, 0, 4.3, WOOD, .14)
    for u in (-1.0, -.02, .98): slab(f, m+u, m+u+.05, 0, 4.3, .14, .2, BRONZE)
    for u in (-.5, .5):
        for y in (1.2, 2.8): ball(f, m+u, .1, y, .24, BRONZE)
    for s in (-1, 1):
        slab(f, m+s*1.35-.2, m+s*1.35+.2, 0, 5.6, .1, .36, BRONZE); spire(f, m+s*1.35, .4, 5.2, 8.0, .24, (.45, .25, .14))
    slab(f, m-3.45, m+3.45, 7.25, 8.25, 0, .3, PALE3); slab(f, m-3.9, m+3.9, 8.25, 8.65, 0, .7, PALE3)
    for u in np.linspace(-1.9, 1.9, 13): slab(f, m+u-.09, m+u+.09, 7.55, 7.95, .3, .34, GOLD)
    # the bathers on their blue ground
    rect(f, m-3.6, m+3.6, 8.65, 11.6, BLUE, .04)
    for _ in range(260):
        u, y = random.uniform(-3.5, 3.4), random.uniform(8.7, 11.45); rect(f, m+u, m+u+.12, y, y+.12, jit(BLUE, .12), .05)
    bather(f, m-2.7, 8.65, 1); bather(f, m+2.7, 8.65, -1)
    for u in np.linspace(-1.4, 1.4, 9): ball(f, m+u, .3, 8.85+.25*(1-abs(u)/1.5), random.uniform(.2, .34), jit(PALE3, .05))
    # the balcony and the tall window
    slab(f, m-4.3, m+4.3, 12.1, 12.6, 0, .9, PALE3)
    for u in (-3.4, -1.1, 1.1, 3.4): slab(f, m+u-.2, m+u+.2, 11.6, 12.1, 0, .6, PALE3)
    iron_rail(f, m-4.2, m+4.2, 12.6, .82)
    for i in range(5):
        u0 = m-3.6+i*1.44
        grid(f, u0+.16, u0+1.28, 12.7, 15.9, .06, .36); grid(f, u0+.16, u0+1.28, 17.1, 20.6, .06, .36)
        relief(f, u0+.72, 16.5, 1.0, .8, .08)
    for i in range(6): u = m-3.6+i*1.44; slab(f, u-.16, u+.16, 12.6, 20.8, 0, .3, PALE3)
    slab(f, m-3.9, m+3.9, 20.8, 21.25, 0, .4, PALE3)
    for s in (-1, 1):
        u = m+s*4.3
        beam3(f(u, 12.6, .85), f(u, 22.4, .5), .11, .11, (.33, .17, .10))
        for y in (13.3, 18.5, 22.4): ball(f, u, .7, y, .22, IRONC)
    # the sides: narrow lights, small bays and the low windows
    for s, u in ((-1, 2.9), (1, L-2.9)):
        for du, y1 in ((-.85, 19.2), (0, 20.6), (.85, 19.2)):
            grid(f, u+du-.24, u+du+.24, 10.0, y1, .03, .3)
            for y in (13.0, 16.1): slab(f, u+du-.3, u+du+.3, y, y+.35, .03, .14, PALE3)
        slab(f, u-1.4, u+1.4, 9.55, 10.0, 0, .35, PALE3)
        for k, y in enumerate((5.4, 5.9, 6.4)): slab(f, u-1.0-.2*k, u+1.0+.2*k, y, y+.5, 0, .35+.18*k, PALE3)
        iron_rail(f, u-1.35, u+1.35, 6.9, .65)
        for du in (-.7, 0, .7): grid(f, u+du-.24, u+du+.24, 7.0, 8.9, .02, .3)
        rect(f, u-1.0, u+1.0, .1, 3.3, WOOD, .06); grid(f, u-.85, u+.85, 1.3, 3.1, .09, .4)
        slab(f, u-1.2, u+1.2, 3.3, 3.65, 0, .2, PALE3); grid(f, u-1.0, u+1.0, 3.9, 5.0, .03, .35)
    # frieze, gable and pylons
    slab(f, 0, L, 21.5, 21.75, 0, .3, PALE3)
    for u in np.arange(.8, L-.5, .9):
        if abs(u-2.9) > 1.6 and abs(u-L+2.9) > 1.6: rect(f, u-.24, u+.24, 22.0, 22.55, GREEN, .03)
    slab(f, 0, L, 22.8, 23.2, 0, .45, PALE3)
    for y0, half in ((23.2, 6.2), (23.6, 4.6), (24.0, 3.0), (24.4, 1.5)): slab(f, m-half, m+half, y0, y0+.4, -.4, .1, STONE3)
    for u in (2.9, L-2.9):
        slab(f, u-1.35, u+1.35, 21.75, 25.4, -1.4, .28, STONE3); relief(f, u, 22.6, 2.3, 1.2, .3)
        slab(f, u-1.55, u+1.55, 25.4, 25.75, -1.6, .45, PALE3)
        spire(f, u, -.6, 25.75, 28.6, 1.45, PALE3)


def relief_dark(f, u, y, w, h, e):
    for _ in range(int(w*h*14)):
        ball(f, u+random.uniform(-w/2, w/2), e, y+random.uniform(-h/2, h/2), random.uniform(.07, .14), jit(BRONZE, .05))


def plain(f, wall, floors, fh, shop):
    top = 4.2+floors*fh
    rect(f, 0, f.L, 0, top, wall, 0); slab(f, 0, f.L, top-.3, top, 0, .25, PALE3); slab(f, 0, f.L, 3.8, 4.1, 0, .2, PALE3)
    if f.L < 2.6: return
    n = max(int(f.L/2.7), 1); w = f.L/n
    for i in range(n):
        m = w*(i+.5)
        if shop: grid(f, m-w*.4, m+w*.4, .3, 3.4, .04, 1.3)
        for k in range(floors): window(f, m, 5.0+k*fh, 1.2, 1.9)


def make(outer, holes):
    for i in range(len(outer)):
        a, b = outer[i], outer[(i+1) % len(outer)]
        f = F(a, b, outer)
        mx, mz = (a[0]+b[0])/2, (a[1]+b[1])/2
        if math.dist((mx, mz), (915.5, 62.5)) < 3: front(f)
        elif math.dist((mx, mz), (894, 77.5)) < 3: plain(f, CREAM, 5, 3.2, True)
        else: plain(f, CREAM, 5, 3.2, False)
    for h in holes:
        for i in range(len(h)):
            f = F(h[i], h[(i+1) % len(h)], h)
            quad(f(0, 0, 0), f(f.L, 0, 0), f(f.L, 20.2, 0), f(0, 20.2, 0), jit(CREAM, .03), (-f.o[0], 0, -f.o[1]))
    roof([outer, *holes], 20.2, SLATE3)
    # the raised hall behind the bath front
    a, b = (925, 56), (906, 69); f = F(a, b, outer)
    for u in (0, f.L): quad(f(u, 20.2, 0), f(u, 20.2, -12), f(u, 23.0, -12), f(u, 23.0, 0), jit(STONE3, .02), (f.d[0]*(1 if u else -1), 0, f.d[1]*(1 if u else -1)))
    quad(f(0, 20.2, -12), f(f.L, 20.2, -12), f(f.L, 23.0, -12), f(0, 23.0, -12), jit(STONE3, .02), (-f.o[0], 0, -f.o[1]))
    quad(f(0, 23.0, 0), f(f.L, 23.0, 0), f(f.L, 23.0, -12), f(0, 23.0, -12), jit(SLATE3, .02), (0, 1, 0))


if __name__ == '__main__':
    random.seed(20082)
    e = next(e for e in json.load(open(MAP))['elements'] if e['id'] == 20082 and e['type'] == 'relation')
    make(*[r if i == 0 else [r] for i, r in enumerate(rings(e))])
    save('continental', [((938, 92, 14), (915, 62, 12)), ((926, 77, 3), (915, 62, 8)), ((955, 130, 60), (905, 55, 12))], (905, 55))

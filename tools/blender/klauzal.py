"""The Klauzál tér market hall, the front on Akácfa utca, after photographs: yellow brick with red bands, tall arched
windows along the wings, the two end pavilions with their carriage doors, and the middle with its great arch, the green
iron wall with the clock in it and the pediment."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import save, quad, box, lathe
import classical
classical.STONE, classical.SHADE, classical.WHITE, classical.BASE = (.83, .69, .46), (.70, .58, .39), (.84, .79, .68), (.66, .61, .52)
classical.FRAME, classical.DOOR = (.10, .14, .13), (.06, .09, .09)
from classical import *

BRICK, PALE, ROUGH = classical.STONE, classical.WHITE, classical.BASE
RED, IRON = (.64, .34, .23), (.07, .115, .105)
# the mapped edge along the street: pavilion, wing, middle, wing, pavilion
PARTS = [((746.9, -343.1), (754.1, -334.3), 'end', .7), ((752.8, -333.2), (763.9, -320.3), 'wing', .4),
         ((765.0, -321.2), (772.4, -312.3), 'mid', .7), ((771.3, -311.5), (782.4, -298.0), 'wing', .4),
         ((783.6, -299.1), (791.4, -289.1), 'end', .7)]
OUT = np.array((.772, -.635))


def bands(w, u0, u1, top, e):
    for h in np.arange(2.6, top-.3, 1.3): w.rect(u0, u1, h, h+.14, RED, e)


def quoins(w, u, top, e=0.0):
    h, k = .2, 0
    while h < top-.4:
        ww = .55 if k % 2 else .4
        w.slab(u-ww, u+ww, h, h+.55, PALE, e+.16); h += .62; k += 1


def base(w, u0, u1, e=0.0):
    w.slab(u0, u1, -2.5, 1.5, ROUGH, e+.18); w.slab(u0, u1, 1.5, 1.75, PALE, e+.28)


def cornice(w, u0, u1, h, e=0.0):
    w.slab(u0, u1, h, h+.3, PALE, e+.2); w.slab(u0, u1, h+.3, h+.65, PALE, e+.5)
    for u in np.arange(u0+.3, u1-.1, .55): w.slab(u-.1, u+.1, h-.25, h, PALE, e+.28)


def redarch(w, u, spring, r, th, e):
    for i in range(14):
        a, b = math.pi*i/14, math.pi*(i+1)/14; q = lambda rr, t: w(u+rr*math.cos(t), spring+rr*math.sin(t), e)
        quad(q(r, a), q(r+th, a), q(r+th, b), q(r, b), RED if i % 2 else PALE, O(w))


for a, b, kind, F in PARTS:
    w = wall(a, b, tuple(OUT), F); L = w.L; C = L/2
    if kind == 'wing':
        top = 8.6
        w.rect(0, L, -2.5, top, BRICK, 0); bands(w, 0, L, top, .03); base(w, 0, L)
        n = 4; p = L/n
        for i in range(n):
            u = (i+.5)*p; wd = min(p-1.2, 2.5)
            arched(w, u, 2.3, 4.9, wd, .06); redarch(w, u, 7.2-wd/2, wd/2+wd*.15, .35, .18)
            for k in (-1, 1): w.rect(u+k*wd/6-.04, u+k*wd/6+.04, 2.3, 7.2-wd/2, classical.FRAME, .15)
            for h in (3.4, 4.5): w.rect(u-wd/2, u+wd/2, h, h+.08, classical.FRAME, .15)
        for i in range(n+1): w.slab(max(i*p-.3, 0), min(i*p+.3, L), 1.75, top, BRICK, .14)
        cornice(w, 0, L, top, 0); w.slab(0, L, top+.65, top+1.2, BRICK, .15); w.slab(0, L, top+1.2, top+1.4, PALE, .3)
    elif kind == 'end':
        top = 10.4
        w.rect(0, L, -2.5, top, BRICK, 0); bands(w, 0, L, top, .03); base(w, 0, L)
        quoins(w, .6, top); quoins(w, L-.6, top)
        w.rect(C-2.0, C+2.0, 0, 4.6, classical.DOOR, .24)                        # the carriage door and its lintel
        w.slab(C-2.5, C+2.5, 4.6, 5.3, PALE, .45); w.slab(C-2.3, C+2.3, 5.3, 5.6, PALE, .6)
        for u in (C-2.25, C+2.25): w.slab(u-.25, u+.25, 0, 4.6, PALE, .36)
        arch(w, C, 5.6, 6.3, 2.0, classical.GLASS, .08); redarch(w, C, 6.3, 2.05, .6, .2)
        for u in (C-1.0, C, C+1.0): w.rect(u-.05, u+.05, 5.6, 6.3+math.sqrt(4-(u-C)**2), classical.FRAME, .12)
        cornice(w, -.2, L+.2, top, 0); w.slab(0, L, top+.65, top+1.6, BRICK, .1); w.slab(-.1, L+.1, top+1.6, top+1.95, PALE, .35)
        for u in (.6, L-.6): urn(xz(w, u, .1), top+1.95, 1.0)
    else:
        top = 12.4
        w.rect(0, L, -2.5, top, BRICK, 0); bands(w, 0, L, top, .03)
        for u0, u1 in ((0, 1.9), (L-1.9, L)):
            base(w, u0, u1, .15); w.slab(u0, u1, 1.75, 8.6, BRICK, .2); quoins(w, (u0+u1)/2, 8.6, .1)
            w.slab(u0-.1, u1+.1, 8.6, 9.3, PALE, .5)
        r = C-1.9
        arch(w, C, 0, 8.6, r, IRON, .1)
        redarch(w, C, 8.6, r, .8, .24); redarch(w, C, 8.6, r+.85, .3, .2)
        for k in range(1, 7):                                                    # the glazing above the iron wall
            u = C-r+2*r*k/7
            w.rect(u-.45*r/3.6, u+.45*r/3.6, 6.9, 8.4+math.sqrt(max(r*r-(abs(u-C)+.4)**2, 0)), classical.GLASS, .13)
        for h in (8.2, 9.6, 11.0): w.rect(C-r*.85, C+r*.85, h, h+.09, IRON, .17)
        lathe_c = w(C, 8.4, .3)
        for rr, e, col in ((.85, .24, IRON), (.68, .28, (.92, .91, .86))):
            for i in range(20):
                q = lambda t: w(C+rr*math.cos(t), 8.4+rr*math.sin(t), e)
                a0, a1 = 2*math.pi*i/20, 2*math.pi*(i+1)/20
                quad(w(C, 8.4, e), q(a0), q(a1), q(a1), col, O(w))
        w.slab(C-.04, C+.04, 8.4, 8.95, IRON, .3); w.slab(C, C+.45, 8.36, 8.44, IRON, .3)
        for i in range(8):                                                       # round panes and crossed panels
            u = C-r+2*r*(i+.5)/8
            w.rect(u-.24, u+.24, 6.2, 6.68, classical.GLASS, .16)
        w.slab(C-r, C+r, 6.85, 7.05, IRON, .3); w.slab(C-r, C+r, 5.7, 5.95, IRON, .3)
        for i in range(5):
            u = C-r+2*r*i/4; w.slab(u-.07, u+.07, 0, 5.7, IRON, .24)
        for h in (3.0, 4.3): w.slab(C-r, C+r, h, h+.14, IRON, .2)
        w.rect(C-1.6, C+1.6, 0, 2.9, (.02, .025, .03), .18)
        cornice(w, -.2, L+.2, top, 0)
        for i in range(16):                                                      # the pediment
            u0, u1 = L*i/16, L*(i+1)/16; h = lambda u: top+.65+2.3*(1-abs(u-C)/C)
            quad(w(u0, top+.65, .12), w(u1, top+.65, .12), w(u1, h(u1), .12), w(u0, h(u0), .12), BRICK, O(w))
            quad(w(u0, h(u0), .55), w(u1, h(u1), .55), w(u1, h(u1)+.35, .55), w(u0, h(u0)+.35, .55), PALE, O(w))
            quad(w(u0, h(u0)+.35, .55), w(u1, h(u1)+.35, .55), w(u1, h(u1)+.35, -.2), w(u0, h(u0)+.35, -.2), PALE, (0, 1, 0))
        statue(xz(w, C, .2), top+3.1, .7, PALE)
        for u in (C-.8, C+.8): urn(xz(w, u, .2), top+2.9, .8)

save('klauzal', [((797, -338, 4), (767, -317, 7)), ((830, -350, 35), (768, -316, 6)), ((778, -340, 3), (768, -317, 8))], centre=(769, -316))

"""The museum ship Kossuth (a side-wheel paddle steamer of 1913) at her berth by Vigadó tér, on the length of her mapped outline,
after photographs on Wikimedia Commons (looked at, not copied): white hull over a dark bottom, two paddle boxes, a long saloon
with rows of windows, railed upper decks with an awning aft, the wheelhouse, the tall funnel and two masts. No lettering.
Heights are from the water. blender -b --factory-startup -P tools/blender/kossuth.py [-- preview_folder]"""
import math, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from stone import *
from museum import beam3

WHITE5, DECK5, BOTTOM, BLACK = (.90, .90, .87), (.55, .40, .24), (.30, .07, .05), (.06, .06, .06)
BOW, STERN = np.array((-647.0, -37.0)), np.array((-633.4, 25.0))
L = float(np.linalg.norm(BOW-STERN))
D = (BOW-STERN)/L
N = np.array((-D[1], D[0]))
HALF = 4.3


def at(s, t, y):
    """s metres from the stern towards the bow, t across"""
    p = STERN+D*s+N*t; return (float(p[0]), float(y), float(p[1]))


def half(s):
    """half the deck's width along the hull: a round stern, a long straight middle, a fine bow"""
    if s < 8: return HALF*(.45+.55*math.sin(s/8*math.pi/2))
    if s > L-16: return max(HALF*(1-((s-(L-16))/16)**1.8), .06)
    return HALF


def face(a, b, c, d, col, out):
    quad(a, b, c, d, jit(col, .02), out)


def band(s0, s1, y0, y1, col, w0=1.0, w1=1.0, step=2.0):
    """the hull's side between two heights, both sides"""
    n = max(int((s1-s0)/step), 1)
    for i in range(n):
        a, b = s0+(s1-s0)*i/n, s0+(s1-s0)*(i+1)/n
        for k in (-1, 1): face(at(a, k*half(a)*w0, y0), at(b, k*half(b)*w0, y0), at(b, k*half(b)*w1, y1), at(a, k*half(a)*w1, y1), col, (N[0]*k, 0, N[1]*k))


def deck(s0, s1, y, col, inset=0.0, step=2.0):
    n = max(int((s1-s0)/step), 1)
    for i in range(n):
        a, b = s0+(s1-s0)*i/n, s0+(s1-s0)*(i+1)/n
        face(at(a, -half(a)+inset, y), at(a, half(a)-inset, y), at(b, half(b)-inset, y), at(b, -half(b)+inset, y), col, (0, 1, 0))


def bar(s0, t0, y0, s1, t1, y1, w, col):
    beam3(at(s0, t0, y0), at(s1, t1, y1), w, w, col)


def rail(s0, s1, y, inset=.15):
    n = max(int((s1-s0)/1.3), 1)
    for k in (-1, 1):
        t = lambda s: k*max(half(s)-inset, 0)
        for i in range(n+1):
            s = s0+(s1-s0)*i/n; bar(s, t(s), y, s, t(s), y+1.05, .06, WHITE5)
            if i < n:
                e = s0+(s1-s0)*(i+1)/n
                for h in (.55, 1.05): bar(s, t(s), y+h, e, t(e), y+h, .05, WHITE5)


def house(s0, s1, w, y0, y1, win=1.0, gap=1.5, sill=.9, head=1.9):
    """a deckhouse with a row of windows along each side"""
    for k in (-1, 1):
        face(at(s0, k*w, y0), at(s1, k*w, y0), at(s1, k*w, y1), at(s0, k*w, y1), WHITE5, (N[0]*k, 0, N[1]*k))
        s = s0+.5
        while s+win < s1-.3:
            face(at(s, k*(w+.03), y0+sill), at(s+win, k*(w+.03), y0+sill), at(s+win, k*(w+.03), y0+head), at(s, k*(w+.03), y0+head), GLASS, (N[0]*k, 0, N[1]*k))
            bar(s-.06, k*(w+.06), y0+sill-.06, s+win+.06, k*(w+.06), y0+sill-.06, .07, DECK5)
            s += gap
    for s, k in ((s0, -1), (s1, 1)):
        face(at(s, -w, y0), at(s, w, y0), at(s, w, y1), at(s, -w, y1), WHITE5, (D[0]*k, 0, D[1]*k))
        for t in np.arange(-w+.5, w-1.0, 1.4): face(at(s+k*.03, t, y0+sill), at(s+k*.03, t+.9, y0+sill), at(s+k*.03, t+.9, y0+head), at(s+k*.03, t, y0+head), GLASS, (D[0]*k, 0, D[1]*k))


def roofed(s0, s1, w, y, col=WHITE5):
    face(at(s0, -w, y), at(s0, w, y), at(s1, w, y), at(s1, -w, y), col, (0, 1, 0))
    face(at(s0, -w, y-.12), at(s0, w, y-.12), at(s1, w, y-.12), at(s1, -w, y-.12), col, (0, -1, 0))
    for k in (-1, 1): face(at(s0, k*w, y-.12), at(s1, k*w, y-.12), at(s1, k*w, y), at(s0, k*w, y), col, (N[0]*k, 0, N[1]*k))


def paddle_box(k):
    """the half drum over a wheel, with its sunburst of slats"""
    c, r, t0, t1, y = L*.47, 3.6, k*HALF, k*(HALF+1.9), 1.5
    p = lambda a, R, t: at(c-R*math.cos(a), t, y+R*.82*math.sin(a))
    n = 16
    for i in range(n):
        a, b = math.pi*i/n, math.pi*(i+1)/n
        face(p(a, r, t0), p(b, r, t0), p(b, r, t1), p(a, r, t1), WHITE5, (0, 1, 0))
        face(p(a, r, t1), p(b, r, t1), at(c, t1, y), at(c, t1, y), WHITE5, (N[0]*k, 0, N[1]*k))
        if 0 < i < n: beam3(p(a, 1.0, t1+k*.05), p(a, r*.86, t1+k*.05), .1, .1, BLACK)
        beam3(p(a, r, t1+k*.03), p(b, r, t1+k*.03), .16, .16, DECK5)
        beam3(p(a, 1.0, t1+k*.06), p(b, 1.0, t1+k*.06), .12, .12, DECK5)
    face(at(c-r, t0, .9), at(c+r, t0, .9), at(c+r, t1, .9), at(c-r, t1, .9), WHITE5, (0, -1, 0))
    face(at(c-r, t1, .9), at(c+r, t1, .9), at(c+r, t1, y), at(c-r, t1, y), WHITE5, (N[0]*k, 0, N[1]*k))
    for i in range(8):      # the wheel's floats at the water
        s = c-r+.6+i*(2*r-1.2)/7; face(at(s, t0, -.4), at(s, t1-k*.3, -.4), at(s+.12, t1-k*.3, .9), at(s+.12, t0, .9), (.35, .10, .06), (D[0], 0, D[1]))
    # the sponsons that run from the box along the hull
    for a, b in ((c-r-5, c-r), (c+r, c+r+5)):
        wa, wb = (HALF, HALF+1.9) if a < c else (HALF+1.9, HALF)
        face(at(a, k*HALF, 1.9), at(b, k*HALF, 1.9), at(b, k*wb, 1.9), at(a, k*wa, 1.9), DECK5, (0, 1, 0))
        face(at(a, k*wa, 1.6), at(b, k*wb, 1.6), at(b, k*wb, 1.9), at(a, k*wa, 1.9), WHITE5, (N[0]*k, 0, N[1]*k))


def make():
    band(0, L, -1.2, .35, BOTTOM, .86, .95); band(0, L, .35, .6, BLACK, .95, .97); band(0, L, .6, 2.0, WHITE5, .97, 1.0)
    band(0, L, 1.5, 1.66, DECK5, 1.015, 1.015)
    deck(0, L, 2.0, DECK5)
    for s in np.arange(7, L-9, 1.3):      # portholes
        if abs(s-L*.47) < 9: continue
        for k in (-1, 1): face(at(s, k*(half(s)+.02), .95), at(s+.38, k*(half(s+.38)+.02), .95), at(s+.38, k*(half(s+.38)+.02), 1.3), at(s, k*(half(s)+.02), 1.3), GLASS, (N[0]*k, 0, N[1]*k))
    rail(1, 7, 2.0); rail(L-13, L-.6, 2.0)
    # main deck saloon, its roof the promenade
    house(7, L-13, 3.6, 2.0, 4.5, 1.0, 1.45, .95, 2.05)
    deck(3, L-11, 4.6, WHITE5, .05); band(3, L-11, 4.42, 4.6, WHITE5)
    for s in (3.5, 5.5):
        for k in (-1, 1): bar(s, k*(half(s)-.3), 2.0, s, k*(half(s)-.3), 4.45, .12, WHITE5)
    rail(3, L-11, 4.6)
    # the upper saloon, the awning aft of it
    house(17, L*.47-5, 2.7, 4.6, 6.9, .9, 1.3); roofed(16.6, L*.47-4.6, 3.0, 7.02)
    house(L*.47+3, L-18, 2.7, 4.6, 6.9, .9, 1.3); roofed(L*.47+2.6, L-17.4, 3.0, 7.02)
    for s in np.arange(4.5, 16.5, 2.4):
        for k in (-1, 1): bar(s, k*(half(s)-.35), 4.6, s, k*(half(s)-.35), 6.9, .08, WHITE5)
    roofed(4.0, 16.6, 3.3, 7.0)
    rail(17, L-18, 7.02, 1.3)
    # wheelhouse on the upper deck, forward of the funnel
    s = L*.47+5
    house(s, s+3.4, 1.7, 7.02, 9.35, .8, 1.0, .9, 1.9); roofed(s-.25, s+3.65, 1.95, 9.5)
    # funnel
    p = at(L*.47-1.5, 0, 0)
    lathe((p[0], p[2]), [(1.05, 4.6), (1.0, 11.4)], 18, WHITE5)
    lathe((p[0], p[2]), [(1.07, 10.5), (1.07, 11.7), (.9, 11.7)], 18, BLACK)
    for k in (-1, 1): bar(L*.47-1.5, k*.95, 10.4, L*.47-5, k*2.9, 7.05, .05, BLACK)
    # masts, boats, the jackstaff and the flag
    for sm, h in ((L-12, 14.0), (10.0, 11.0)):
        bar(sm, 0, 2.0, sm, 0, h, .18, DECK5); bar(sm, -1.3, h-2.2, sm, 1.3, h-2.2, .09, DECK5)
    bar(L-12, 0, 14.0, L-.3, 0, 3.2, .03, BLACK); bar(L-12, 0, 14.0, 10, 0, 11.0, .03, BLACK)
    for k in (-1, 1):
        for i in range(8):
            a, b = 19+i*.6, 19.6+i*.6; w = lambda i: .75*math.sin(math.pi*(i+.5)/9)
            face(at(a, k*(3.5-w(i)), 5.9), at(a, k*(3.5+w(i)), 5.9), at(b, k*(3.5+w(i+1)), 5.9), at(b, k*(3.5-w(i+1)), 5.9), (.75, .74, .70), (0, 1, 0))
            for e in (-1, 1): face(at(a, k*3.5+e*w(i), 5.9), at(b, k*3.5+e*w(i+1), 5.9), at(b, k*3.5, 5.2), at(a, k*3.5, 5.2), WHITE5, (N[0]*e, -.5, N[1]*e))
        for sm in (19.6, 22.8): bar(sm, k*3.4, 4.6, sm, k*3.4, 5.4, .1, DECK5)
    bar(.4, 0, 2.0, -.4, 0, 6.0, .08, DECK5)
    for i, col in enumerate(((.62, .08, .09), (.92, .92, .90), (.10, .35, .17))):
        for e in (-1, 1): face(at(-.35, 0, 5.9-i*.35), at(-2.0, 0, 5.75-i*.35), at(-2.0, 0, 5.4-i*.35), at(-.35, 0, 5.55-i*.35), col, (N[0]*e, 0, N[1]*e))
    for k in (-1, 1): paddle_box(k)
    # anchors and lifebuoys
    for k in (-1, 1):
        bar(L-4, k*(half(L-4)+.1), 1.6, L-4, k*(half(L-4)+.1), .8, .14, BLACK); bar(L-4.4, k*(half(L-4.4)+.1), .85, L-3.6, k*(half(L-3.6)+.1), .85, .14, BLACK)
        for s in (9, 15, L-20):
            for i in range(8):
                a, b = TAU*i/8, TAU*(i+1)/8
                beam3(at(s+.35*math.cos(a), k*3.68, 3.2+.35*math.sin(a)), at(s+.35*math.cos(b), k*3.68, 3.2+.35*math.sin(b)), .11, .11, (.75, .12, .08) if i % 2 else WHITE5)


if __name__ == '__main__':
    random.seed(1913)
    make()
    mid = (STERN+BOW)/2
    cx, cz = float(mid[0]), float(mid[1])
    side = lambda a, b, h: (cx+N[0]*a+D[0]*b, cz+N[1]*a+D[1]*b, h)
    save('kossuth', [(side(45, 10, 9), side(0, 0, 4)), (side(-30, 40, 14), side(0, 0, 4)), (side(22, -38, 16), side(0, -5, 4))], (cx, cz))

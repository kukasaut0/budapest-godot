"""The Mai Manó House, Nagymező utca 20: blender -b --factory-startup -P tools/blender/maimano.py [-- preview_folder]
x and z are the city's own, heights count from the street. The front from the street up: shop arches framed in yellow and
green ceramics, a band of green marble, rusticated floor with a balcony, the photographer's glass bay between two niches
with statues, three arched windows under a painted frieze, and the slate mansard with the studio's skylight."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *
from museum import FRAME

BROWN, BROWN2, DARKST = (.47, .39, .32), (.53, .45, .37), (.30, .25, .21)
MARBLE, OCHRE, CLAY, RED = (.12, .22, .17), (.68, .50, .17), (.56, .44, .32), (.47, .17, .14)
IRONG, SLATE, SKY, BRONZE, BACK, DOORR = (.19, .34, .29), (.29, .32, .37), (.48, .60, .68), (.30, .30, .29), (.66, .58, .46), (.42, .12, .09)
OUT = [(347.8, -665.0), (357.0, -654.9), (367.7, -664.5), (369.7, -666.3), (376.3, -672.2), (366.8, -682.4), (352.7, -669.4)]
H = 18.6


def blocks(f, u0, u1, y0, y1, e=0., course=.5):
    """rustication: courses of blocks with joints between them"""
    rect(f, u0, u1, y0, y1, DARKST, e)
    for k in range(int((y1-y0)/course+.5)):
        y, u = y0+k*course, u0-(k % 2)*.6
        while u < u1:
            a, b = max(u, u0), min(u+1.2, u1); u += 1.2
            if b-a > .1: slab(f, a+.03, b-.03, y+.04, min(y+course, y1)-.02, e, e+.09, jit(BROWN if (k+int(u)) % 3 else BROWN2, .03))


def baluster(f, u0, u1, y, e):
    balustrade(f, u0, u1, y, 1.0, CLAY, e)


def statue(f, u, y, h, e):
    for du, s in ((0, 1.), (.42, .62)):
        q = f.p(u+du-.1, e+du*.2); c = (float(q[0]), float(q[1])); k = h*s
        lathe(c, [(k*.17, y), (k*.11, y+k*.45), (k*.15, y+k*.66), (k*.06, y+k*.76), (k*.1, y+k*.84), (k*.08, y+k*.94), (0, y+k)], 8, BRONZE)
    beam3(f(u-.1, y+h*.66, e), f(u-.6, y+h*.92, e+.1), .11, .11, BRONZE)


def niche(f, c, y):
    """a shell niche with its statue between red columns, under a broken gable"""
    rect(f, c-1.75, c+1.75, y, y+5.2, OCHRE, .05)
    rect(f, c-.8, c+.8, y+.9, y+2.9, DARKST, .08)
    for k in range(10):
        t0, t1 = math.pi*k/10, math.pi*(k+1)/10; p = lambda t, R: f(c-R*math.cos(t), y+2.9+R*math.sin(t), .09)
        quad(p(t0, .8), p(t1, .8), f(c, y+2.9, .09), f(c, y+2.9, .09), jit(CLAY if k % 2 else DARKST, .03), up(f))
        quad(p(t0, .8), p(t0, 1.0), p(t1, 1.0), p(t1, .8), jit(CLAY, .03), up(f))
    slab(f, c-.55, c+.55, y+.55, y+.95, 0, .6, CLAY); statue(f, c, y+.95, 2.2, .35)
    for s in (-1, 1):
        column(f, c+s*1.3, .3, y+.5, y+4.0, .17, RED, CLAY)
        slab(f, c+s*1.3-.32, c+s*1.3+.32, y, y+.5, 0, .55, CLAY)
    slab(f, c-1.75, c+1.75, y+4.0, y+4.45, 0, .55, CLAY)
    for s in (-1, 1): beam3(f(c+s*1.85, y+4.55, .35), f(c+s*.15, y+5.35, .35), .5, .22, CLAY)
    lathe(tuple(float(v) for v in f.p(c, .3)), [(.25, y+4.5), (.45, y+4.9), (.2, y+5.2), (.3, y+5.45), (0, y+5.8)], 8, CLAY)


def bay(f, c, y):
    """the glazed bay of the studio: three wide lights in green iron, on brackets"""
    a, b, E = c-3.0, c+3.0, 1.05
    slab(f, a-.2, b+.2, y-.3, y, 0, E+.25, DARKST)
    for u in (a+.15, c-1.0, c+1.0, b-.15):
        beam3(f(u, y-1.2, .15), f(u, y-.35, E), .28, .28, DARKST); slab(f, u-.16, u+.16, y-1.5, y-.3, 0, .3, DARKST)
    slab(f, a, b, y, y+1.05, E-.12, E, IRONG)
    for i in range(24): u = a+(i+.5)/4; slab(f, u-.05, u+.05, y+.12, y+.92, E, E+.05, (.28, .46, .39))
    slab(f, a, b, y+1.05, y+1.2, E-.15, E+.1, IRONG)
    for i in range(3):
        u0, u1 = a+2*i, a+2*i+2
        rect(f, u0+.1, u1-.1, y+1.2, y+3.7, SKY if i == 1 else (.36, .48, .55), E-.06)
        for s, u in ((1, u0+.1), (-1, u1-.1)):      # the rounded shoulders of each light
            quad(f(u, y+3.25, E-.03), f(u+s*.45, y+3.7, E-.03), f(u, y+3.7, E-.03), f(u, y+3.7, E-.03), IRONG, up(f))
    for i in range(4): u = a+2*i; slab(f, u-.1, u+.1, y+1.2, y+3.7, E-.1, E+.06, IRONG); column(f, u, E+.1, y+1.2, y+3.7, .07, IRONG, IRONG)
    slab(f, a-.1, b+.1, y+3.7, y+4.15, 0, E+.15, IRONG); slab(f, a-.25, b+.25, y+4.15, y+4.3, 0, E+.3, IRONG)
    for s in (a, b):      # its sides
        g = F(tuple(f.p(s, 0)), tuple(f.p(s, E)), [tuple(f.p(c, .1)), tuple(f.p(c, E-.1)), tuple(f.p(c+(.2 if s > c else -.2), E/2))])
        rect(g, 0, g.L, y, y+1.2, IRONG, 0); rect(g, 0, g.L, y+1.2, y+3.7, (.36, .48, .55), 0)


def mural(f, u0, u1, y0, y1, e):
    random.seed(7)
    n = int((u1-u0)/.3)
    for i in range(n):
        for j in range(int((y1-y0)/.3)):
            u, y = u0+(u1-u0)*i/n, y0+j*.3
            rect(f, u, u+(u1-u0)/n, y, y+.3, random.choice(((.55, .42, .30), (.50, .32, .26), (.62, .52, .38), (.33, .38, .42), (.58, .46, .36), (.46, .40, .28))), e)


def dormer(f, c, y):
    slab(f, c-1.15, c+1.15, y, y+2.4, -1.2, .05, CLAY)
    arch(f, c, y+.35, y+1.4, .45, FRAME, CLAY, .06)
    for s in (-1, 1): column(f, c+s*.95, .2, y, y+1.9, .12, CLAY, CLAY)
    slab(f, c-1.3, c+1.3, y+2.4, y+2.62, -1.2, .3, CLAY)
    for s in (-1, 1): beam3(f(c+s*1.2, y+2.7, .15), f(c, y+3.45, .15), .3, .2, CLAY)
    lathe(tuple(float(v) for v in f.p(c, .1)), [(.2, y+3.35), (.32, y+3.65), (.1, y+3.9), (0, y+4.3)], 8, SLATE)


def front(f):
    L = f.L; c = L/2; s0, s1 = 1.95, L-1.95
    # the ground floor: ceramics round three arches
    rect(f, 0, L, 0, 5.2, MARBLE)
    slab(f, 0, L, 0, .6, 0, .22, DARKST)
    for u in (s0, c, s1):
        rect(f, u-1.85, u+1.85, 2.9, 5.0, OCHRE, .04)
        if u == c: arch(f, u, .2, 3.1, 1.15, DARKST, CLAY, .06); rect(f, u-1.0, u+1.0, .2, 2.9, (.10, .08, .07), .1)
        else:
            arch(f, u, .6, 3.0, 1.2, DOORR, OCHRE, .06)
            if u == s0: rect(f, u-.6, u+.6, .2, 2.7, DOORR, .14); rect(f, u-.42, u+.42, .5, 2.4, GLASS, .18)
        lathe(tuple(float(v) for v in f.p(u, .25)), [(.1, 4.3), (.3, 4.55), (.24, 4.8), (0, 4.95)], 8, CLAY)
    for u in (.3, c-1.95, c+1.95, L-.3): slab(f, u-.28, u+.28, 0, 5.0, 0, .18, OCHRE); slab(f, u-.14, u+.14, 1.0, 4.2, .18, .22, MARBLE)
    slab(f, 0, L, 5.0, 5.25, 0, .35, CLAY); rect(f, 0, L, 5.25, 6.0, MARBLE, .07); cornice(f, 0, L, 6.0, .4, False)
    # first floor: rustication, three windows, the balcony in the middle
    blocks(f, 0, L, 6.6, 10.7)
    for u in (s0, c, s1):
        rect(f, u-.95, u+.95, 6.7, 10.3, CLAY, .11)
        window(f, u, 7.0 if u != c else 6.75, 1.45, 2.85 if u != c else 3.1, 0, .12)
        slab(f, u-1.15, u+1.15, 10.3, 10.5, 0, .4, CLAY)
    for u in (s0, s1): baluster(f, u-.95, u+.95, 6.0+.1, .45)
    slab(f, c-2.7, c+2.7, 6.35, 6.65, 0, 1.0, DARKST)
    for u in (c-2.45, c-1.2, c+1.2, c+2.45): beam3(f(u, 5.4, .1), f(u, 6.3, .85), .25, .25, DARKST)
    baluster(f, c-2.6, c+2.6, 6.65, .98)
    cornice(f, 0, L, 10.7, .35, False)
    # second floor: the niches and the glass bay
    rect(f, 0, L, 11.3, 16.6, BROWN, 0)
    for u in (s0, s1): niche(f, u, 11.3)
    bay(f, c, 11.9)
    for u in (.18, L-.18): slab(f, u-.16, u+.16, 6.6, 16.6, 0, .2, CLAY)
    # third floor: three arched windows among the paintings, a terrace over each niche
    mural(f, c-3.15, c+3.15, 16.2, H, .08)
    for m in (-1.45, 0, 1.45): arch(f, c+m, 15.9, 16.95, .42, FRAME, CLAY, .12)
    for u in (s0, s1):
        cornice(f, u-1.9, u+1.9, 16.5, .55, True); baluster(f, u-1.85, u+1.85, 17.12, .5)
        rect(f, u-1.85, u+1.85, 17.1, H, BROWN2, .02)
        for x in (u-1.75, u, u+1.75): lathe(tuple(float(v) for v in f.p(x, .42)), [(.14, 18.1), (.2, 18.35), (0, 18.6)], 8, CLAY)
    # the frieze of blue and green swags and the eaves
    rect(f, 0, L, H, 19.7, (.20, .30, .38), .08)
    for i in range(12):
        u = L*(i+.5)/12
        for k in range(5): t = k/4; slab(f, u-.45+t*.72, u-.27+t*.72, 19.35-math.sin(math.pi*t)*.35, 19.53-math.sin(math.pi*t)*.35, .08, .16, (.38, .50, .36))
        slab(f, u+.44, u+.56, H+.1, 19.65, .08, .2, CLAY)
    cornice(f, 0, L, 19.7, .6, True)
    # the mansard: slate at the ends with a dormer each, the skylight between them
    y = 20.3
    for u0, u1 in ((0, 3.9), (L-3.9, L)):
        quad(f(u0, y, 0), f(u1, y, 0), f(u1, y+3.0, -1.3), f(u0, y+3.0, -1.3), jit(SLATE, .02), up(f))
        quad(f(u0, y+3.0, -1.3), f(u1, y+3.0, -1.3), f(u1, y+3.0, -3.2), f(u0, y+3.0, -3.2), SLATE, (0, 1, 0))
        for u in (u0, u1): quad(f(u, y, 0), f(u, y+3.0, -1.3), f(u, y+3.0, -3.2), f(u, y, -3.2), SLATE, (f.d[0]*(1 if u == u1 else -1), 0, f.d[1]*(1 if u == u1 else -1)))
        dormer(f, (u0+u1)/2, y)
    quad(f(3.9, y, -.1), f(L-3.9, y, -.1), f(L-3.9, y+2.8, -2.9), f(3.9, y+2.8, -2.9), SKY, (f.o[0], 1, f.o[1]))
    for i in range(9):
        u = 3.9+(L-7.8)*i/8; beam3(f(u, y+.05, -.08), f(u, y+2.85, -2.88), .07, .07, (.62, .66, .68))
    for t in (0, .5, 1): beam3(f(3.9, y+.05+2.8*t, -.08-2.8*t), f(L-3.9, y+.05+2.8*t, -.08-2.8*t), .09, .09, (.62, .66, .68))


def maimano():
    a, b = OUT[4], OUT[5]
    front(F(a, b, OUT))
    for p, q in zip(OUT, OUT[1:]+OUT[:1]):
        if p == a and q == b: continue
        f = F(p, q, OUT)
        rect(f, 0, f.L, 0, 20.3, BACK)
        n = int(f.L/3.2)
        for i in range(n):
            for y in (2.0, 7.0, 11.8, 16.4): window(f, f.L*(i+.5)/n, y, 1.1, 2.2, 0, .02)
    roof([OUT], 20.3, (.33, .33, .35))


if __name__ == '__main__':
    maimano()
    save('maimano', views=[((390, -696, 14), (371, -677, 12)), ((397, -690, 26), (370, -677, 13)), ((379, -685, 5), (371, -677, 8))], centre=(366, -670))

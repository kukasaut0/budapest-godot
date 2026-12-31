"""Goldberger house, Arany János utca 32 (1909): see measures/goldberger.json. Extras: six giant piers with leaf capitals, the small pilasters of the triple bays,
panels and garlands, the fine glazing grids, the wooden door front, the set-back metal storey above the cornice. The lettering of the frieze is left out."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from facade import *
h = House('goldberger', 3253937); h.build(); f = h.front['0']; S = f.style; W, T, FR = S['wall'], S['trim'], S['frame']
px = lambda x: (x-57)*f.L/1375                              # pixel of the straightened photo -> metres
hy = lambda y: (1085-y)*f.L/1375
LIGHT, SHADE = mix(T, 1.05), mix(T, .84)
PIERS = [(px(a), px(b)) for a, b in ((57, 135), (375, 448), (550, 622), (878, 950), (1050, 1125), (1357, 1432))]
BAYS = [(a[1], b[0]) for a, b in zip(PIERS, PIERS[1:])]

for a, b in PIERS:      # giant piers from the pavement to the architrave
    f.bar(a, b, -1.5, 12.9, W, .3); f.bar(a-.02, b+.02, -1.5, .6, S['base'], .34, .3)
    a2, b2 = max(a-.07, 0), min(b+.07, f.L)
    f.bar(a2, b2, 12.78, 12.9, LIGHT, .42); f.bar(a, b, 12.9, 13.98, SHADE, .34)
    n = 4; st = (b-a)/n
    for i in range(n):      # palm leaves: a rib with side lobes that widen upwards
        m = a+(i+.5)*st; f.bar(m-.025, m+.025, 13.02, 13.9, LIGHT, .43, .34)
        for k in range(6):
            y = 13.05+k*.14; w = .07+.008*k
            for g in (-1, 1): f.bar(*sorted((m+g*.025, m+g*w)), y+(.02 if g > 0 else 0), y+.085+(.02 if g > 0 else 0), LIGHT, .40, .34)
    f.bar(a2, b2, 13.98, 14.08, LIGHT, .44); f.bar(a, b, 14.08, 14.15, T, .38)
    f.bar(a2, b2, 14.5, 14.62, T, .2)

def frame(u0, u1, y0, y1, t=.07, e=.05, col=LIGHT):      # a raised panel frame
    f.bar(u0, u1, y0, y0+t, col, e); f.bar(u0, u1, y1-t, y1, col, e)
    for x in (u0, u1-t): f.bar(x, x+t, y0+t, y1-t, col, e)

# small pilasters that part the triple bays
for a, b in ((176, 208), (306, 331), (674, 698), (806, 831), (1164, 1189), (1283, 1310)):
    u0, u1 = px(a)+.015, px(b)-.015; m = (u0+u1)/2
    f.bar(u0, u1, 4.78, 11.85, mix(W, 1.02), .17)
    f.bar(u0-.01, u1+.01, 11.85, 12.28, SHADE, .2); f.bar(u0-.04, u1+.04, 12.28, 12.36, LIGHT, .25)
    for k in (-1, 0, 1): f.bar(m+k*.11-.03, m+k*.11+.03, 11.9, 12.24, LIGHT, .25, .2)
    f.bar(u0-.05, u1+.05, 4.7, 4.8, LIGHT, .28); f.bar(u0, u1, 4.42, 4.7, SHADE, .24, .18)
    for k in (-1, 0, 1): f.bar(m+k*.11-.035, m+k*.11+.035, 4.46, 4.66, LIGHT, .28, .24)

for a, b in BAYS:
    f.bar(a, b, 12.38, 12.72, mix(W, 1.04), .14)            # lintel under the top windows
    f.bar(a, b, 4.3, 4.4, T, .16); f.bar(a, b, 4.4, 4.7, W, .09); f.bar(a, b, 4.7, 4.78, T, .18)
# rosettes of the ground-floor frieze
for x in (110, 162, 232, 281, 352, 475, 525, 647, 724, 781, 858, 976, 1026, 1150, 1217, 1284, 1338):
    u = px(x)
    for r, e in ((.12, .12), (.055, .15)):
        for j in range(8):
            t0, t1 = 2*math.pi*j/8, 2*math.pi*(j+1)/8; p = lambda t, z: f(u+r*math.cos(t), 4.55+r*math.sin(t), z)
            quad(f(u, 4.55, e), p(t0, e), p(t1, e), p(t1, e), T if r < .1 else LIGHT, (f.w.o[0], 0, f.w.o[1]))
            quad(p(t0, .09), p(t1, .09), p(t1, e), p(t0, e), SHADE, (f.d[0]*math.cos(t0+.39), math.sin(t0+.39), f.d[1]*math.cos(t0+.39)))

for x0, x1 in [(136, 175), (330, 373), (626, 672), (832, 877), (1127, 1167), (1311, 1352)]:
    u0, u1 = px(x0), px(x1); frame(u0, u1, 4.85, 6.55, .06, .035); frame(u0+.05, u1-.05, 9.85, 10.42)
for x0, x1 in ((205, 305), (698, 806), (1190, 1290), (450, 552), (951, 1053)):
    u0, u1 = px(x0), px(x1); frame(u0+.03, u1-.03, 4.87, 6.52, .08, .07)
    n = round((u1-u0)/.13)
    for i in range(n): x = u0+.14+(u1-u0-.28)*i/(n-1); f.bar(x-.022, x+.022, 4.99, 5.03, SHADE, .04); f.bar(x-.022, x+.022, 6.37, 6.41, SHADE, .04)
for x0, x1 in ((450, 500), (502, 552), (951, 1001), (1003, 1053)): frame(px(x0)+.07, px(x1)-.07, 9.82, 10.45)
for x in (256, 752, 1240):      # garland panels under the middle windows of the second floor
    u = px(x); frame(u-.82, u+.82, 10.56, 11.0, .06, .09); frame(u-.86, u+.86, 9.8, 10.44, .06, .05)
    for i in range(16):
        t = -1+(i+.5)/8; y = 10.83-.11*(1-t*t); r = .045+.035*(1-t*t); f.bar(u+t*.62-.04, u+t*.62+.04, y-r, y+r, LIGHT if i % 2 else T, .09+.02*(i % 2))
    for g in (-1, 1): f.bar(u+g*.67-.045, u+g*.67+.045, 10.66, 10.93, LIGHT, .1)

def upright(u, y0, y1, t=.022, e=-.12): f.bar(u-t, u+t, y0, y1, FR, e, -.18)
def level(u0, u1, y, t=.022, e=-.115): f.bar(u0, u1, y-t, y+t, FR, e, -.18)
for r in f.m['rows']:
    n = r['name']; w = r['w']; y0, y1 = r['sill'], r['top']
    for u in r['u']:
        a, b = u-w/2+.07, u+w/2-.07
        def split(k, lo, hi, t=.022):
            for i in range(1, k): upright(a+(b-a)*i/k, lo, hi, t)
        if n.startswith('top'): split(8 if w > 3 else 4, y0, y1, .028); level(a, b, y1-.05, .04)
        elif n.startswith('second'):
            k = 4 if w < 1 else 8; split(k, y0, y1, .018); level(a, b, y0+(y1-y0)*.4); level(a, b, y0+(y1-y0)*.73); level(a, b, y1-.05, .035)
            if w > 1: upright(u, y0, y1, .045, -.11)
        elif n.startswith('first'):
            split(4 if w < 1 else 8, 8.42, y1, .018); level(a, b, 8.4, .05, -.105); level(a, b, 9.05, .015); level(a, b, 7.95); level(a, b, 7.3); level(a, b, y1-.05, .035)
            if w > 1: upright(u, y0, 8.4, .045, -.11)
        elif n.startswith('ground wide'): split(6, y0, y1, .035); split(3, y0, y1, .06); level(a, b, 1.3, .04); level(a, b, 2.55, .04); level(a, b, 3.25, .06)
        elif n.startswith('ground single'): split(3, y0, y1, .035); level(a, b, 1.3, .04); level(a, b, 2.55, .04); level(a, b, 3.25, .06)
        elif n.startswith('ground hall'): split(2, y0, y1, .035); level(a, b, 1.3, .03); level(a, b, 2.3, .03); level(a, b, 3.2, .05)
        elif n.startswith('light'): split(4, y0, y1, .035)

# the wooden door front: board with the number plate, small lights over the leaves, the two posts
D = S['door']; u = px(752)
f.bar(u-.9, u+.9, 2.72, 3.18, mix(D, 1.15), .1); f.bar(u-.9, u+.9, 2.92, 2.95, mix(D, .8), .12, .1); f.bar(u-.11, u+.11, 2.82, 3.02, (.85, .85, .82), .15, .12)
for i in range(1, 6): x = u-.86+1.72*i/6; f.bar(x-.03, x+.03, 2.4, 2.72, D, -.08, -.18)
for g in (-1, 1):      # glass in the upper half of the two leaves
    a, b = sorted((u+g*.16, u+g*.7)); f.bar(a, b, 1.05, 2.05, GLASS, -.06, -.1); f.bar((a+b)/2-.02, (a+b)/2+.02, 1.05, 2.05, D, -.04, -.06)
for x0, x1 in ((676, 700), (804, 829)):
    a, b = px(x0), px(x1); f.bar(a, b, 0, 3.2, W, .2)
    for k in (.25, .5, .75): f.bar(a+(b-a)*k-.02, a+(b-a)*k+.02, 3.25, 4.3, LIGHT, .13)
    f.bar(a+.03, b-.03, 3.2, 4.3, SHADE, .09)

# the set-back metal storey above the cornice (partly hidden from the street; depth and height guessed)
METAL = (.62, .65, .67); a, b, H = px(405), px(1092), 17.2
f.bar(a, b, H, 19.4, METAL, -1.4, -3.4); f.bar(a-.08, b+.08, 19.4, 19.55, mix(METAL, .8), -1.32, -3.48)
for i in range(1, 18): x = a+(b-a)*i/18; f.bar(x-.025, x+.025, H, 19.4, mix(METAL, .82), -1.37, -1.4)
h.save()

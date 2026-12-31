"""The Pesti Vigadó's Danube front, measured on a photograph and faced with it (tools/hybrid/vigado_flat.py): an open arcade, five tall round-headed windows of the great hall between
columns, statues on the balcony, a carved frieze, the attic with its rosettes, and two gabled end bays between slim turrets.
x z as in the city, h from the ground; the rest of the house is the mapped block."""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from stone import TAU, jit, quad, P, save, Wall, lathe
import sheets

random.seed(9)
STONE, SHADE, WHITE, ROOF = (.62, .59, .51), (.50, .47, .41), (.78, .76, .70), (.40, .44, .46)
PALE = (.67, .65, .58)
GLASS, FRAME, DOOR = (.05, .115, .125), (.36, .13, .11), (.20, .11, .07)
A, B = np.array((-417.8, 206.8)), np.array((-445.7, 155.4))
d = (B-A)/np.linalg.norm(B-A); o = np.array((d[1], -d[0]))
w = Wall(A, B, o); L = w.L; C = L/2; BAY = 4.68; T0, T1 = 14.65, 28.7; EC = 21.66; O = (o[0], 0, o[1])
F = .55      # the face of the front, out of the mapped wall


def pt(u, h, e=0.0): return w(u, h, F+e)
def at(u, e=0.0): p = pt(u, 0, e); return (p[0], p[2])
def slab(u0, u1, h0, h1, col, e): Wall(at(u0), at(u1), o).slab(0, u1-u0, h0, h1, col, e)
def rect(u0, u1, h0, h1, col, e=0.0): w.rect(u0, u1, h0, h1, col, F+e)
def face(a, b, c, col): quad(a, b, c, c, col, O)


def arch(u, sill, spring, r, col, e, seg=14):
    """a round-headed panel"""
    rect(u-r, u+r, sill, spring, col, e)
    for i in range(seg):
        a, b = math.pi*i/seg, math.pi*(i+1)/seg
        face(pt(u, spring, e), pt(u+r*math.cos(a), spring+r*math.sin(a), e), pt(u+r*math.cos(b), spring+r*math.sin(b), e), col)


def ring(u, h, r0, r1, col, e, a0=0.0, a1=TAU, seg=16):
    for i in range(seg):
        a, b = a0+(a1-a0)*i/seg, a0+(a1-a0)*(i+1)/seg
        q = lambda r, t: pt(u+r*math.cos(t), h+r*math.sin(t), e)
        quad(q(r0, a), q(r1, a), q(r1, b), q(r0, b), col, O)


def voussoirs(u, spring, r, th, e, col=WHITE):
    """an arch of stones standing out, with its underside"""
    ring(u, spring, r, r+th, col, e, 0, math.pi, 14)
    for i in range(14):
        a, b = math.pi*i/14, math.pi*(i+1)/14
        for rr, s in ((r, -1), (r+th, 1)):
            m = (a+b)/2; out = (s*d[0]*math.cos(m), s*math.sin(m), s*d[1]*math.cos(m))
            quad(pt(u+rr*math.cos(a), spring+rr*math.sin(a)), pt(u+rr*math.cos(b), spring+rr*math.sin(b)), pt(u+rr*math.cos(b), spring+rr*math.sin(b), e), pt(u+rr*math.cos(a), spring+rr*math.sin(a), e), SHADE, out)


def glazed(u, sill, spring, r, bars=3):
    """the great windows: dark glass, red-brown bars and a rose of rings in the head"""
    arch(u, sill, spring, r, GLASS, .03)
    for k in range(1, bars+1): x = u-r+2*r*k/(bars+1); rect(x-.055, x+.055, sill, spring, FRAME, .07)
    h = sill+1.5
    while h < spring-.6: rect(u-r, u+r, h-.045, h+.045, FRAME, .07); h += 1.55
    rect(u-r, u+r, spring-.1, spring+.1, FRAME, .08)
    ring(u, spring, r-.12, r, FRAME, .08, 0, math.pi)
    ring(u, spring+r*.48, r*.3, r*.3+.1, FRAME, .09)
    for k in range(6): t = TAU*k/6; ring(u+r*.3*math.cos(t), spring+r*.48+r*.3*math.sin(t), r*.12, r*.12+.08, FRAME, .1, seg=8)
    for s in (-1, 1): ring(u+s*r*.55, spring+r*.18, r*.16, r*.16+.09, FRAME, .09, seg=10)


def column(u, h0, h1, r, e, col=WHITE, n=10):
    p = at(u, e)
    lathe(p, [(r*1.6, h0), (r*1.6, h0+.25), (r*1.05, h0+.5), (r*.9, h1-.6), (r*1.1, h1-.5), (r*1.55, h1-.1), (r*1.55, h1)], n, col)


def statue(u, h, e, s=1.0, col=WHITE):
    lathe(at(u, e), [(.34*s, h), (.3*s, h+.35*s), (.2*s, h+1.0*s), (.27*s, h+1.5*s), (.3*s, h+1.75*s), (.1*s, h+1.95*s), (.17*s, h+2.1*s), (.17*s, h+2.28*s), (0, h+2.42*s)], 8, col)


def panel(u, h, half, col=WHITE):
    """a square carved field: frame, sunk ground, boss"""
    slab(u-half, u+half, h-half, h+half, col, .1)
    rect(u-half*.76, u+half*.76, h-half*.76, h+half*.76, SHADE, .12)
    ring(u, h, 0, half*.55, col, .16, seg=10); ring(u, h, half*.14, half*.3, SHADE, .18, seg=8)


def rosette(u, h, r):
    ring(u, h, r, r*1.3, WHITE, .12); ring(u, h, 0, r, SHADE, .06)
    for k in range(4): t = TAU*k/4; ring(u+r*.42*math.cos(t), h+r*.42*math.sin(t), 0, r*.4, GLASS, .09, seg=10); ring(u+r*.42*math.cos(t), h+r*.42*math.sin(t), r*.4, r*.55, WHITE, .1, seg=10)
    ring(u, h, 0, r*.2, WHITE, .13, seg=8)


def balusters(u0, u1, h, e, hh=1.0):
    n = max(int((u1-u0)/.42), 1)
    for i in range(n):
        u = u0+(u1-u0)*(i+.5)/n; lathe(at(u, e), [(.1, h), (.15, h+hh*.3), (.07, h+hh*.75), (.1, h+hh)], 6, WHITE)
    Wall(at(u0, e-.14), at(u1, e-.14), o).slab(0, u1-u0, h+hh, h+hh+.18, WHITE, .3)


def turret(u, h0, h1, r, e=.15):
    """a slim white shaft with rings and a crenellated crown"""
    p = at(u, e)
    lathe(p, [(r*.5, h0-1.3), (r*1.35, h0), (r*1.35, h0+.4), (r, h0+.6), (r, 7.6), (r*1.3, 7.8), (r*1.3, 8.6), (r, 8.8), (r, 20.3), (r*1.3, 20.5), (r*1.3, 21.0), (r, 21.2), (r, 23.4), (r*1.3, 23.6), (r*1.3, 24.1), (r, 24.3), (r, h1-1.2), (r*1.45, h1-.6), (r*1.45, h1), (r*.9, h1), (r*.9, h1+.35), (0, h1+.55)], 10, PALE)
    for k in range(8):
        t = TAU*k/8; q = (p[0]+math.cos(t)*r*1.32, p[1]+math.sin(t)*r*1.32)
        lathe(q, [(.13, h1), (.13, h1+.55), (0, h1+.75)], 4, PALE)


# the wall: the photograph, its doors and windows sunk in
f = sheets.wall((B+o*F)[[0, 1]], (A+o*F)[[0, 1]])      # from the left end as seen from the square
W = sheets.wall((B+o*F)[[0, 1]], (A+o*F)[[0, 1]])
def facing(u0, u1, h0, h1, holes=(), e=0.): sheets.pane('front', f, u0, u1, h0, h1, u0, u1, h0, h1, e, holes)
def sp(u, h, e=0.): p = f(u, h, e); return (p[0], p[1], p[2])
mid = [(C+i*BAY, 3.3, (.02, 4.4, 6.05), 1.1) for i in range(-2, 3)]+[(C+i*BAY, 3.4, (8.7, 16.6, 18.35), .4) for i in range(-2, 3)]
facing(C-T0, C+T0, -1.0, 28.0, mid)
for c in (C-EC, C+EC):
    facing(c-7.1, c+7.1, -1.0, 24.8, [(c, 3.6, (.02, 5.0, 6.9), 1.1), (c, 3.5, (11.4, 17.4, 19.1), .4)])
    sheets.poly('front', f, [(c-6.7, 24.8), (c+6.7, 24.8), (c, 29.6)], lambda u, h: (u, h))
for u, s in ((0, -1), (L, 1)): quad(w(u, -1, 0), w(u, -1, F), w(u, 25, F), w(u, 25, 0), STONE, (s*d[0], 0, s*d[1]))


def U(u): return L-u      # this file's older helpers count from the right-hand end


def ledge(u0, u1, h0, h1, e):
    """a ledge standing out that shows the photograph on its face"""
    facing(u0, u1, h0, h1, (), e)
    quad(sp(u0, h1), sp(u1, h1), sp(u1, h1, e), sp(u0, h1, e), STONE, (0, 1, 0)); quad(sp(u0, h0), sp(u1, h0), sp(u1, h0, e), sp(u0, h0, e), SHADE, (0, -1, 0))
    for u, s in ((u0, -1), (u1, 1)): quad(sp(u, h0), sp(u, h0, e), sp(u, h1, e), sp(u, h1), STONE, (-s*d[0], 0, -s*d[1]))


ledge(C-2.5*BAY-.3, C+2.5*BAY+.3, 7.7, 8.65, .9)
ledge(C-T0, C+T0, 23.4, 24.0, .45); ledge(C-T0, C+T0, 27.6, 28.1, .5)
for i in range(6):
    u = U(C+(i-2.5)*BAY)
    column(u, 1.0, 7.7, .24, .35, STONE); statue(u, 8.65, .6, 1.15)
    column(u, 8.65, 16.3, .2, .25, STONE)
for c in (C-EC, C+EC):
    ledge(c-5.3, c+5.3, 7.7, 8.65, 1.2)
    for s in (-1, 1):
        u = U(c+s*3.35)
        slab(u-.45, u+.45, 20.3, 24.8, STONE, .25); slab(u-.6, u+.6, 24.8, 25.6, WHITE, .5); statue(u, 25.6, .45, 1.2)
        column(U(c+s*2.6), 8.65, 17.2, .2, .35, STONE)
        a, b = (c+s*6.9, 24.8), (c, 29.8)
        quad(sp(a[0], a[1], .35), sp(b[0], b[1], .35), sp(b[0], b[1]-.4, .35), sp(a[0]-s*.5, a[1], .35), WHITE, O)
        quad(sp(a[0], a[1], .35), sp(b[0], b[1], .35), sp(b[0], b[1], -.9), sp(a[0], a[1], -.9), ROOF, (-s*d[0]*.7, .7, -s*d[1]*.7))
    quad(sp(c-6.7, 24.8, -.9), sp(c+6.7, 24.8, -.9), sp(c, 29.6, -.9), sp(c, 29.6, -.9), STONE, (-o[0], 0, -o[1]))
    lathe(at(U(c), 0), [(.55, 29.6), (.7, 30.2), (.3, 30.5), (.55, 31.0), (0, 31.6)], 8, WHITE)
for u in (C-T0, C+T0): turret(U(u), -1.0+1.3, 27.6, .8, .45)
for u in (C-T1, C+T1): turret(U(u), -1.0+1.3, 27.6, .65, .35)
# the low metal roof behind the attic
def rp(u, h, e): return sp(u, h, e)
quad(rp(C-T0, 28.0, -.1), rp(C+T0, 28.0, -.1), rp(C+T0-1.5, 29.8, -4.0), rp(C-T0+1.5, 29.8, -4.0), ROOF, (o[0], 1, o[1]))
for u in (C-6.5, C+6.5): lathe((rp(u, 0, -4.0)[0], rp(u, 0, -4.0)[2]), [(.12, 29.7), (.04, 31.0), (0, 31.6)], 6, ROOF)

sheets.save_panels('vigado')
eye = (A+B)/2+o*62; to = (A+B)/2
save('vigado_base', [((*eye, 14), (*to, 15)), ((*(A+o*30-d*8), 22), (*to, 15))], tuple(to))

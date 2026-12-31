"""The Gellért Hotel and Baths (Sterk, Hegedűs, Sebestyén, 1918): blender -b --factory-startup -P tools/blender/gellertbath.py [-- preview_folder]
writes gellertbath_base.npz and the list of photographed panels; tools/hybrid/gellertbath_model.py joins them. Heights are the city's own. The river front and the baths' gate were
measured on photographs with solved cameras (tools/hybrid/gellertbath_flat.py) and joined by one from the bridge: the domed gate is the mapped 21.7 m front in the middle of the
north side, the round part of the outline beside it only a terrace. The west and south sides, seen on no photograph, repeat a bay of the river wing."""
import json, math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from termini import *
from termini import lathe, box
from sheets import wall, pane, poly, opening, save_panels
import museum, house, baths_letters

ASH, ASH2, DARK, PLASTER, SOOT = (.56, .53, .46), (.47, .44, .38), (.075, .07, .06), (.66, .635, .565), (.36, .335, .29)
VERD, VERD2, BROWN, BROWN2, RED, RED2, IRON = (.33, .49, .42), (.27, .41, .35), (.17, .125, .11), (.14, .10, .09), (.36, .17, .12), (.31, .145, .105), (.10, .105, .10)
GLASS = (.10, .115, .14); museum.WHITE = (.55, .52, .45); Y, G = 7.9, 12.5; TILES = (1, 0, 1)
PLAN = json.loads((Path(__file__).parent/'baths_parts.json').read_text())['gellert']['p'][0]
A_, B_ = A((-207.95, 1472.71)), A((-229.47, 1475.35)); S_, N_ = A((-163.23, 1533.67)), A((-165.73, 1512.78))


def W(p, q, y=0.):
    """a wall whose heights count from y"""
    f = wall(p, q); g = type('Raised', (type(f),), {'__call__': lambda s, u, h, e=0.: (lambda r: (float(r[0]), float(h+y), float(r[1])))(s.p(u, e))}); f.__class__ = g; f.y = y; return f
def low(f): g = wall(f.a, f.a+f.d); g.L = f.L; return g      # the same wall with the city's heights
def sl(f, u0, u1, h0, h1, e0, e1, col): slab(low(f), min(u0, u1), max(u0, u1), h0+f.y, h1+f.y, min(e0, e1), max(e0, e1), col)
def den(f, u0, u1, h, out, col): dentils(low(f), min(u0, u1), max(u0, u1), h+f.y, out, col)
def fig(f, u, h, size, e, lean=0.): figure(low(f), u, h+f.y, size, e, lean)
def turned(f, u, e, prof, col, n=16): q = f.p(u, e); lathe((float(q[0]), float(q[1])), [(r, h+f.y) for r, h in prof], n, col)


def pillar(f, u, e, h0, h1, r, col=ASH):
    """a smooth column with a ringed foot and a leafy head"""
    turned(f, u, e, [(r*1.35, h0), (r*1.4, h0+.5), (r*1.12, h0+.7), (r*1.25, h0+1.1), (r*1.05, h0+1.3), (r*1.1, h0+2.4), (r, h0+2.5), (r*.96, h1-1.9), (r*1.15, h1-1.8), (r*.95, h1-1.65), (r*1.05, h1-1.0), (r*1.5, h1-.3)], col, 18)
    q = f.p(u, e); box(q, f.d, h1-.3+f.y, h1+f.y, r*3, r*3, col)
    for row in (0, 1):
        for k in range(8):
            t = TAU*(k+.5*row)/8; o = A((math.cos(t), math.sin(t))); s = A((-o[1], o[0])); p = lambda a, b, h: (float(q[0]+o[0]*r*a+s[0]*r*b), float(h+f.y), float(q[1]+o[1]*r*a+s[1]*r*b)); y = h1-1.6+row*.55
            quad(p(1.0, -.33, y), p(1.0, .33, y), p(1.45, .18, y+.6), p(1.45, -.18, y+.6), jit(ASH2, .03), (o[0], 0, o[1]))


def bowl(f, u, h, r=1.2, out=.85, rail=True, col=ASH):
    """a half round balcony on its moulded foot"""
    P_ = [(math.cos(t), math.sin(t)) for t in np.linspace(0, math.pi, 9)]
    for (a, b), (c, d) in zip(P_, P_[1:]):
        n = f.d*(a+c)+f.o*(b+d)
        for (k0, h0), (k1, h1) in zip([(.25, -.95), (.75, -.6), (1, -.22), (1, 0)], [(.75, -.6), (1, -.22), (1, 0), (1, 0)]):
            quad(f(u+a*r*k0, h+h0, b*out*k0), f(u+c*r*k0, h+h0, d*out*k0), f(u+c*r*k1, h+h1, d*out*k1), f(u+a*r*k1, h+h1, b*out*k1), jit(col, .03), (n[0], -.3, n[1]))
        quad(f(u, h, 0), f(u+a*r, h, b*out), f(u+c*r, h, d*out), f(u, h, 0), ASH2, (0, 1, 0))
        if rail:
            for y in (.12, .5, 1.0): beam3(f(u+a*r, h+y, b*out), f(u+c*r, h+y, d*out), .05, .05, IRON)
            for k in range(3): v, w = a+(c-a)*k/3, b+(d-b)*k/3; beam3(f(u+v*r, h, w*out), f(u+v*r, h+1, w*out), .035, .035, IRON)


LOG = [(-31.65, 3.1, (14.4, 17.9), 1.1), (-26.95, 3.1, (14.4, 17.9), 1.1), (-22.4, 3.1, (14.4, 17.9), 1.1)]; ARCH = [(s, 2.5, (6.0, 8.25, 9.55), .35) for s in (-38.75, -33.85, -28.95, -24.05, -19.1)]
PIL = (-36.6, -31.6, -26.7, -21.9, -16.9); BOWL = (-39.9, -35.9, -17.1)


def bays(f, u0, u1, s0, s1, low=True, ground=0.):
    """a stretch of the river wing's drawing, s0..s1, laid on the wall from u0 to u1; with its balconies, pillars and window depths"""
    k = (u1-u0)/(s1-s0); at = lambda s: u0+(s-s0)*k; ins = lambda s, m=.6: min(s0, s1)+m < s < max(s0, s1)-m
    pane('wing', f, u0, u1, 5.9 if low else 11.2, 24.6, s0, s1, 5.9 if low else 11.2, 24.6, 0, LOG+(ARCH if low else []))
    sl(f, u0, u1, 21.75, 22.1, 0, .35, ASH2); sl(f, u0, u1, 24.45, 24.75, -.5, .4, ASH)
    for s in BOWL:
        if ins(s, 1.):
            for h in (17.3, 13.7): bowl(f, at(s), h, 1.2)
    if low: foot(f, u0, u1, [at(s) for s in PIL if ins(s, .3)], [at(q[0]) for q in ARCH if ins(q[0], 1.2)], ground)


def foot(f, u0, u1, pil, arch, ground=0.):
    """the ground storey under the photograph: dark stone, openings between the pillars, the shrubs on their tops"""
    a, b = min(u0, u1), max(u0, u1); rect_(f, a, b, -4, 5.9, SOOT); sl(f, a, b, 5.65, 5.95, 0, .3, ASH2); sl(f, a, b, -4, ground+.9, 0, .25, ASH2)
    for u in arch: rect_(f, u-1.3, u+1.3, max(ground+1.0, 1.0), 4.6, GLASS, .04); [sl(f, u+t-.07, u+t+.07, max(ground+1.0, 1.0), 4.6, 0, .14, PLASTER) for t in (-1.3, -.45, .45, 1.3)]; sl(f, u-1.5, u+1.5, 4.6, 4.95, 0, .3, ASH2)
    for u in pil:
        sl(f, u-.5, u+.5, -4, 11.9, 0, .4, ASH2); sl(f, u-.62, u+.62, 4.6, 5.0, 0, .55, ASH); turned(f, u, .1, [(.5, 11.9), (.85, 12.15), (.85, 12.5), (.6, 12.7)], ASH, 12); turned(f, u, .1, [(.42, 12.7), (.3, 13.4), (.05, 14.2)], (.10, .17, .08), 8)


def rect_(f, a, b, h0, h1, col, e=0.): rect(f, a, b, h0, h1, col, e)


def plain_side(p, q, y=Y, ground=0.):
    f = W(p, q, y); L = f.L
    if L < 3.2: rect_(f, 0, L, -4, 5.9, SOOT); rect_(f, 0, L, 5.9, 24.6, PLASTER); sl(f, 0, L, 21.75, 22.1, 0, .35, ASH2); return
    n = max(round(L/4.5), 1); w = L/n
    for i in range(n):
        pane('wing', f, i*w, (i+1)*w, 11.2, 24.6, -38.9, -34.75, 11.2, 24.6); pane('wing', f, i*w, (i+1)*w, 5.9, 11.2, -36.2, -31.9, 5.9, 11.2, 0, ARCH); c = i*w+w*(3.0/4.15)
        if w > 3: bowl(f, c, 17.3, min(1.2, w*.27)); bowl(f, c, 13.7, min(1.2, w*.27))
    foot(f, 0, L, [], [i*w+w*.55 for i in range(n)], ground); sl(f, 0, L, 21.75, 22.1, 0, .35, ASH2); sl(f, 0, L, 24.45, 24.75, -.5, .4, ASH)


def river():
    f = W(S_, N_, Y); M = f.L/2; f.a = f.a+f.d*M; T = 10.5
    ring_ = [(-T, 21.3), (T, 21.3), (T, 26.2), (6.9, 26.2)]
    for c, r, h in ((5.0, 1.75, .45), (.0, 2.75, .75), (-5.0, 1.75, .45)): ring_ += [(c+r*math.cos(t), 26.15+h*math.sin(t)) for t in np.linspace(.05, math.pi-.05, 11)]
    poly('mid', f, ring_+[(-6.9, 26.2), (-T, 26.2)], lambda u, h: (u, h), 0, [(opening(s, w, h), .35, True) for s, w, h in ((-4.6, 1.6, (22.8, 23.6, 24.2)), (.1, 2.3, (22.8, 23.6, 24.4)), (4.8, 1.6, (22.8, 23.6, 24.2)))])
    top = ring_[3:]+[(-6.9, 26.2)]
    for a, b in zip(top, top[1:]): beam3(f(a[0], a[1]+.05, -.1), f(b[0], b[1]+.05, -.1), .9, .28, ASH)
    pane('mid', f, -T, -7.0, 9.9, 21.3, -T+.1, -7.0, 9.9, 21.3); pane('mid', f, 6.8, T, 9.9, 21.3, 6.8, T-.1, 9.9, 21.3); pane('mid', f, -7.0, 6.8, 9.7, 11.0, -7.0, 6.8, 9.7, 11.0, .25)
    pane('mid', f, -7.0, 6.8, 11.0, 21.3, -7.0, 6.8, 11.0, 21.3, -1.3); sl(f, -7, 6.8, 9.7, 11.0, -1.3, .24, ASH)
    for u, s in ((-7.0, 1), (6.8, -1)): quad(f(u, 11, -1.3), f(u, 11, 0), f(u, 21.3, 0), f(u, 21.3, -1.3), ASH, (s*f.d[0], 0, s*f.d[1]))
    quad(f(-7, 21.3, -1.3), f(6.8, 21.3, -1.3), f(6.8, 21.3, 0), f(-7, 21.3, 0), ASH2, (0, -1, 0))
    for u in (-6.45, -2.75, 2.75, 6.35): pillar(f, u, -.45, 11.2, 21.3, .62)
    for u, w in ((-4.6, .95), (.6, 1.4), (4.8, .95)): bowl(f, u, 17.7, w, .7); bowl(f, u, 14.6, w, .6, False)
    for k in range(17): t = -6.4+k*.8; [beam3(f(t-.35*math.cos(a), 11.0+.0+.6-.5*math.sin(a), .3), f(t-.35*math.cos(b), 11.6-.5*math.sin(b), .3), .1, .1, ASH) for a, b in zip(np.linspace(0, math.pi, 6), np.linspace(0, math.pi, 6)[1:])]
    den(f, -T-.1, T+.1, 21.9, .65, ASH); den(f, -T-.15, -6.9, 25.6, .7, ASH); den(f, 6.9, T+.15, 25.6, .7, ASH)
    for s in (-1, 1):      # figures over the corners, and on the two great pedestals
        sl(f, s*7.6, s*9.9, 26.3, 27.0, -2.2, .1, ASH); m = s*8.75
        for d, e, h in ((-.7, -.4, 2.5), (.7, -.4, 2.5), (0, -1.0, 3.0), (-.8, -1.6, 2.2), (.8, -1.6, 2.2)): turned(f, m+d, e, [(.62, 27.0), (.55, 27+h*.55), (.42, 27+h*.8), (.0, 27+h)], ASH, 9)
        a, b = sorted((s*7.1, s*11.0)); sl(f, a, b, -4, 9.3, -.1, 1.5, ASH2); sl(f, a-.3, b+.3, -4, 2.6, -.1, 1.9, ASH); sl(f, a-.15, b+.15, 2.6, 3.1, -.1, 1.7, ASH); den(f, a-.1, b+.1, 9.1, 2.0, ASH)
        for i in range(6): fig(f, a+.5+i*(b-a-1)/5, 9.9, 2.9 if i % 2 else 2.6, .75+.35*(i % 2), .4*(-1)**i)
        for e0, u in ((-5, s*T),): g = W(f.p(u, e0), f.p(u, 0), Y) if s < 0 else W(f.p(u, 0), f.p(u, e0), Y); rect_(g, 0, g.L, -4, 26.2, TILES); den(g, 0, g.L, 21.9, .5, ASH); den(g, 0, g.L, 25.6, .6, ASH)
    # the ground storey between the pedestals
    rect_(f, -7.2, 7.2, -4, 9.7, ASH2); den(f, -7.1, 7.1, 9.0, .5, ASH); sl(f, -7.1, 7.1, 4.7, 5.0, 0, .3, ASH)
    for u, w in ((-5.0, 2.5), (0, 3.7), (5.0, 2.5)):
        pane('mid', f, u-w/2, u+w/2, 5.2, 9.0, 4.05, 6.65, 5.35, 9.1, .06); rect_(f, u-w*.4, u+w*.4, 0, 3.6, DARK, .05)
        for t in (-1, 0, 1): sl(f, u+t*w*.4-.08, u+t*w*.4+.08, 0, 3.6, 0, .16, (.22, .12, .07))
        sl(f, u-w*.5, u+w*.5, 3.6, 3.9, 0, .5, ASH)
    baths_letters.text(f, 'GELLÉRT', Y+27.0, -1.0); sl(f, -T, T, 20, 26.15, -15, -.5, ASH2)
    # the steep roof and its lantern
    c, d, o = f.p(0, -9.2), f.d, f.o; at = lambda u, h, e: (float(c[0]+d[0]*u+o[0]*e), float(Y+h), float(c[1]+d[1]*u+o[1]*e))
    prof = [(8.0, 6.6, 26.2), (7.6, 6.2, 27.2), (5.0, 4.4, 31.6), (2.9, 2.9, 36.9)]
    for (a, b, h), (a1, b1, h1) in zip(prof, prof[1:]):
        n = max(round((h1-h)/.4), 1)
        for i in range(n):
            p, q = i/n, (i+1)/n; x0, z0, x1, z1 = a+(a1-a)*p, b+(b1-b)*p, a+(a1-a)*q, b+(b1-b)*q; y0, y1 = h+(h1-h)*p, h+(h1-h)*q; k = RED if i % 2 else RED2
            for s in (-1, 1):
                quad(at(-x0, y0, s*z0), at(x0, y0, s*z0), at(x1, y1, s*z1), at(-x1, y1, s*z1), jit(k, .03), (s*o[0], .4, s*o[1])); quad(at(s*x0, y0, -z0), at(s*x0, y0, z0), at(s*x1, y1, z1), at(s*x1, y1, -z1), jit(k, .03), (s*d[0], .4, s*d[1]))
    for h0, h1, r, col in ((36.7, 38.3, 5.9, VERD), (38.3, 38.6, 6.3, VERD2), (38.6, 40.7, 3.6, DARK), (40.7, 41.2, 6.1, VERD), (41.2, 41.5, 6.4, VERD2), (41.5, 42.1, 5.7, VERD), (42.1, 42.6, 4.9, VERD), (42.6, 42.9, 3.6, VERD)): box(c, d, Y+h0, Y+h1, r, r, col)
    for i in range(6):
        t = -2.7+5.4*i/5
        for s in (-1, 1): box(A(at(t, 0, s*2.7))[[0, 2]], d, Y+38.6, Y+40.8, .42, .42, VERD); box(A(at(s*2.7, 0, t))[[0, 2]], d, Y+38.6, Y+40.8, .42, .42, VERD)
    # the wings on both sides
    for s in (-1, 1):
        E = -4.2; g = W(f.p(-60, E), f.p(60, E), Y); g.a = g.a+g.d*60; far = 42.3
        bays(g, s*14.65, s*10.4, -19.6, -15.3); bays(g, s*far, s*14.65, -39.4 if s < 0 else -37.6, -14.8)


def corner(c):
    """a round corner tower with a bell of green copper"""
    c = A(c); r, n = 5.45, 16
    for k in range(n):
        t0, t1 = TAU*k/n, TAU*(k+1)/n; p, q = [c+r*A((math.cos(t), math.sin(t))) for t in (t0, t1)]; f = W(q, p, Y)
        if f.o@(p-c) < 0: f = W(p, q, Y)
        s = (-37.05, -34.85) if k % 2 else (-38.6, -37.4); pane('wing', f, 0, f.L, 11.2, 21.7, *s, 11.2, 21.7); rect_(f, 0, f.L, -4, 11.2, ASH2 if k % 2 else ASH); pane('wing', f, 0, f.L, 21.9, 25.5, *s, 17.4, 21.0)
        if k % 2:
            for h in (17.3, 13.7, 22.0): bowl(f, f.L/2, h, 1.05, .6)
            rect_(f, .35, f.L-.35, 6, 9.4, GLASS, .05); rect_(f, .35, f.L-.35, 1, 4.4, GLASS, .05); sl(f, 0, f.L, 9.5, 9.8, 0, .25, ASH)
    q = (float(c[0]), float(c[1]))
    for h, out in ((5.0, .3), (11.0, .45), (21.6, .5), (25.4, .45)): lathe(q, [(r, Y+h-.3), (r+out, Y+h), (r+out, Y+h+.3), (r, Y+h+.35)], 32, ASH)
    bell = [(5.55, 25.7), (5.1, 25.95), (4.75, 26.8), (4.2, 28.3), (3.6, 29.6), (3.1, 30.5), (3.35, 30.6), (3.35, 30.85), (2.75, 30.95), (2.5, 31.6), (1.75, 32.2), (.8, 32.5), (.0, 32.6)]; lathe(q, [(a, Y+b) for a, b in bell], 32, VERD)
    for k in range(28):
        t = TAU*k/28; o = (math.cos(t), math.sin(t))
        for (a, b), (a1, b1) in zip(bell[1:6], bell[2:6]): beam3((q[0]+o[0]*(a+.03), Y+b, q[1]+o[1]*(a+.03)), (q[0]+o[0]*(a1+.03), Y+b1, q[1]+o[1]*(a1+.03)), .1, .1, VERD2)


def ribbed(q, r, h, y, col=(.42, .385, .31), n=28, tip=True):
    """a dome of grey stone with ribs"""
    pr = [(r*math.cos(t)**.9, y+h*math.sin(t)) for t in np.linspace(0, math.pi/2*.97, 12)]; lathe(q, [(r*1.04, y-.35), (r*1.07, y-.1), (r*1.0, y)]+pr+([(r*.16, y+h), (0, y+h*1.07)] if tip else [(0, y+h)]), 36, col)
    for k in range(n):
        t = TAU*k/n; o = (math.cos(t), math.sin(t))
        for (a, b), (a1, b1) in zip(pr[:8], pr[1:9]): beam3((q[0]+o[0]*(a+.02), b, q[1]+o[1]*(a+.02)), (q[0]+o[0]*(a1+.02), b1, q[1]+o[1]*(a1+.02)), r*.045, r*.05, tuple(v*.86 for v in col))


def gate():
    f = W(A_, B_, G); f.a = f.a+f.d*f.L/2; T, I = 10.85, 5.5; DOMEC = (.42, .385, .31)
    # both side towers: the right half of the drawing, clear of the lamp post and the terrace, also mirrored on the left
    for s in (-1, 1):
        a, b = s*I, s*T; up_ = lambda u, h: (abs(u), h)
        rg = [(I, 5.0), (T, 5.0), (T, 24.6)]+[(8.17+1.75*math.cos(t), 24.6+1.35*math.sin(t)) for t in np.linspace(0, math.pi, 11)]+[(I, 24.6)]
        poly('gate', f, [(s*u, h) for u, h in (rg if s > 0 else rg[::-1])], up_, 0, [([(s*u, h) for u, h in opening(8.1, 1.3, (16.6, 18.6))], .3, True)]); rustic_(f, a, b, -4, 5.0)
        bowl(f, s*8.2, 16.4, 1.15, .8); bowl(f, s*8.2, 13.0, 1.15, .8, False); sl(f, s*6.4, s*10.0, 8.55, 8.9, 0, 1.2, ASH); sl(f, s*6.5, s*9.9, 8.9, 9.8, .95, 1.15, ASH); sl(f, s*7.2, s*9.2, 7.9, 8.55, 0, .8, ASH2)
        arc_ = [(s*(8.17+1.85*math.cos(t)), 24.75+1.4*math.sin(t)) for t in np.linspace(0, math.pi, 13)]; arc_ = [(s*(T+.3), 24.75)]+arc_+[(s*(I-.1), 24.75)]
        for p, q in zip(arc_, arc_[1:]): beam3(f(*p, .1), f(*q, .1), 1.0, .32, ASH)
        sl(f, s*(I-.1), s*(T+.35), 20.95, 21.35, 0, .4, (.70, .67, .60))
        g = W(f.p(s*T, -17), f.p(s*T, 0), G) if s < 0 else W(f.p(s*T, 0), f.p(s*T, -17), G); w = 5.4; g0, g1 = (g.L-w, g.L) if s < 0 else (0, w)      # the outer sides
        rect_(g, 0, g.L, 5, 21, TILES); rustic_(g, 0, g.L, -4, 5.0); sl(g, 0, g.L, 20.95, 21.35, 0, .4, (.70, .67, .60)); pane('gate', g, g0, g1, 21.3, 24.6, 5.6, 10.8, 21.3, 24.6); rect_(g, *((0, g0) if s < 0 else (g1, g.L)), 21.3, 24.6, PLASTER)
        m = (g0+g1)/2; poly('gate', g, [(m+1.75*math.cos(t), 24.6+1.35*math.sin(t)) for t in np.linspace(0, math.pi, 11)], lambda u, h: (8.17+(u-m), h))
        arc_ = [(g0-.3, 24.75)]+[(m-1.85*math.cos(t), 24.75+1.4*math.sin(t)) for t in np.linspace(0, math.pi, 13)]+[(g1+.3, 24.75)]
        for p, q in zip(arc_, arc_[1:]): beam3(g(*p, .1), g(*q, .1), 1.0, .32, ASH)
        sl(f, a, b, 21.3, 24.75, -5.4, -.02, ASH); c = f.p(s*8.17, -2.75); q = (float(c[0]), float(c[1])); lathe(q, [(2.75, G+24.7), (2.6, G+25.9), (2.5, G+26.2)], 28, ASH); ribbed(q, 2.45, 2.7, G+26.2, DOMEC, 24, False)
        quad(f(s*I, 5, -1.7), f(s*I, 5, 0), f(s*I, 19.2, 0), f(s*I, 19.2, -1.7), ASH, (-s*f.d[0], 0, -s*f.d[1]))
    # the gable between them with the arms and the name, the frieze
    gb = [(I, 19.1), (I, 24.4), (4.7, 24.6), (3.9, 25.4), (3.0, 26.3), (1.9, 27.0), (.9, 27.4), (0, 27.5)]; gb = gb+[(-u, h) for u, h in gb[-2::-1]]; poly('gate', f, gb, lambda u, h: (u, h), .02)
    for p, q in zip(gb[1:-1], gb[2:-1]): beam3(f(p[0], p[1]+.1, .1), f(q[0], q[1]+.1, .1), 1.1, .34, ASH)
    sl(f, -I, I, 20.95, 21.3, 0, .5, ASH); den(f, -I, I, 19.9, .35, ASH); sl(f, -I, I, 19.1, 24.4, -5, 0, ASH2)
    # the hollow with its columns
    rect_(f, -I, I, 5, 19.2, ASH2, -1.7); quad(f(-I, 19.1, -1.7), f(I, 19.1, -1.7), f(I, 19.1, .0), f(-I, 19.1, .0), ASH, (0, -1, 0))
    for u in (-3.9, 0, 3.9):
        pane('gate', f, u-1.0, u+1.0, 15.7, 18.4, -3.2, -1.1, 15.6, 18.4, -1.66); pane('gate', f, u-1.0, u+1.0, 11.5, 14.0, -3.2, -1.1, 11.5, 14.0, -1.66); bowl(f, u, 16.1, 1.0, .7) if u else None; bowl(f, u, 12.2, 1.0, .7) if u else None
        rect_(f, u-.6, u+.6, 9.7, 11.0, GLASS, -1.64)
    for u in (-2.6, 2.6): pillar(f, u, -.75, 9.5, 19.1, .66)
    for u in (-5.1, 5.1): pillar(f, u, -1.0, 9.5, 19.1, .58)
    sl(f, -I, I, 8.9, 9.5, -1.7, .2, ASH)
    # the great portal
    E, R, sp = .85, 2.7, 4.9; rr = lambda r, h, n=20: [(r*math.cos(t), sp+h*math.sin(t)) for t in np.linspace(0, math.pi, n+1)]
    for s in (1, -1):
        out = [(5.1, 2.0), (5.1, 4.9), (4.95, 5.6), (4.5, 6.6), (3.7, 7.5), (2.6, 8.2), (1.2, 8.6), (0, 8.75)]; inn = [(R*math.sin(t), sp+2.4*math.cos(t)) for t in np.linspace(0, math.pi/2, 11)]; ring_ = [(R, 2.0)]+out+inn
        poly('portal', f, [(s*u, h) for u, h in (ring_ if s > 0 else ring_[::-1])], lambda u, h: (abs(u)-.25, h), E)
        ed = [(5.1, -4)]+out
        for (a, b), (c, d) in zip(ed, ed[1:]): quad(f(s*a, b, 0), f(s*a, b, E), f(s*c, d, E), f(s*c, d, 0), ASH, ((s*(d-b)*f.d[0]), (a-c), s*(d-b)*f.d[1]))
        sl(f, s*R, s*5.1, -4, 2.0, 0, E+.15, ASH); quad(f(s*R, -4, -2.6), f(s*R, -4, E), f(s*R, sp, E), f(s*R, sp, -2.6), ASH2, (-s*f.d[0], 0, -s*f.d[1]))
        for i in range(4): fig(f, s*(3.1+i*.55), 2.0, 2.6+.2*(i % 2), E+.25+.15*(i % 2), .4*(-1)**i)
        sl(f, s*(R+.1), s*5.3, 4.75, 5.1, 0, E+.75, ASH)
    ins_ = rr(R, 2.4)
    for (a, b), (c, d) in zip(ins_, ins_[1:]): quad(f(a, b, -2.6), f(a, b, E), f(c, d, E), f(c, d, -2.6), jit(ASH2, .03), (-(a+c)*f.d[0], sp*2-b-d-.01, -(a+c)*f.d[1]))
    for r, h, e, th in ((R+.35, 2.75, E+.12, .5), (R+1.0, 3.2, E-.05, .7), (R+1.7, 3.55, E-.25, .8)):      # the shell-like hood
        q = rr(r, h, 24)
        for a, b in zip(q, q[1:]): beam3(f(*a, e), f(*b, e), th, th*.8, ASH)
    rect_(f, -R, R, -4, sp+2.4, DARK, -2.6)
    for s in (-1, 1): sl(f, s*.08, s*1.5, 0, 3.4, -2.6, -2.45, (.20, .12, .07)); sl(f, s*.35, s*1.25, 1.2, 3.1, -2.6, -2.4, GLASS)
    sl(f, -1.9, 1.9, 3.4, 3.8, -2.6, -2.2, ASH)
    # behind it: the block, the square foot of the dome with its posts, the drum of oval windows, the dome
    sl(f, -T, T, -4, 24.4, -17, -5.4, ASH2); c = f.p(0, -9.0); q = (float(c[0]), float(c[1])); H8 = [(6.6, 4.2), (4.2, 6.6), (-4.2, 6.6), (-6.6, 4.2), (-6.6, -4.2), (-4.2, -6.6), (4.2, -6.6), (6.6, -4.2)]
    P8 = [c+f.d*a+f.o*b for a, b in H8]
    for p, p1 in zip(P8, P8[1:]+P8[:1]):
        g = W(p, p1, G)
        if g.o@((p+p1)/2-c) < 0: g = W(p1, p, G)
        rect_(g, 0, g.L, 24, 29.9, TILES); sl(g, 0, g.L, 29.6, 30.0, -.3, .3, ASH)
        for i in range(int(g.L/1.1)): u = (i+.5)*g.L/int(g.L/1.1); [beam3(g(u-.5*math.cos(a), 30.5-.5*math.sin(a), 0), g(u-.5*math.cos(b), 30.5-.5*math.sin(b), 0), .2, .16, ASH) for a, b in ((0, .8), (.8, math.pi/2), (math.pi/2, 2.34), (2.34, math.pi))]
        for u in (0, g.L): turned(g, u, -.1, [(.55, 27.5), (.5, 31.0), (.62, 31.1), (.5, 31.5), (.12, 31.9)], ASH, 10)
    lathe(q, [(6.5, G+29.9), (0, G+29.95)], 24, ASH2); lathe(q, [(6.1, G+29.8), (6.1, G+33.4), (6.45, G+33.6), (6.45, G+33.9), (6.15, G+34.1)], 40, ASH)
    for k in range(14):
        t = TAU*(k+.5)/14; o = A((math.cos(t), math.sin(t))); d = A((-o[1], o[0])); g = W(c+o*6.1-d, c+o*6.1+d, G)
        if g.o@o < 0: g = W(c+o*6.1+d, c+o*6.1-d, G)
        rg = [(1+.62*math.cos(a), 32.1+.85*math.sin(a)) for a in np.linspace(0, TAU, 17)]
        for a, b in zip(rg, rg[1:]): quad(g(1, 32.1, .06), g(*a, .06), g(*b, .06), g(1, 32.1, .06), DARK, (o[0], 0, o[1])); beam3(g(*a, .1), g(*b, .1), .3, .2, ASH)
        sl(g, 2.25, 2.55, 30, 33.4, -.15, .3, ASH)
    ribbed(q, 6.25, 6.0, G+34.1, DOMEC, 40); return f


def rustic_(f, a, b, h0, h1): [rect_(f, min(a, b), max(a, b), h0, h1, SOOT, .01)]+[sl(f, a, b, h0+i*.62+.06, h0+(i+1)*.62, 0, .16, jit(ASH, .02)) for i in range(int((h1-h0)/.62))]


def far_tower(c):
    """the tower at the west end: a square shaft with vines, a round lantern under a stone dome"""
    c = A(c); d = A((-.993, .12)); o = A((.12, .993)); q = (float(c[0]), float(c[1])); box(c, d, G-4, 35.6, 8.2, 8.2, PLASTER); box(c, d, 35.4, 35.9, 8.9, 8.9, ASH); box(c, d, 35.9, 39.4, 7.2, 7.2, PLASTER)
    for s in (-1, 1):
        for t in (-1, 1): p = c+d*s*3.5+o*t*3.5; lathe((float(p[0]), float(p[1])), [(.6, 35.9), (.55, 39.8), (.7, 40.0), (.5, 40.6), (.1, 41.0)], 10, ASH)
        for v, w in ((d, o), (o, d)):
            box(c+v*s*3.62, w, 36.6, 38.4, .9, .1, DARK); box(c+v*s*4.12, w, 30, 32, 1.0, .1, GLASS); box(c+v*s*4.12, w, 25, 27, 1.0, .1, GLASS)
            for i in range(7): m = c+v*s*3.6+w*(-3+i); lathe((float(m[0]), float(m[1])), [(.42, 39.4), (.36, 39.8), (0, 39.95)], 8, ASH)
    lathe(q, [(3.1, 39.4), (3.1, 43.4), (3.3, 43.5), (3.3, 43.8)], 28, PLASTER)
    for k in range(12): t = TAU*k/12; p = c+3.1*A((math.cos(t), math.sin(t))); box(p, A((-math.sin(t), math.cos(t))), 41.8, 43.0, .55, .12, DARK); box(p, A((-math.sin(t), math.cos(t))), 40.0, 40.9, .5, .12, DARK)
    ribbed(q, 3.05, 3.6, 43.8, (.42, .385, .31), 24)
    rng = np.random.default_rng(3)
    for _ in range(520):      # vines on the shaft
        v, w, s = ((d, o), (o, d))[rng.integers(2)]+(rng.choice((-1, 1)),); p = c+v*s*4.18+w*rng.uniform(-4, 4); box(p, w, h := rng.uniform(14, 33.5), h+rng.uniform(.5, 1.1), rng.uniform(.6, 1.2), .25, jit((.13, .21, .08), .04))


river(); f = gate()
for c in ((-178.6, 1479.2), (-168., 1568.5)): corner(c)
NW, NE = f.p(-10.85, -5.4), A((-181.5, 1475.0)); g = W(NE, NW, Y); bays(g, g.L, 2.0, -37.6, -14.8, True, 4.3)      # the wing between the corner tower and the gate
g = W(f.p(10.85, -6.7), PLAN[0], Y); L = g.L; w = L/7
for i in range(7): pane('wing', g, i*w, (i+1)*w, 11.2, 24.6, -38.9, -34.75, 11.2, 24.6); pane('wing', g, i*w, (i+1)*w, 5.9, 11.2, -36.2, -31.9, 5.9, 11.2, 0, ARCH); [bowl(g, i*w+w*.72, h, 1.2) for h in (17.3, 13.7)]
rect_(g, 0, L, -4, 5.9, ASH2); sl(g, 0, L, 21.75, 22.1, 0, .35, ASH2); sl(g, 0, L, 24.45, 24.75, -.5, .4, ASH)
far_tower((-253.0, 1487.6))
R_ = [PLAN[0], PLAN[1], tuple(f.p(10.85, -6.7)), tuple(f.p(-10.85, -5.4)), (-181.5, 1475.0)]+[tuple(p) for p in PLAN[14:]]
area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(R_, R_[1:]+R_[:1]))
for i, (a, b) in enumerate(zip(R_, R_[1:]+R_[:1])):
    m = (A(a)+A(b))/2
    if i < 4 or m[0] > -175 and 1477 < m[1] < 1568 or m[0] > -181 and m[1] < 1482: continue
    plain_side(a, b, Y, 4.) if area < 0 else plain_side(b, a, Y, 4.)
house.PARTS['gellert'] = dict(p=[[list(p) for p in R_]], eave=[[list(p) for p in R_]]); house.WALL['gellert'] = 32.6; house.RISE['gellert'] = 4.2; house.roof('gellert', BROWN, BROWN2, court=15.)
# the sliding glass roof over the pool hall behind the gate
c_, d_, o_ = A((-215.5, 1505)), A((.12, .993)), A((.993, -.12))
for s in (-1, 1):
    for i in range(14):
        p = lambda a, b, h: (float(c_[0]+d_[0]*a+o_[0]*b), h, float(c_[1]+d_[1]*a+o_[1]*b)); a0, a1 = -14+2*i, -12.1+2*i; quad(p(a0, s*7, 34.0), p(a1, s*7, 34.0), p(a1, 0, 36.6), p(a0, 0, 36.6), (.34, .40, .42), (s*o_[0], 1, s*o_[1])); beam3(p(a0, s*7, 34.05), p(a0, 0, 36.65), .15, .15, PLASTER)
    box(c_+o_*s*7.1, d_, 31, 34.1, 28.4, .5, PLASTER); box(c_+d_*s*14.1, o_, 31, 34.1, 14.4, .5, PLASTER); tri(p(s*14.05, -7, 34), p(s*14.05, 7, 34), p(s*14.05, 0, 36.6), PLASTER); tri(p(s*14.05, 7, 34), p(s*14.05, -7, 34), p(s*14.05, 0, 36.6), PLASTER)
# the round terrace in front of the north wing: a wall of stone, balustrade, parasols
T_ = [A(p) for p in ([-207.4, 1471.0], *PLAN[3:12], [-181.0, 1474.6])]
for a, b in zip(T_, T_[1:]):
    g = W(a, b); g = g if g.o@(m := (a+b)/2-A((-194, 1474))) > 0 else W(b, a); sl(g, 0, g.L, 8, 13.0, -.5, 0, ASH); sl(g, -.05, g.L+.05, 13.0, 13.2, -.6, .1, ASH); sl(g, 0, g.L, 13.85, 14.05, -.4, 0, ASH)
    for i in range(max(int(g.L/.42), 1)): u = (i+.5)*g.L/max(int(g.L/.42), 1); sl(g, u-.09, u+.09, 13.2, 13.85, -.3, -.1, ASH)
c = A((-194, 1472))
for a, b in zip(T_, T_[1:]): quad((a[0], 13.0, a[1]), (b[0], 13.0, b[1]), (c[0], 13.0, 1477.5), (c[0], 13.0, 1477.5), (.45, .42, .37), (0, 1, 0))
for x, z in ((-203, 1470.5), (-198.5, 1466.5), (-193, 1464.6), (-188, 1466.8), (-196, 1471.5), (-189.5, 1471.8)): lathe((x, z), [(.05, 13.0), (.05, 15.2)], 6, IRON); lathe((x, z), [(1.75, 15.1), (1.75, 15.3), (.05, 16.1)], 8, (.74, .66, .48))
save_panels('gellertbath'); save('gellertbath_base', [((-120, 1540, 14), (-175, 1520, 22)), ((-190, 1420, 14), (-205, 1475, 25))], (-200, 1520))

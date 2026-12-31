"""The Hungarian National Museum (Pollack, 1837-47) to measured heights: blender -b --factory-startup -P tools/blender/natmuseum.py [-- preview_folder]
writes natmuseum_base.npz and the list of photographed panels; tools/hybrid/natmuseum_model.py joins them. Heights from one photograph whose camera was solved on the eight
columns and the mapped width (tools/hybrid/natmuseum_flat.py): platform 4.2 m, columns to 19, gable 25.9, wings 22.4. The gable and its figures are the photograph."""
import math, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import museum
from museum import *
from classic import arch, up
from gresham import inset
from sheets import wall as W, poly, save_panels

museum.WALL, museum.BASE, museum.STO, museum.STO2, museum.WHITE, museum.ROOF = WALL, BASE, STO, STO2, WHITE, ROOF = (.66, .61, .50), (.47, .42, .35), (.57, .54, .46), (.47, .44, .38), (.57, .545, .475), (.33, .30, .28)
H, FOOT = 22.4, 4.8
B = W((547.1, 693.5), (553.3, 728.6)); M = B.L/2; B.a = B.a+B.d*M      # u from the middle


def eaves(f, u0, u1, y=H, e=0.):
    """the great cornice: a row of small teeth, brackets, the overhanging slab"""
    slab(f, u0, u1, y-1.35, y-1.2, e, e+.12, STO); slab(f, u0, u1, y-.95, y-.62, e, e+.22, WHITE); slab(f, u0-.1, u1+.1, y-.3, y-.08, e, e+.95, WHITE); slab(f, u0-.15, u1+.15, y-.08, y+.06, e-.3, e+1.08, STO2)
    n = max(int((u1-u0)/.95), 1)
    for i in range(n): u = u0+(u1-u0)*(i+.5)/n; slab(f, u-.17, u+.17, y-.6, y-.3, e, e+.75, WHITE)
    n = max(int((u1-u0)/.3), 1)
    for i in range(n): u = u0+(u1-u0)*(i+.5)/n; slab(f, u-.08, u+.08, y-1.2, y-.95, e, e+.2, WHITE)


def front(f, bay=4.6, plain=False):
    """a wall of the wings: small windows in the rusticated foot, two rows of tall windows, a plain band under the cornice"""
    L = f.L
    if L < .3: return
    rect(f, 0, L, 0, FOOT, BASE); rect(f, 0, L, FOOT, H, WALL)
    for k in range(6): slab(f, 0, L, .75+k*.62, .75+k*.62+.5, 0, .07, BASE)
    slab(f, 0, L, 0, .7, 0, .2, STO2); slab(f, 0, L, FOOT-.35, FOOT, 0, .3, STO); slab(f, 0, L, 5.0, 5.2, 0, .12, STO); slab(f, 0, L, 11.75, 12.0, 0, .2, STO); eaves(f, 0, L)
    if L < 2.6: return
    n = max(int(L/bay+.5), 1); w = L/n
    for i in range(n):
        u = w*(i+.5); window(f, u, .75, 1.5, 1.65, 0, .07); window(f, u, 5.4, 1.55, 3.3, 1 if not plain else 0); window(f, u, 12.05, 1.6, 3.65, 1 if not plain else 0)


def portico():
    f = B; P0, C1, r = 4.2, 19.0, .76; back = -8.5; us = [(i-3.5)*4.65 for i in range(8)]
    slab(f, -17.7, 17.7, 0, P0-.2, back, .3, BASE); slab(f, -17.8, 17.8, P0-.2, P0, back, .4, STO)
    for s in (-1, 1):      # the cheek walls beside the stairs
        a, b = sorted((s*16.0, s*18.3)); slab(f, a, b, 0, 4.6, .3, 6.6, STO2); slab(f, a-.15, b+.15, 4.6, 4.9, .3, 6.8, STO); slab(f, a, b, 0, .6, .3, 6.75, BASE)
        for k in range(6): slab(f, a-.03, b+.03, .65+k*.65, .69+k*.65, .3, 6.63, BASE)
    n = 26
    for i in range(n):
        y = P0*(n-i)/(n+1); e0, e1 = .4+i*.36, .4+(i+1)*.36; w = 16.0 if e0 < 6.6 else 17.6; slab(f, -w, w, 0, y, e0, e1, STO2 if i % 2 else BASE)
    for u in us: column(f.p(u, -1.0), P0, C1, r)
    for u in (us[0], us[-1]): column(f.p(u, -4.8), P0, C1, r)
    # the wall behind: the framed door, niches between the columns, two thin bands
    rect(f, -17.4, 17.4, P0, H, WALL, back+.05); slab(f, -17.4, 17.4, P0, 5.6, back, back+.18, STO); slab(f, -17.4, 17.4, 12.8, 13.05, back, back+.22, STO); slab(f, -17.4, 17.4, 18.4, 18.65, back, back+.2, STO)
    rect(f, -2.0, 2.0, P0, 11.0, DOOR, back+.1); slab(f, -.05, .05, P0, 11, back, back+.2, (.12, .07, .05)); slab(f, -3.4, 3.4, 11.7, 12.2, back, back+.75, WHITE); slab(f, -2.8, 2.8, 11.0, 11.7, back, back+.4, STO)
    for k in range(1, 5): slab(f, -2, 2, P0+k*1.4, P0+k*1.4+.1, back, back+.17, (.12, .07, .05))
    for s in (-1, 1):
        slab(f, *sorted((s*2.0, s*2.75)), P0, 11.0, back, back+.35, WHITE); slab(f, *sorted((s*2.8, s*3.3)), 10.6, 11.7, back, back+.6, STO)
        for u in (4.2, 9.2, 13.6): rect(f, s*u-1.05, s*u+1.05, 5.8, 10.5, tuple(c*.72 for c in WALL), back+.07); [slab(f, *sorted((s*u+t*1.05, s*u+t*1.2)), 5.7, 10.6, back, back+.2, STO) for t in (-1, 1)]; slab(f, s*u-1.2, s*u+1.2, 10.5, 10.7, back, back+.25, STO); slab(f, s*u-1.2, s*u+1.2, 5.6, 5.8, back, back+.35, STO)
        slab(f, *sorted((s*16.2, s*17.4)), P0, C1, back, back+.35, WHITE); slab(f, *sorted((s*16.1, s*17.5)), C1-1.6, C1, back, back+.6, STO)
    # the coffered ceiling, the entablature
    quad(f(-17.0, C1+.4, back), f(17.0, C1+.4, back), f(17.0, C1+.4, -.3), f(-17.0, C1+.4, -.3), STO, (0, -1, 0))
    for u in us: slab(f, u-.65, u+.65, C1, C1+.45, back, -1.7, STO)
    slab(f, -16.95, 16.95, C1, H-.1, -1.75, -.24, WHITE); poly('front', f, [(-16.55, C1), (16.55, C1), (16.55, 21.35), (-16.55, 21.35)], lambda u, h: (u, h), -.2)
    for s in (-1, 1):
        g = W(f.p(-16.95, back-6.5), f.p(-16.95, -.2)) if s < 0 else W(f.p(16.95, -.2), f.p(16.95, back-6.5)); poly('front', g, [(0, C1), (g.L, C1), (g.L, 21.35), (0, 21.35)], lambda u, h: (u-14, h), .02); eaves(g, 0, g.L, 22.05); k = g.L-6.5 if s > 0 else 0; h = W(g.p(k), g.p(k+6.5)); rect(h, 0, 6.5, 0, C1, WALL)
        q = f(s*16.95, C1, back-6), f(s*16.95, C1, -.2), f(s*16.95, H, -.2), f(s*16.95, H, back-6); quad(*q, WHITE, (f.d[0]*s, 0, f.d[1]*s))
    # cornice and gable
    eaves(f, -16.6, 16.6, 22.05, -.2); y0, tip, w = 22.1, 25.65, 17.75; slope = (tip-22.45)/w
    poly('front', f, [(-16.3, y0), (16.3, y0), (0, 25.2)], lambda u, h: (u, h), -.25)
    for s in (-1, 1):
        for dy, ee, wd, th, col in ((-.33, .05, .5, .22, STO), (-.1, .38, 1.1, .3, WHITE), (.14, .5, 1.35, .16, STO2)): beam3(f(s*w, 22.45+dy, ee-.3), f(0, tip+dy, ee-.3), wd, th, col)
        for i in range(1, 19): t = i/19; slab(f, s*w*(1-t)-.17, s*w*(1-t)+.17, 22.45+(tip-22.45)*t-.5, 22.45+(tip-22.45)*t-.2, -.25, .35, WHITE)
        quad(f(s*(w+.2), 22.5, .1), f(0, tip+.25, .1), f(0, tip+.25, back-14), f(s*(w+.2), 22.5, back-14), jit(ROOF, .03), (s*f.d[0]*.2, 1, s*f.d[1]*.2))
    q = f(-w, H, back-14), f(w, H, back-14), f(0, tip+.25, back-14); quad(*q, q[2], WALL, (-f.o[0], 0, -f.o[1]))


def rake(f, depth=6.5, rise=2.4):
    k = min(depth, f.L/2)*.9; quad(f(0, H+.05, 0), f(f.L, H+.05, 0), f(f.L-k, H+rise, -depth), f(k, H+rise, -depth), jit(ROOF, .04), (f.o[0]*.4, 1, f.o[1]*.4))


def building():
    for i, (a, b) in enumerate(zip(OUT, OUT[1:]+OUT[:1])):
        if i in (1, 2, 3, 4, 5, 6): continue      # the portico's own stretch
        f = F(a, b, OUT); front(f)
        if f.L > 12: rake(f)
    for a, b in (((568.8, 727.5), (575.0, 762.9)), ((561.7, 691.0), (562.4, 695.0)), ((568.1, 723.5), (568.8, 727.5))):
        f = F(a, b, OUT); front(f)
        if f.L > 12: rake(f)
    portico()
    for yard in YARDS:
        for a, b in zip(yard, yard[1:]+yard[:1]):
            f = F(a, b, yard); f.a, f.d, f.o = f.p(f.L), -f.d, -f.o; front(f, 4.4, True)
    inner = inset([OUT[0], OUT[1], (568.8, 727.5), OUT[8], OUT[9], OUT[10]], 5.8)
    loops = [[Vector((p[0], p[1], 0)) for p in r] for r in [inner]+YARDS]; flat = [v for l in loops for v in l]
    for t in tessellate_polygon(loops): quad(*[P(flat[i].x, H+2.4, flat[i].y) for i in t], P(flat[t[2]].x, H+2.4, flat[t[2]].y), jit(ROOF, .05), (0, 1, 0))
    for yard in YARDS:
        for a, b in zip(yard, yard[1:]+yard[:1]): f = F(a, b, yard); quad(f(0, H, 0), f(f.L, H, 0), f(f.L, H+2.42, 0), f(0, H+2.42, 0), ROOF, (-f.o[0], 0, -f.o[1]))
    # the raised round hall in the middle and its lantern
    c = B.p(0, -30); box(c, B.d, H, H+4.6, 18, 15, WALL); box(c, B.d, H+4.6, H+4.95, 18.8, 15.8, STO)
    lathe((float(c[0]), float(c[1])), [(6.8, H+4.95), (6.2, H+6.1), (4.5, H+7.1), (1.5, H+7.7), (1.3, H+8.6), (0, H+9.2)], 28, ROOF)


if __name__ == '__main__':
    random.seed(12963); building(); save_panels('natmuseum')
    eye = lambda u, e, h: (*[float(v) for v in B.p(u, e)], h)
    save('natmuseum_base', [(eye(8, 55, 6), eye(0, 0, 11)), (eye(47, 35, 30), eye(0, -15, 9)), (eye(-6, 24, 4), eye(0, -3, 14))], (560., 710.))

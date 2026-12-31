"""The market halls on Batthyány tér and Rákóczi tér: blender -b --factory-startup -P tools/blender/halls.py [-- preview_folder]
x and z are the city's own, heights count from the ground at the front. u runs across a front (from the viewer's right to the left), y up, e out of the wall towards the square.
Plans and heights from the models the game had before (the heights are guessed); ornament and colours from photographs on Wikimedia Commons.
Figures and coats of arms are only shapes."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import stone
from house import *

YEL, YEL2, PALEY, RED = (.77, .66, .46), (.73, .61, .41), (.80, .71, .52), (.62, .32, .23)
STO, STO2, ZINC, GL = (.80, .76, .66), (.68, .65, .57), (.45, .49, .50), (.17, .23, .30)
BLUE, BLUE2, WOOD, DARKW = (.22, .48, .66), (.16, .36, .52), (.30, .18, .10), (.07, .07, .08)


class F:
    """a wall seen from outside"""
    def __init__(s, a, d, y=0.): s.a, s.d, s.y = A(a), A(d)/np.linalg.norm(d), y; s.o = A((s.d[1], -s.d[0]))
    def __call__(s, u, y, e=0.): return (float(s.a[0]+s.d[0]*u+s.o[0]*e), float(s.y+y), float(s.a[1]+s.d[1]*u+s.o[1]*e))


def rect(f, u0, u1, y0, y1, col, e=0.): sq4(f(u0, y0, e), f(u1, y0, e), f(u1, y1, e), f(u0, y1, e), col)


def box(f, u0, u1, y0, y1, e0, e1, col):
    rect(f, u0, u1, y0, y1, col, e1); rect(f, u1, u0, y0, y1, col, e0)
    sq4(f(u0, y1, e1), f(u1, y1, e1), f(u1, y1, e0), f(u0, y1, e0), col)
    sq4(f(u0, y0, e0), f(u1, y0, e0), f(u1, y0, e1), f(u0, y0, e1), col)
    sq4(f(u1, y0, e1), f(u1, y0, e0), f(u1, y1, e0), f(u1, y1, e1), col)
    sq4(f(u0, y0, e0), f(u0, y0, e1), f(u0, y1, e1), f(u0, y1, e0), col)


def bricks(f, u0, u1, y0, y1, e=0., every=7, red=2, col=YEL, col2=YEL2):
    """courses of brick, the lowest `red` of every `every` courses red"""
    if u1-u0 < .02 or y1-y0 < .02: return
    n = max(int((y1-y0)/.24+.5), 1); k = max(int((u1-u0)/1.3+.5), 1); s = (u1-u0)/k
    for i in range(n):
        a, b = y0+(y1-y0)*i/n, y0+(y1-y0)*(i+1)/n; c = RED if every and i % every < red else col if i % 2 else col2
        for j in range(k): rect(f, u0+j*s, u0+(j+1)*s, a, b, jit(c, .045), e)


def arc(u, y, r, rise, n, i):
    t = math.pi*i/n; return (u+r*math.cos(t), y+rise*math.sin(t))


def arch(f, u, y, w, h, fill=GL, e=.03, ring=.3, cols=(RED, STO), t=.22, nv=0, nh=0, bar=DARKW, rise=None, n=20, sill=False):
    """an opening w wide and h high with a round or flatter head: a ring of two colours, nv upright and nh level bars"""
    r = w/2; rise = r if rise is None else rise; sp = y+h-rise
    rect(f, u-r, u+r, y, sp, fill, e)
    for i in range(n): tri(f(u, sp, e), f(*arc(u, sp, r, rise, n, i), e), f(*arc(u, sp, r, rise, n, i+1), e), fill)
    if ring:
        x = e+t
        for i in range(n):
            a, b = arc(u, sp, r, rise, n, i), arc(u, sp, r, rise, n, i+1); c, d = arc(u, sp, r+ring, rise+ring, n, i+1), arc(u, sp, r+ring, rise+ring, n, i)
            col = cols[i % len(cols)]
            sq4(f(*a, x), f(*d, x), f(*c, x), f(*b, x), col); sq4(f(*a, e), f(*b, e), f(*b, x), f(*a, x), col); sq4(f(*d, x), f(*c, x), f(*c, e), f(*d, e), col)
        for m in (-1, 1): box(f, *sorted((u+m*r, u+m*(r+ring))), y, sp, 0, x, cols[-1])
    for j in range(1, nv+1):
        uu = u-r+w*j/(nv+1); top = sp+rise*math.sqrt(max(1-((uu-u)/r)**2, 0)); box(f, uu-.04, uu+.04, y, top, e, e+.07, bar)
    for j in range(1, nh+1):
        yy = y+h*j/(nh+1); half = r if yy <= sp else r*math.sqrt(max(1-((yy-sp)/rise)**2, 0)); box(f, u-half, u+half, yy-.03, yy+.03, e, e+.06, bar)
    if sill: box(f, u-r-ring-.1, u+r+ring+.1, y-.22, y, 0, e+t+.1, STO)


def cornice(f, u0, u1, y, out=.45, teeth=True, col=STO):
    box(f, u0-.05, u1+.05, y, y+.18, 0, out*.6, col); box(f, u0-.15, u1+.15, y+.18, y+.42, 0, out, col); box(f, u0-.15, u1+.15, y+.42, y+.5, 0, out*.85, STO2)
    if teeth:
        n = max(int((u1-u0)/.36), 1)
        for i in range(n): u = u0+(u1-u0)*(i+.5)/n; box(f, u-.09, u+.09, y-.2, y, 0, out*.45, col)


def frieze(f, u0, u1, y):
    """little brick arches on corbels under a cornice"""
    n = max(int((u1-u0)/.62), 1); w = (u1-u0)/n
    for i in range(n):
        u = u0+w*(i+.5); arch(f, u, y, w*.62, .62, RED, .05, .1, (PALEY,), .08, n=8)
        box(f, u+w*.5-.08, u+w*.5+.08, y-.22, y+.05, 0, .2, STO)
    cornice(f, u0, u1, y+.8, .4, False)


def pediment(f, u0, u1, y, rise, shoulder, e=.0, depth=1.0, wall=True, col=YEL):
    """a low gable over the middle: brick field, raking cornice of stone with stepped brick teeth under it"""
    M = (u0+u1)/2
    if wall:
        n = 40
        for i in range(n):
            a, b = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n; top = lambda u: y+shoulder+rise*(1-abs(u-M)/((u1-u0)/2))
            sq4(f(a, y, e), f(b, y, e), f(b, top(b), e), f(a, top(a), e), jit(col, .04)); sq4(f(b, y, e-depth), f(a, y, e-depth), f(a, top(a), e-depth), f(b, top(b), e-depth), col)
    for s, end in ((1, u0-.35), (-1, u1+.35)):
        a, b = (end, y+shoulder), (M, y+shoulder+rise+.08); L = math.hypot(b[0]-a[0], b[1]-a[1])
        for k, (h0, h1, out, c) in enumerate(((0, .22, .35, STO), (.22, .48, .55, STO), (.48, .58, .42, STO2))):
            l, m = sorted((a, b)); sq4(f(l[0], l[1]+h0, e+out), f(m[0], m[1]+h0, e+out), f(m[0], m[1]+h1, e+out), f(l[0], l[1]+h1, e+out), c)
            sq4(f(a[0], a[1]+h1, e+out), f(b[0], b[1]+h1, e+out), f(b[0], b[1]+h1, e-depth), f(a[0], a[1]+h1, e-depth), c)
            sq4(f(a[0], a[1]+h0, e-depth), f(b[0], b[1]+h0, e-depth), f(b[0], b[1]+h0, e+out), f(a[0], a[1]+h0, e+out), c)
        n = int(L/.42)
        for i in range(2, n):
            u, yy = a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n; box(f, u-.11, u+.11, yy-.34, yy-.06, e, e+.12, RED); box(f, u-.11, u+.11, yy-.78, yy-.56, e, e+.04, RED)


def lettering(f, text, u, y, h, col, e):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body, cu.size, cu.align_x, cu.resolution_u = text, h*1.38, 'CENTER', 2
    ob = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(ob)
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.calc_loop_triangles()
    for t in me.loop_triangles:
        p = [me.vertices[i].co for i in t.vertices]; a, b, c = [f(u-q.x, y+q.y, e) for q in p]
        nor = np.cross(np.subtract(b, a), np.subtract(c, a))
        if np.dot(nor, (f.o[0], 0, f.o[1])) > 0: b, c = c, b      # Godot counts clockwise as front
        tri(a, b, c, col)
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)


def knob(f, u, y, e, s=.3):
    x, yy, z = f(u, y, e); lathe((x, z), [(s*.8, yy), (s*.8, yy+s*.5), (s*.35, yy+s*.9), (s, yy+s*1.7), (s*.75, yy+s*2.3), (0, yy+s*2.8)], 8, STO)


def oval(f, u, y, ru, ry, e, col, n=14):
    for i in range(n):
        a, b = TAU*i/n, TAU*(i+1)/n; tri(f(u, y, e+.06), f(u+ru*math.cos(a), y+ry*math.sin(a), e), f(u+ru*math.cos(b), y+ry*math.sin(b), e), jit(col, .05))


def relief(f, u, y, h, e):
    """the tall carved tablet on a pier: a frame with garlands"""
    box(f, u-.55, u+.55, y, y+h, e, e+.14, STO); rect(f, u-.36, u+.36, y+.25, y+h-.25, STO2, e+.15)
    oval(f, u, y+h, .62, .42, e+.16, STO); oval(f, u, y+h-.05, .2, .26, e+.24, STO2); oval(f, u, y, .42, .32, e+.16, STO)
    n = int(h/.34)
    for i in range(1, n):
        yy = y+h*i/n; s = .14+.09*math.sin(math.pi*i/n)
        oval(f, u+.09*math.sin(i*2.1), yy, s, .2, e+.2, STO); [oval(f, u+m*.2, yy-.1, .09, .12, e+.18, STO2) for m in (-1, 1)]


def arms(f, u, y, e):
    """a shield under a crown between two rampant beasts"""
    box(f, u-.55, u+.55, y+.2, y+1.45, e, e+.25, STO); oval(f, u, y+.35, .55, .35, e+.26, STO); rect(f, u-.3, u+.3, y+.55, y+1.2, STO2, e+.27)
    for m in (-1, 0, 1): oval(f, u+m*.3, y+1.75-abs(m)*.1, .17, .3, e+.2, STO)
    for m in (-1, 1):
        for du, dy, ru, ry in ((1.0, .75, .42, .7), (.85, 1.45, .28, .3), (1.35, .3, .45, .25), (.75, .3, .15, .32), (.6, 1.05, .3, .13), (1.5, .8, .13, .5)):
            oval(f, u+m*du, y+dy, ru, ry, e+.22, STO)


def saddle(f, u0, u1, e0, e1, y, rise, col=ZINC, seams=.9):
    """a roof whose ridge runs inwards from the front, from e0 to e1"""
    M = (u0+u1)/2; n = max(int(abs(e1-e0)/seams), 1)
    for i in range(n):
        a, b = e0+(e1-e0)*i/n, e0+(e1-e0)*(i+1)/n; c = jit(col, .04)
        sq4(f(u0, y, b), f(u0, y, a), f(M, y+rise, a), f(M, y+rise, b), c); sq4(f(u1, y, a), f(u1, y, b), f(M, y+rise, b), f(M, y+rise, a), c)
    beam(f(M, y+rise+.05, e0), f(M, y+rise+.05, e1), .24, .18, STO2)
    for i in range(0, n+1, 3):
        a = e0+(e1-e0)*i/n
        for end in (u0, u1): beam(f(end, y+.04, a), f(M, y+rise+.04, a), .06, .08, STO2)


# ------------------------------------------------------------------------------------------------ Batthyány tér
def batthyany():
    a, b = A((-1275.6, -978.)), A((-1279., -933.4)); f = F(a, b-a); L = float(np.linalg.norm(b-a)); M, D, W = L/2, 56., 8.4
    H = 9.4      # the wings
    def wing(g, u0, u1, n, ground=True):
        bricks(g, u0, u1, 0, H-1.0, .06); box(g, u0, u1, 0, .7, 0, .22, STO2); cornice(g, u0, u1, 4.55, .35, False)
        w = (u1-u0)/n
        for j in range(n):
            u = u0+w*(j+.5); r = min(w*.72, 3.4)
            arch(g, u, .7, r, 3.6, GL, .09, .34, (RED, STO), .2, nv=3, nh=2); box(g, u-r/2, u+r/2, 3.0, 3.14, .09, .2, WOOD)
            for m in (-1, 1): arch(g, u+m*.72, 5.35, 1.15, 2.35, GL, .09, .24, (RED, RED, STO), .2, nv=1, nh=2, sill=True)
            box(g, u-.13, u+.13, 5.35, 7.1, 0, .34, STO)
        for j in range(n+1): u = u0+w*j; box(g, max(u-.32, u0), min(u+.32, u1), .7, 4.55, 0, .14, PALEY)
        frieze(g, u0, u1, H-1.35)
        bricks(g, u0, u1, H-.05, H+.75, -.05, 0)
        k = max(int((u1-u0)/.7), 1)
        for j in range(k): u = u0+(u1-u0)*(j+.5)/k; rect(g, u-.16, u+.16, H+.1, H+.55, DARKW, -.02)
        box(g, u0, u1, H+.75, H+.95, -.3, .12, STO)
    for u0, u1 in ((0, M-W-.6), (M+W+.6, L)): wing(f, u0, u1, 2)
    # the turrets at the two ends
    for u in (.55, L-.55):
        box(f, u-.55, u+.55, H, H+1.5, -.9, .2, YEL); box(f, u-.68, u+.68, H+1.5, H+1.72, -1.0, .32, STO); knob(f, u-.3, H+1.72, -.1, .2); knob(f, u+.3, H+1.72, -.1, .2)
    # the street on the south side
    c = A((-1279.3, -933.4)); s = F(c, A((-1337.8, -935.0))-c); wing(s, .3, D-1., 11)
    # the back of the wings and the north side stay plain; the middle of the front:
    for u0, u1 in ((M-W-.6, M-5.2), (M+5.2, M+W+.6)):
        box(f, u0, u1, 0, 14.0, -2.5, .85, YEL); bricks(f, u0, u1, .7, 14.0, .87, 7, 3); box(f, u0, u1, 0, .7, .85, 1.0, STO2)
        for yy in (2.4, 6.6, 8.3, 10.7): box(f, u0-.02, u1+.02, yy, yy+.2, .85, .93, STO)
        cornice(F(f(0, 0, .85)[::2], f.d), u0, u1, 4.55, .3, False); cornice(F(f(0, 0, .85)[::2], f.d), u0, u1, 14.0, .5)
        relief(f, (u0+u1)/2, 9.6, 3.2, .87)
    box(f, M-5.2, M+5.2, 4.7, 14.4, -2.5, .05, YEL); box(f, M-5.2, M-2.6, 0, 4.7, -2.5, .05, YEL); box(f, M+2.6, M+5.2, 0, 4.7, -2.5, .05, YEL)
    bricks(f, M-5.2, M+5.2, 11.5, 14.4, .06, 6, 1)
    arch(f, M, 5.3, 9.4, 9.0, GL, .09, .6, (RED,), .34, nv=11, nh=8, bar=BLUE2, n=36)
    for i in range(36):      # the second ring, of teeth
        t0, t1 = math.pi*i/36, math.pi*(i+1)/36; sp = 9.6
        q = lambda r, t: (M+r*math.cos(t), sp+r*math.sin(t))
        sq4(f(*q(5.4, t0), .9), f(*q(5.85, t0), .9), f(*q(5.85, t1), .9), f(*q(5.4, t1), .9), PALEY if i % 2 else RED)
    box(f, M-.45, M+.45, 14.3, 15.55, 0, .55, STO)
    # the screen of four windows in stone, the clock over it
    box(f, M-4.75, M+4.75, 5.0, 9.9, .06, .2, STO2)
    for k in range(4):
        u = M+(k-1.5)*2.2; arch(f, u, 5.35, 1.75, 4.0, GL, .22, .14, (STO,), .14, nv=3, nh=6, bar=BLUE2, rise=.5)
    for k in range(5): u = M+(k-2)*2.2; box(f, u-.2, u+.2, 5.0, 9.6, .06, .55, STO); box(f, u-.3, u+.3, 9.35, 9.6, .06, .65, STO)
    cornice(F(f(0, 0, .2)[::2], f.d), M-4.7, M+4.7, 9.7, .45)
    box(f, M-1.25, M+1.25, 10.2, 12.0, .2, .6, STO); oval(f, M, 12.0, 1.0, .7, .55, STO); oval(f, M, 11.1, .72, .72, .62, (.93, .92, .86), 24)
    box(f, M-.035, M+.035, 11.1, 11.65, .66, .7, DARKW); box(f, M, M+.42, 11.07, 11.14, .66, .7, DARKW); knob(f, M, 12.6, .45, .2)
    for m in (-1, 1): oval(f, M+m*1.6, 10.55, .55, .35, .45, STO); knob(f, M+m*4.5, 10.15, .35, .26)
    arms(f, M, 5.0, .55)
    # the name and the door
    box(f, M-3.3, M+3.3, 4.05, 4.95, .05, .5, STO); lettering(f, 'VI. VÁSÁRCSARNOK.', M, 4.27, .48, DARKW, .52)
    cornice(F(f(0, 0, .05)[::2], f.d), M-5.0, M+5.0, 4.95, .7)
    arch(f, M, 0, 4.0, 3.95, DARKW, .09, .55, (RED, STO), .4, rise=1.6); box(f, M-2.0, M+2.0, 2.4, 2.55, .09, .25, WOOD); [box(f, M+u-.05, M+u+.05, 0, 2.4, .09, .2, WOOD) for u in (-1.3, 0, 1.3)]
    for m in (-1, 1): arch(f, M+m*3.85, 1.1, 1.3, 2.6, GL, .09, .22, (RED, STO), .2, nv=1, nh=3, sill=True)
    pediment(f, M-W-.6, M+W+.6, 14.5, 3.4, .55, .06, 1.2)
    bricks(f, M-6, M+6, 14.5, 15.6, .075, 4, 1)
    # the high nave behind: brick walls with wide windows, a zinc roof with a glass ridge, the far gable
    for m in (-1, 1):
        p = f(M+m*W, 0, -D if m < 0 else -1.2); w = F((p[0], p[2]), f.o*(1 if m < 0 else -1))
        bricks(w, 0, D-1.2, H-.1, 14.4, 0., 6, 1); cornice(w, 0, D-1.2, 13.95, .3, False)
        for u in np.arange(3.2, D-4, 4.6): arch(w, u, 10.2, 3.2, 3.2, GL, .04, .25, (RED,), .14, nv=3, nh=1, bar=BLUE2, rise=1.0)
    saddle(f, M-W-.7, M+W+.7, -1.5, -D+1.3, 14.45, 4.0); saddle(f, M-1.7, M+1.7, -7, -D+7, 17.7, 1.3, GL, 1.4)
    p = f(M+W, 0, -D); bk = F((p[0], p[2]), -f.d)
    bricks(bk, 0, 2*W, H-.1, 14.4); arch(bk, W, 9.8, 8.6, 5.6, GL, .05, .5, (RED, STO), .2, nv=7, nh=3, bar=BLUE2); pediment(bk, -.6, 2*W+.6, 14.4, 3.6, .3, .02, .6)
    save('hall_batthyany', [(eye(f, M+3, 52, 14), eye(f, M, 0, 9)), (eye(f, L+22, 26, 9), eye(f, L-8, -8, 6)), (eye(f, M+2, 17, 3), eye(f, M, 0, 9))], (float(a[0]), float(a[1])))


def eye(f, u, e, h): p = f(u, 0, e); return (p[0], p[2], h)


# ------------------------------------------------------------------------------------------------ Rákóczi tér
def rakoczi():
    a, b = A((1351.7, 551.3)), A((1326.2, 480.1)); front = F(a, b-a); L = float(np.linalg.norm(b-a)); M, D = L/2, 71.
    p = front(L, 0, -D); back = F((p[0], p[2]), -front.d)

    def end(f):
        W = 11.
        # the middle: a great glazed arch in yellow brick over the iron doors
        for m in (-1, 1):
            u0, u1 = sorted((M+m*4.9, M+m*8.0)); box(f, u0, u1, 0, 13.4, -5, .9, YEL); bricks(f, u0, u1, .8, 13.4, .92, 0); box(f, u0, u1, 0, .8, .9, 1.05, STO2)
            for yy in (2.2, 3.0, 3.8, 4.6, 6.3): bricks(f, u0, u1, yy, yy+.34, .94, 1, 1)
            g = F(f(0, 0, .9)[::2], f.d); cornice(g, u0, u1, 7.6, .45, False); cornice(g, u0, u1, 13.4, .65)
            u0, u1 = sorted((M+m*8.0, M+m*W)); box(f, u0, u1, 0, 13.4, -5, .4, YEL); bricks(f, u0, u1, .8, 13.4, .42, 8, 2)
        box(f, M-4.9, M+4.9, 13.0, 14.0, -5, .2, YEL); box(f, M-4.9, M+4.9, 7.5, 13.0, -5, -.2, YEL)
        arch(f, M, 7.2, 9.4, 7.2, GL, .22, .55, (PALEY, RED), .5, nv=11, nh=6, bar=BLUE2, rise=3.0, n=36)
        for i in range(36):
            q = lambda r, t: (M+r*math.cos(t), 11.4+(r-1.7)*math.sin(t))
            t0, t1 = math.pi*i/36, math.pi*(i+1)/36
            sq4(f(*q(5.35, t0), .95), f(*q(5.75, t0), .95), f(*q(5.75, t1), .95), f(*q(5.35, t1), .95), STO if i % 2 else RED)
        for u in (-1.6, 1.6): box(f, M+u-.11, M+u+.11, 7.2, 14.0, .25, .36, BLUE)
        box(f, M-.4, M+.4, 14.2, 15.5, .2, .75, STO)
        # the blue iron front: sign, lattice lights, three doors
        box(f, M-4.9, M+4.9, 3.9, 7.3, -.4, .35, BLUE)
        for yy, hh, o in ((3.9, .2, .5), (5.55, .18, .5), (6.45, .14, .48), (7.2, .22, .6)): box(f, M-5.0, M+5.0, yy, yy+hh, 0, o, BLUE2)
        box(f, M-2.9, M+2.9, 6.55, 7.2, .35, .46, BLUE); lettering(f, 'II.VÁSÁRCSARNOK.', M, 6.66, .42, DARKW, .48)
        for k in range(6):
            u = M+(k-2.5)*1.6; rect(f, u-.66, u+.66, 4.25, 5.5, (.62, .66, .66), .37)
            for s in (-1, 1): beam(f(u-.66*s, 4.25, .4), f(u+.66*s, 5.5, .4), .05, .05, BLUE2)
            oval(f, u, 4.87, .36, .36, .38, BLUE, 12); oval(f, u, 4.87, .27, .27, .4, (.62, .66, .66), 12); oval(f, u, 4.87, .09, .09, .43, BLUE2, 8)
        for u in np.arange(-4.8, 4.9, .6): oval(f, M+u, 6.05, .11, .11, .42, BLUE2, 8)
        rect(f, M-4.9, M+4.9, 0, 3.9, DARKW, .1)
        for u in (-4.75, -1.75, 1.75, 4.75): box(f, M+u-.17, M+u+.17, 0, 3.9, .1, .55, BLUE); box(f, M+u-.26, M+u+.26, 0, .5, .1, .66, BLUE2)
        for k in (-1, 0, 1):
            u = M+k*3.27
            if k == 0:
                for m in (-1, 1):
                    c = u+m*.78; box(f, c-.74, c+.74, 0, 1.45, .12, .3, BLUE); rect(f, c-.66, c+.66, 1.5, 3.8, GL, .2)
                    for s in (-1, 1): beam(f(c-.66*s, 1.5, .24), f(c+.66*s, 3.8, .24), .05, .05, BLUE); beam(f(c-.66*s, 2.65, .24), f(c, 3.8 if s > 0 else 1.5, .24), .05, .05, BLUE)
                    for du in (-.7, .7): box(f, c+du-.07, c+du+.07, 1.45, 3.9, .14, .34, BLUE)
            else:
                for du in (-.55, .55): box(f, u+du-.05, u+du+.05, 0, 3.9, .1, .2, WOOD)
                box(f, u-1.3, u+1.3, 3.0, 3.1, .1, .2, WOOD)
        oval(f, M, 7.85, .8, .7, .5, BLUE, 20); oval(f, M, 7.85, .5, .5, .58, (.93, .92, .86), 24)
        box(f, M-.03, M+.03, 7.85, 8.24, .63, .66, DARKW); box(f, M, M+.3, 7.82, 7.88, .63, .66, DARKW); knob(f, M, 8.4, .4, .16)
        for u in (-4.9, 4.9):      # two lanterns on brackets
            x, y, z = f(M+u*1.04, 4.4, 1.35); beam(f(M+u*1.04, 4.9, .9), f(M+u*1.04, 4.9, 1.4), .07, .07, BLUE2); lathe((x, z), [(.06, y), (.22, y+.25), (.26, y+.45), (.1, y+.55), (0, y+.7)], 8, (.86, .80, .55))
        pediment(f, M-8.0, M+8.0, 14.0, 2.6, .9, .42, 1.2)
        box(f, M-8.0, M+8.0, 13.9, 14.4, -5, .3, YEL)
        for m in (-1, 1): box(f, M+m*W-.9 if m > 0 else M-W, M+W if m > 0 else M-W+.9, 13.4, 14.3, -.6, .5, STO); knob(f, M+m*(W-.45), 14.3, -.05, .3)
        # the two wings: two storeys of tall windows between brick piers
        for m in (-1, 1):
            u0, u1 = sorted((M+m*W, M+m*20.6)); box(f, u0, u1, 0, 9.0, -8, .25, YEL); bricks(f, u0, u1, .8, 9.0, .27, 0); box(f, u0, u1, 0, .8, .25, .45, STO2)
            for yy in (1.6, 2.4, 3.2): bricks(f, u0, u1, yy, yy+.26, .29, 1, 1)
            w = (u1-u0)/3
            for j in range(3):
                u = u0+w*(j+.5)
                for y0, y1, n in ((1.1, 4.1, 2), (5.0, 7.5, 2)):
                    box(f, u-1.15, u+1.15, y1, y1+.24, .25, .5, STO); box(f, u-1.15, u+1.15, y0-.2, y0, .25, .52, STO)
                    rect(f, u-1.02, u+1.02, y0, y1, GL, .32)
                    for du in (-1.04, -.34, .34, 1.04): box(f, u+du-.08, u+du+.08, y0, y1, .3, .44, STO)
                    for yy in np.linspace(y0, y1, 6)[1:-1]: box(f, u-1.0, u+1.0, yy-.025, yy+.025, .32, .37, DARKW)
                    box(f, u-1.0, u+1.0, y0+(y1-y0)*.68, y0+(y1-y0)*.68+.12, .3, .43, STO)
            for j in range(4): u = u0+w*j; box(f, max(u-.28, u0), min(u+.28, u1), .8, 8.2, .25, .48, PALEY if j in (0, 3) else YEL2)
            g = F(f(0, 0, .25)[::2], f.d); cornice(g, u0, u1, 4.35, .35, False); frieze(g, u0, u1, 7.75)
            box(f, u0, u1, 9.05, 9.3, -.1, .55, STO)
            k = int((u1-u0)/.55)
            for j in range(k): u = u0+(u1-u0)*(j+.5)/k; box(f, u-.11, u+.11, 9.3, 10.0, .12, .36, YEL)
            box(f, u0, u1, 10.0, 10.2, .05, .48, STO)
            e = M+m*20.2; box(f, e-.42, e+.42, 9.0, 10.5, -.2, .6, YEL); box(f, e-.52, e+.52, 10.5, 10.7, -.3, .7, STO); knob(f, e, 10.7, .2, .3)
    end(front); end(back)

    # the nave from end to end, the lower roofs of the aisles
    for m in (-1, 1):
        p = front(M+m*10, 0, -D+4.5 if m < 0 else -4.5); w = F((p[0], p[2]), front.o*(1 if m < 0 else -1)); n = D-9
        bricks(w, 0, n, 6, 12.4, 0., 0); cornice(w, 0, n, 11.95, .35)
        k = 11
        for j in range(k):
            u = (j+.5)*n/k; arch(w, u, 7.7, 3.7, 3.5, GL, .04, .25, (RED, PALEY), .14, nv=5, nh=2, bar=BLUE2, rise=.8); box(w, u+n/k/2-.3, u+n/k/2+.3, 6, 12.0, 0, .25, YEL2)
        u0, u1 = sorted((M+m*10, M+m*(L/2-1.5))); saddle(front, u0, u1, -15, -D+15, 6.45, 3.2)
        for e, s in ((-15, 1), (-D+15, -1)):      # their gables
            mid = (u0+u1)/2
            tri(front(u0, 6.4, e), front(mid, 9.65, e), front(u1, 6.4, e), YEL) if s > 0 else tri(front(u1, 6.4, e), front(mid, 9.65, e), front(u0, 6.4, e), YEL)
    saddle(front, M-10.8, M+10.8, -1.9, -D+1.9, 12.5, 4.5); saddle(front, M-1.7, M+1.7, -8, -D+8, 16.8, 1.1, GL, 1.4)
    save('hall_rakoczi', [(eye(front, M-4, 58, 16), eye(front, M, 0, 7)), (eye(front, M+1, 19, 3), eye(front, M, 0, 8)), (eye(front, M+45, 40, 30), eye(front, M, -25, 6))], (float(a[0]), float(a[1])))


batthyany()
stone.V.clear(); stone.C.clear()
rakoczi()

"""Stonework for the landmarks modelled in Blender (bastion.py, matthias.py): laid walls, arches, windows, towers,
gables, parapets, stairs. Coordinates are the city's (x east, z south) with h the height; colours are per face."""
import math, random, sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

random.seed(5)
STONE, TRIM, SHADE, ROOF, FLOOR = (.80, .755, .66), (.85, .81, .725), (.67, .62, .53), (.775, .735, .65), (.66, .63, .56)
GLASS, IRON = (.05, .115, .125), (.10, .11, .11)      # GLASS is the city's window colour, the shader lets it mirror the sky
TAU = 2*math.pi
V, C = [], []


def jit(c, a=.025):
    k = 1+random.uniform(-a, a); return (c[0]*k, c[1]*k, c[2]*k*(1+random.uniform(-a, a)*.4))


def tri(a, b, c, col):
    V.extend((a, b, c)); C.append(col)


def quad(a, b, c, d, col, out=None):
    """corners in order round the face; out: a direction the face looks to"""
    if out is not None:
        u, v = np.subtract(b, a), np.subtract(d, a)
        n = np.cross(u, v)
        if np.linalg.norm(n) < 1e-9: n = np.cross(np.subtract(c, a), v)
        if np.dot(n, out) > 0: b, d = d, b      # Godot counts clockwise as front
    tri(a, b, c, col); tri(a, c, d, col)


def P(x, h, z): return (float(x), float(h), float(z))


def box(c, d, h0, h1, w, t, col, top=True):
    """w along the direction d, t across, from h0 to h1 round c"""
    d = np.array(d, float)/np.linalg.norm(d); n = np.array((-d[1], d[0])); c = np.array(c, float)
    K = [c+d*s*w/2+n*u*t/2 for s, u in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        a, b = K[i], K[(i+1) % 4]; m = (a+b)/2-c
        quad(P(a[0], h0, a[1]), P(b[0], h0, b[1]), P(b[0], h1, b[1]), P(a[0], h1, a[1]), col, (m[0], 0, m[1]))
    if top: quad(*[P(k[0], h1, k[1]) for k in K], col, (0, 1, 0))


def lathe(c, profile, n=32, col=STONE, a0=0.0, a1=TAU, jitter=.022, cap=True):
    """profile: [(radius, height), ...] from the foot upwards"""
    x, z = c
    for (r0, h0), (r1, h1) in zip(profile, profile[1:]):
        for i in range(n):
            t0, t1 = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n; u0 = (math.cos(t0), math.sin(t0)); u1 = (math.cos(t1), math.sin(t1)); tm = (t0+t1)/2
            flat = abs(h1-h0) < 1e-6
            out = (0, 1 if r1 < r0 else -1, 0) if flat else (math.cos(tm), (r0-r1)/(h1-h0), math.sin(tm))
            a, b = P(x+u0[0]*r0, h0, z+u0[1]*r0), P(x+u1[0]*r0, h0, z+u1[1]*r0); e, f = P(x+u1[0]*r1, h1, z+u1[1]*r1), P(x+u0[0]*r1, h1, z+u0[1]*r1)
            cl = jit(col, jitter)
            if r1 < .02: quad(a, b, e, e, cl, out)
            else: quad(a, b, e, f, cl, out)


def courses(c, r, h0, h1, n, col=STONE, step=.55):
    """a round wall of laid blocks"""
    k = max(int((h1-h0)/step+.5), 1)
    for i in range(k): lathe(c, [(r, h0+(h1-h0)*i/k), (r, h0+(h1-h0)*(i+1)/k)], n, col, jitter=.04)


def moulding(c, r, h, out=.28, th=.45, n=32, col=TRIM):
    lathe(c, [(r, h), (r+out*.5, h+th*.25), (r+out*.5, h+th*.4), (r+out, h+th*.65), (r+out, h+th), (r, h+th)], n, col)


def flat_arch(c, d, o, w, sill, spring, col, proud, seg=8):
    """a round-headed panel on a wall, looking to o"""
    c = np.array(c, float)+np.array(o, float)*proud; d = np.array(d, float); r = w/2
    pts = [(-r, sill), (r, sill)]+[(r*math.cos(math.pi*i/seg), spring+r*math.sin(math.pi*i/seg)) for i in range(seg+1)]
    mid = P(c[0], (sill+spring)/2, c[1])
    for (a, ha), (b, hb) in zip(pts, pts[1:]+pts[:1]):
        p, q = c+d*a, c+d*b
        quad(mid, P(p[0], ha, p[1]), P(q[0], hb, q[1]), P(q[0], hb, q[1]), col, (o[0], 0, o[1]))


def archivolt(c, d, o, w, spring, th, proud, col=TRIM, seg=10):
    c = np.array(c, float); d = np.array(d, float); o = np.array(o, float); r = w/2
    for i in range(seg):
        t0, t1 = math.pi*i/seg, math.pi*(i+1)/seg
        def at(rad, t, e): p = c+d*rad*math.cos(t)+o*e; return P(p[0], spring+rad*math.sin(t), p[1])
        quad(at(r, t0, proud), at(r+th, t0, proud), at(r+th, t1, proud), at(r, t1, proud), jit(col), (o[0], 0, o[1]))
        tm = (t0+t1)/2; up = (d[0]*math.cos(tm), math.sin(tm), d[1]*math.cos(tm))
        quad(at(r+th, t0, 0), at(r+th, t0, proud), at(r+th, t1, proud), at(r+th, t1, 0), col, up)


def window(c, d, o, w, sill, h, proud=.05, trim=True):
    spring = sill+h-w/2
    flat_arch(c, d, o, w, sill, spring, GLASS, proud)
    if trim:
        archivolt(c, d, o, w, spring, w*.22, proud+.1)
        for s in (-1, 1): p = np.array(c)+np.array(d)*s*w*.61+np.array(o)*(proud+.04); box(p, d, sill, spring, w*.22, .12, TRIM)
        p = np.array(c)+np.array(o)*(proud+.06); box(p, d, sill-.2, sill, w*1.6, .28, TRIM)


def on_round(c, r, t):
    u = np.array((math.cos(t), math.sin(t))); return np.array(c)+u*r, np.array((-u[1], u[0])), u


def ring_windows(c, r, n, w, sill, h, a0=0.0, a1=TAU, trim=True):
    for i in range(n):
        t = a0+(a1-a0)*(i+.5)/n; p, d, o = on_round(c, r, t); window(p, d, o, w, sill, h, .06, trim)


def corbels(c, r, h, n):
    """the frieze of little arches under a cornice"""
    for i in range(n):
        t = TAU*(i+.5)/n; p, d, o = on_round(c, r, t); w = TAU*r/n
        flat_arch(p, d, o, w*.7, h-.5, h-.28, SHADE, .05, 4); q = np.array(c)+o*(r+.14)
        p2, _, _ = on_round(c, r+.13, t+math.pi/n); box(p2, d, h-.55, h-.1, w*.22, .3, TRIM, False)


def parapet(c, r, h, n, hh=1.05, a0=0.0, a1=TAU):
    lathe(c, [(r, h), (r, h+hh)], n*2, STONE, a0, a1, .04); lathe(c, [(r-.35, h+hh), (r-.35, h)], n*2, SHADE, a0, a1)
    lathe(c, [(r+.02, h+hh), (r+.12, h+hh+.06), (r+.12, h+hh+.22), (r-.42, h+hh+.22), (r-.42, h+hh)], n*2, TRIM, a0, a1)
    for i in range(n):
        t = a0+(a1-a0)*(i+.5)/n; p, d, o = on_round(c, r, t); window(p, d, o, .22, h+.3, .55, .03, False)


def finial(c, h, s=1.0):
    lathe(c, [(.16*s, h-.3*s), (.12*s, h+.25*s), (.34*s, h+.45*s), (.34*s, h+.62*s), (.11*s, h+.8*s), (.09*s, h+1.05*s), (.22*s, h+1.2*s), (.0, h+1.55*s)], 8, TRIM)


def cone(c, r, h, height, n=40, slits=True):
    k = max(int(height/.6), 4)
    for i in range(k):
        f0, f1 = i/k, (i+1)/k
        lathe(c, [(r*(1-f0)+.14*f0, h+height*f0), (r*(1-f1)+.14*f1, h+height*f1)], n, ROOF, jitter=.045)
    if slits:
        for f, m, off in ((.45, 3, .3), (.68, 4, .9)):
            for i in range(m):
                t = TAU*i/m+off; rr = r*(1-f)+.14*f; p, d, o = on_round(c, rr+.03, t); box(p, d, h+height*f, h+height*f+.7, .16, .1, GLASS, False)


def gable(c, r, t, h, w, height):
    """a dormer at the foot of a cone: gabled front with a window"""
    p, d, o = on_round(c, r, t); d3 = (o[0], 0, o[1])
    def at(a, y, e): q = p+d*a+o*e; return P(q[0], y, q[1])
    wall = height*.45
    quad(at(-w/2, h, .15), at(w/2, h, .15), at(w/2, h+wall, .15), at(-w/2, h+wall, .15), jit(STONE), d3)
    quad(at(-w/2, h+wall, .15), at(w/2, h+wall, .15), at(0, h+height, .15), at(0, h+height, .15), jit(STONE), d3)
    for s in (-1, 1):
        quad(at(s*w/2, h, .15), at(s*w/2, h+wall, .15), at(s*w/2, h+wall, -r*.45), at(s*w/2, h, -r*.45), STONE, (d[0]*s, 0, d[1]*s))
        quad(at(s*w*.62, h+wall-.12, .3), at(0, h+height+.15, .3), at(0, h+height+.15, -r*.62), at(s*w*.62, h+wall-.12, -r*.45), TRIM, (d[0]*s, .8, d[1]*s))
        quad(at(s*w*.62, h+wall-.12, .3), at(0, h+height+.15, .3), at(0, h+height-.12, .3), at(s*w*.5, h+wall-.12, .3), TRIM, d3)
    window(p+o*.15, d, o, w*.36, h+.3, wall+w*.12, .04, False)
    archivolt(p+o*.15, d, o, w*.36, h+.3+wall+w*.12-w*.18, w*.09, .1)
    q = p+o*.05; finial((q[0], q[1]), h+height+.2, .42)


def pinnacle(x, z, h, s=.5, hh=1.3):
    box((x, z), (1, 0), h, h+hh*.55, s, s, TRIM); lathe((x, z), [(s*.72, h+hh*.55), (0.0, h+hh*1.3)], 4, TRIM, math.pi/4, TAU+math.pi/4)


def round_tower(c, r, body, height, windows=8, dormers=4, tiers=()):
    """a plain tower: plinth, windows, cornice, dormers, cone"""
    courses(c, r, -14, body, 36)
    lathe(c, [(r+.45, -14), (r+.45, .9), (r, 1.4)], 36, SHADE)
    moulding(c, r, 4.55, .2, .35, 36)
    ring_windows(c, r, windows, r*.26, 1.8, 1.9)
    ring_windows(c, r, windows, r*.24, body-2.9, 2.0)
    corbels(c, r, body, max(int(r*8), 16)); moulding(c, r, body, .45, .6, 36)
    parapet(c, r+.3, body+.6, max(int(r*5), 12), .75)
    cr = r*.92; courses(c, cr-.45, body+.6, body+1.9, 32)
    cone(c, cr, body+1.9, height)
    for i in range(dormers): gable(c, cr*.93, TAU*(i+.25)/dormers, body+1.5, r*.55, r*.95)
    finial(c, body+1.9+height, .9)


def seg_wall(a, b, h0, h1, out, col=STONE, block=1.3, course=.5):
    """a face of laid blocks from a to b"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a)
    if L < .05 or h1-h0 < .02: return
    d = (b-a)/L; k = max(int((h1-h0)/course+.5), 1)
    for i in range(k):
        y0, y1 = h0+(h1-h0)*i/k, h0+(h1-h0)*(i+1)/k; s = 0.0; first = True
        while s < L-1e-6:
            e = min(s+(block*.5 if first and i % 2 else block), L); first = False
            if L-e < .25: e = L
            p, q = a+d*s, a+d*e
            quad(P(p[0], y0, p[1]), P(q[0], y0, q[1]), P(q[0], y1, q[1]), P(p[0], y1, p[1]), jit(col, .045), (out[0], 0, out[1])); s = e


def column(p, h0, h1, r=.17):
    lathe((p[0], p[1]), [(r*1.8, h0), (r*1.8, h0+.16), (r*1.15, h0+.3), (r, h0+.45), (r*.88, h1-.45), (r*1.1, h1-.36), (r*1.75, h1-.12)], 10, TRIM)
    box(p, (1, 0), h1-.12, h1, r*3.9, r*3.9, TRIM)


def arcade_bay(a, b, o, floor, top, thick=.65):
    """one bay of the gallery: two round arches on a colonette inside a great arch, open to both sides"""
    a, b, o = np.array(a, float), np.array(b, float), np.array(o, float); L = np.linalg.norm(b-a); d = (b-a)/L
    pier = .7; w = L-pier; spring = min(floor+2.7, top-.5-min(w/2, 1.7)); R = w/2; rise = min(R, top-spring-.35); mid = (a+b)/2
    seg = 12
    for e, face in ((0.0, o), (-thick, -o)):
        f = lambda s: a+d*s+o*e
        seg_wall(f(0), f(pier/2), floor, spring, face, block=.9); seg_wall(f(L-pier/2), f(L), floor, spring, face, block=.9)
        seg_wall(f(0), f(pier/2), spring, top, face); seg_wall(f(L-pier/2), f(L), spring, top, face)
        for i in range(seg):
            t0, t1 = math.pi-math.pi*i/seg, math.pi-math.pi*(i+1)/seg
            s0, s1 = L/2+R*math.cos(t0), L/2+R*math.cos(t1); p, q = f(s0), f(s1)
            quad(P(p[0], spring+rise*math.sin(t0), p[1]), P(q[0], spring+rise*math.sin(t1), q[1]), P(q[0], top, q[1]), P(p[0], top, p[1]), jit(STONE), (face[0], 0, face[1]))
    for i in range(seg):      # the underside of the arch
        t0, t1 = math.pi-math.pi*i/seg, math.pi-math.pi*(i+1)/seg
        p, q = a+d*(L/2+R*math.cos(t0)), a+d*(L/2+R*math.cos(t1)); tm = (t0+t1)/2
        quad(P(p[0], spring+rise*math.sin(t0), p[1]), P(q[0], spring+rise*math.sin(t1), q[1]), P(*(q-o*thick)[:1], spring+rise*math.sin(t1), (q-o*thick)[1]), P((p-o*thick)[0], spring+rise*math.sin(t0), (p-o*thick)[1]), SHADE, (-d[0]*math.cos(tm), -math.sin(tm), -d[1]*math.cos(tm)))
    for s, sign in ((pier/2, 1), (L-pier/2, -1)):
        p = a+d*s; quad(P(p[0], floor, p[1]), P((p-o*thick)[0], floor, (p-o*thick)[1]), P((p-o*thick)[0], spring, (p-o*thick)[1]), P(p[0], spring, p[1]), SHADE, (d[0]*sign, 0, d[1]*sign))
        column(p+d*sign*.14-o*.05, floor, spring, .16)
    if w > 2.4:      # two little arches on a colonette, with a round eye above
        column(mid-o*thick/2, floor, spring-.05, .15)
        for s in (-1, 1):
            c = mid+d*s*R/2-o*thick/2
            for side in (o, -o): archivolt(c, d, side, R*.78, spring-.05, .2, .14, TRIM, 8)
        for side in (o, -o):
            c = mid-o*thick/2+side*.14
            for i in range(14):
                t0, t1 = TAU*i/14, TAU*(i+1)/14
                def at(r, t): q = c+d*r*math.cos(t); return P(q[0], spring+rise*.6+r*math.sin(t), q[1])
                quad(at(R*.15, t0), at(R*.27, t0), at(R*.27, t1), at(R*.15, t1), TRIM, (side[0], 0, side[1]))
    for side, e in ((o, 0.0), (-o, -thick)): archivolt(mid+o*e, d, side, w, spring, .24, .1 if rise >= R-.01 else .02) if rise >= R-.01 else None


def cornice(a, b, o, h, out=.28, th=.4):
    a, b, o = np.array(a, float), np.array(b, float), np.array(o, float); d = b-a; L = np.linalg.norm(d); d /= L
    box((a+b)/2+o*(out/2-.05), d, h, h+th, L+out, out+.1, TRIM)
    n = int(L/.55)
    for i in range(n): p = a+d*(i+.5)*L/n+o*.08; box(p, d, h-.22, h, .22, .18, TRIM, False)


def crenels(a, b, o, h, hh=1.0):
    a, b, o = np.array(a, float), np.array(b, float), np.array(o, float); d = b-a; L = np.linalg.norm(d); d /= L
    seg_wall(a, b, h, h+hh, o); seg_wall(a-o*.35, b-o*.35, h, h+hh, -o, SHADE)
    box((a+b)/2-o*.175, d, h+hh, h+hh+.18, L, .55, TRIM)
    n = max(int(L/1.25), 1)
    for i in range(n): p = a+d*(i+.5)*L/n+o*.02; window(p, d, o, .24, h+.25, .55, .02, False)


def floor_poly(pts, h, col=FLOOR, up=1):
    loop = [Vector((x, z, 0)) for x, z in pts]
    for t in tessellate_polygon([loop]):
        a, b, c = [P(pts[i][0], h, pts[i][1]) for i in t]
        quad(a, b, c, c, col, (0, up, 0))


def flight(a, b, h0, h1, width, out):
    """steps from a up to b with a sloping balustrade pierced by rings on the side out"""
    a, b, o = np.array(a, float), np.array(b, float), np.array(out, float); d = b-a; L = np.linalg.norm(d); d /= L
    o = o-d*np.dot(o, d); o /= np.linalg.norm(o)
    n = max(int((h1-h0)/.22), 1)
    for i in range(n): p = a+d*(i+.5)*L/n-o*width/2; box(p, d, h0-.3 if h0 > .1 else 0, h0+(h1-h0)*(i+1)/n, L/n+.02, width, FLOOR if i % 2 else STONE)
    k = max(int(L/.8), 1)
    for i in range(k):
        s0, s1 = L*i/k, L*(i+1)/k; y0, y1 = h0+(h1-h0)*i/k, h0+(h1-h0)*(i+1)/k; p, q = a+d*s0, a+d*s1
        quad(P(p[0], 0, p[1]), P(q[0], 0, q[1]), P(q[0], y1+1.05, q[1]), P(p[0], y0+1.05, p[1]), jit(STONE, .04), (o[0], 0, o[1]))
        quad(P((p-o*.3)[0], y0, (p-o*.3)[1]), P((q-o*.3)[0], y1, (q-o*.3)[1]), P((q-o*.3)[0], y1+1.05, (q-o*.3)[1]), P((p-o*.3)[0], y0+1.05, (p-o*.3)[1]), SHADE, (-o[0], 0, -o[1]))
        quad(P((p+o*.12)[0], y0+1.05, (p+o*.12)[1]), P((q+o*.12)[0], y1+1.05, (q+o*.12)[1]), P((q-o*.42)[0], y1+1.05, (q-o*.42)[1]), P((p-o*.42)[0], y0+1.05, (p-o*.42)[1]), TRIM, (0, 1, 0))
        quad(P((p+o*.12)[0], y0+.9, (p+o*.12)[1]), P((q+o*.12)[0], y1+.9, (q+o*.12)[1]), P((q+o*.12)[0], y1+1.05, (q+o*.12)[1]), P((p+o*.12)[0], y0+1.05, (p+o*.12)[1]), TRIM, (o[0], 0, o[1]))
    k = max(int(L/1.5), 1)
    for i in range(k):      # round openings
        s = L*(i+.5)/k; y = h0+(h1-h0)*(i+.5)/k+.45; p = a+d*s+o*.04
        for j in range(12):
            t0, t1 = TAU*j/12, TAU*(j+1)/12
            def at(r, t, e=0.0): q = p+d*r*math.cos(t)+o*e; return P(q[0], y+r*math.sin(t), q[1])
            quad(at(0, 0), at(.24, t0), at(.24, t1), at(.24, t1), GLASS, (o[0], 0, o[1]))
            quad(at(.24, t0, .05), at(.36, t0, .05), at(.36, t1, .05), at(.24, t1, .05), TRIM, (o[0], 0, o[1]))
    for p, y in ((a, h0), (b, h1)):
        box(p-o*.15, d, 0, y+1.35, .6, .6, TRIM); pinnacle(*(p-o*.15), y+1.35, .4, .6)


def lamp(x, z, h):
    lathe((x, z), [(.2, h), (.09, h+.5), (.06, h+2.6), (.1, h+2.7)], 8, IRON)
    lathe((x, z), [(.1, h+2.7), (.24, h+3.25), (.3, h+3.3), (.05, h+3.6), (0, h+3.8)], 6, IRON)
    lathe((x, z), [(.17, h+2.82), (.22, h+3.18)], 6, (.85, .78, .55))


class Wall:
    """a flat wall from a to b seen from the side o: u along it, h up, e out"""
    def __init__(s, a, b, o):
        s.a = np.array(a, float); s.L = float(np.hypot(*(np.subtract(b, a)))); s.d = (np.array(b)-s.a)/s.L; s.o = np.array(o, float)/np.linalg.norm(o)
    def __call__(s, u, h, e=0.0): p = s.a+s.d*u+s.o*e; return P(p[0], h, p[1])
    def rect(s, u0, u1, h0, h1, col, e=0.0): quad(s(u0, h0, e), s(u1, h0, e), s(u1, h1, e), s(u0, h1, e), col, (s.o[0], 0, s.o[1]))
    def slab(s, u0, u1, h0, h1, col, e):
        """a band standing e out of the wall"""
        s.rect(u0, u1, h0, h1, col, e)
        for h, sg in ((h0, -1), (h1, 1)): quad(s(u0, h), s(u1, h), s(u1, h, e), s(u0, h, e), col, (0, sg, 0))
        for u, sg in ((u0, -1), (u1, 1)): quad(s(u, h0), s(u, h0, e), s(u, h1, e), s(u, h1), col, (sg*s.d[0], 0, sg*s.d[1]))


def save(name, views=(), centre=(0, 0)):
    """writes models/<name>.npz; with "-- folder" after the script also pictures from views [(eye, to)] as (x, z, h)"""
    v = np.array(V, np.float32); col = (np.clip(np.array(C), 0, 1)*255+.5).astype(np.uint8)
    assert len(v) == 3*len(col)
    out = Path(__file__).resolve().parents[1]/f'budapest/models/{name}.npz'
    np.savez_compressed(out, v=v, f=np.arange(len(v), dtype=np.int32).reshape(-1, 3), c=col)
    print(name, len(col), 'triangles', round(out.stat().st_size/1e6, 2), 'MB')
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if not args: return
    bpy.ops.wm.read_factory_settings(use_empty=True); cx, cz = centre
    me = bpy.data.meshes.new('b'); me.from_pydata([(p[0]-cx, -(p[2]-cz), p[1]) for p in V], [], [(i, i+2, i+1) for i in range(0, len(V), 3)])
    at = me.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER')
    at.data.foreach_set('color', np.repeat(np.column_stack([col/255., np.ones(len(col))]), 3, 0).astype(np.float32).ravel())
    ob = bpy.data.objects.new('b', me); bpy.context.collection.objects.link(ob)
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x, sc.render.resolution_y = 1500, 950
    sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'VERTEX'; sh.show_shadows = True; sh.show_cavity = True; sh.show_backface_culling = True
    sc.display.light_direction = (.4, -.5, .75); sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('w'); sc.world.color = (.25, .42, .7)
    cam = bpy.data.cameras.new('c'); cam.lens = 40; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
    for i, (eye, to) in enumerate(views):
        e = Vector((eye[0]-cx, -(eye[1]-cz), eye[2])); t = Vector((to[0]-cx, -(to[1]-cz), to[2]))
        co.location = e; co.rotation_euler = (t-e).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = f'{args[0]}/{name}_{i}.png'; bpy.ops.render.render(write_still=True)

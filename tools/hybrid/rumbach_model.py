"""The Rumbach Street synagogue's street front: straightened photograph on a shallow relief (openings set back, cornices standing forward),
the two eight-sided towers with their bowls, lanterns and caps, the porch columns and the two tablets. Walls behind and the roof are the city's.
Run rumbach_flat.py first; writes tools/budapest/models/rumbach.npz (city x and z, height above the building's foot)."""
import math
import numpy as np
import atlas
from sheet_kit import Model, STONE, PLAIN, LIGHT

Q = atlas.config('rumbach')
BROWN, BEIGE, GREY, PALE, IRON, DARK, LEAD = (.55, .34, .27), (.72, .64, .48), (.52, .52, .50), (.80, .79, .74), (.14, .14, .15), (.10, .11, .12), (.34, .34, .33)
FE, L, TOWERS, TE, R = .45, 38.9, (12.65, 26.4), .15, .97


class Front(Model):
    @staticmethod
    def opening(o): return o['ring'] if 'ring' in o else Model.opening(o)


M = Front(atlas.Frame(Q['frame']), Q['sheets'])
K = lambda n: M.names.index(n)


def front(s0, s1, y1): M.panel('front', (s1, FE), (s0, FE), s1, s0, 0, y1)


def proud(s0, s1, h0, h1, e):
    """a cornice standing forward of the wall, with its underside, top and ends"""
    M.panel('proud', (s1, e), (s0, e), s1, s0, h0, h1, holes=False)
    M.quad((s1, e, h0), (s0, e, h0), (s0, FE-.05, h0), (s1, FE-.05, h0), BROWN, PLAIN)
    M.quad((s0, e, h1), (s1, e, h1), (s1, -.2, h1), (s0, -.2, h1), LEAD, PLAIN)
    for a, b in (((s0, FE-.05), (s0, e)), ((s1, e), (s1, FE-.05))): M.quad((*a, h0), (*b, h0), (*b, h1), (*a, h1), BROWN, PLAIN)


def wall(a, b, y0, y1, col=BEIGE, kind=STONE): M.quad((*a, y0), (*b, y0), (*b, y1), (*a, y1), col, kind)


front(0, 12.45, 17.85); front(12.45, 26.55, 20.4); front(26.55, L, 17.85)
wall((0, 0), (0, FE), 0, 17.85); wall((L, FE), (L, 0), 0, 17.85)
proud(0, 12.45, 17.85, 19.45, .8); proud(26.55, L, 17.85, 19.45, .8); proud(12.45, 26.55, 20.4, 22.3, .85); proud(0, L, 7.75, 8.8, .7)
for s0, s1 in ((0, 11.6), (27.5, L)):      # the little battlements of the wings, and the back of their parapet
    for s in np.arange(s0+.3, s1-.2, .6): M.box((s, .66), (1, 0), 19.45, 19.8, .25, .2, BROWN, PLAIN)
    wall((s1, -.2), (s0, -.2), 17.5, 19.45)
# the raised middle
a, b = 12.9, 26.1
wall((a, -3), (a, FE), 17.5, 22.2); wall((b, FE), (b, -3), 17.5, 22.2); wall((b, -3), (a, -3), 17.5, 22.2)
M.quad((a, FE, 22.2), (b, FE, 22.2), (b, -3, 22.2), (a, -3, 22.2), LEAD, PLAIN)


def tower(s, name):
    A = [math.pi/8+i*math.pi/4 for i in range(9)]; P = [(s+R*math.cos(t), TE+R*math.sin(t)) for t in A]
    for i in range(8):
        p, q = P[i], P[i+1]; side = abs(math.cos((A[i]+A[i+1])/2)) > .9      # the sides show the drawing as seen from their own side
        u = [s+(x[1]-TE)*.9 if side else x[0] for x in (p, q)]
        M.quad((*p, 0), (*q, 0), (*q, 22.4), (*p, 22.4), LIGHT, K(name), ((u[0], 0), (u[1], 0), (u[1], 22.4), (u[0], 22.4)))
    c = (s, TE)
    for h, t in ((8.3, .5), (19.35, .3), (21.65, .3)): M.lathe(c, [(R-.02, h-t), (R+.2, h), (R+.2, h+.18), (R-.02, h+.3)], 8, BROWN, PLAIN)
    M.lathe(c, [(R-.1, 22.2), (R, 22.45), (1.3, 23.35), (1.36, 23.55), (.7, 23.56)], 16, GREY, PLAIN)
    skin = lambda t, f: (s+(1.015+.3*f)*math.cos(t), TE+(1.015+.3*f)*math.sin(t), 22.45+.9*f)
    for i in range(16):      # the ribs of the bowl, crossing on its face
        for turn in (1, -1):
            for f in range(4): M.bar(skin(i*math.pi/8+turn*f*.11, f/4), skin(i*math.pi/8+turn*(f+1)*.11, (f+1)/4), .045, PALE)
    ring = [(s+1.3*math.cos(i*math.pi/8), TE+1.3*math.sin(i*math.pi/8)) for i in range(17)]
    for p, q in zip(ring, ring[1:]): M.bar((*p, 24.45), (*q, 24.45), .06, IRON); M.bar((*p, 23.55), (*p, 24.5), .045, IRON)
    M.lathe(c, [(.75, 23.55), (.75, 25.75), (.9, 25.85), (.9, 26.0), (.66, 26.05), (.55, 26.45), (.28, 26.75), (.09, 26.9), (.03, 27.35)], 8, PALE, PLAIN)
    for i in range(8):      # arched openings of the lantern
        t = i*math.pi/4; n = np.array((math.cos(t), math.sin(t))); d = np.array((-math.sin(t), math.cos(t))); o = np.array(c)+n*(.75*math.cos(math.pi/8)+.012)
        ring = M.opening(dict(u=0, w=.34, h=(23.75, 24.85, 25.15)))
        for j in range(1, len(ring)-1): M.tri([(*(o+d*u), h) for u, h in (ring[0], ring[j], ring[j+1])], DARK, PLAIN)


for s, n in zip(TOWERS, ('towerl', 'towerr')): tower(s, n)
for s in (15.15, 17.75, 18.2, 20.85, 21.3, 23.9):      # the porch's columns
    M.lathe((s, FE+.14), [(.2, 0), (.2, .8), (.13, .9), (.12, 4.35), (.16, 4.45), (.13, 4.55), (.23, 4.85), (.23, 4.95), (0, 4.95)], 10, BEIGE, PLAIN)
for d, h in ((.75, .17), (.4, .34)): M.box((19.5, FE+d/2), (1, 0), 0, h, 9.0, d, GREY, PLAIN)
M.box((19.58, .65), (1, 0), 22.2, 22.45, 2.0, .35, BEIGE, PLAIN)      # the tablets on their step
for s0, s1 in ((18.72, 19.57), (19.59, 20.44)):
    c, r = (s0+s1)/2, (s1-s0)/2; ring = [(s0, 22.45), (s1, 22.45)]+[(c+r*math.cos(t), 23.95-r+r*math.sin(t)) for t in np.linspace(0, math.pi, 13)]
    for j in range(1, len(ring)-1):
        p = (ring[0], ring[j], ring[j+1]); M.tri([(u, .8, h) for u, h in p], LIGHT, K('tablet'), p); M.tri([(u, .55, h) for u, h in p[::-1]], PALE, PLAIN)
    for (u, h), (v, g) in zip(ring, ring[1:]+ring[:1]): M.quad((u, .8, h), (v, .8, g), (v, .55, g), (u, .55, h), PALE, PLAIN)

M.save(atlas.ROOT/'tools/budapest/models/rumbach.npz')

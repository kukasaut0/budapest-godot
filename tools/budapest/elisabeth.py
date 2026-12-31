"""Elisabeth Bridge. Called by build_data.py for its deck: pylons (tools/blender/elisabeth.py), cables, hangers, railing,
piers and the Pest anchor block. Published: main span 290 m, side spans 44.3 m. Mapped: the deck, which widens round the
pylons. The pylons stand at the two river edges. From photographs: side spans without hangers, cables almost down to the
road at midspan. Guessed: cable spacing, girder depth, the piers and the anchor block."""
from pathlib import Path
import numpy as np, shapely
from shapely.geometry import LineString, Polygon

WHITE, SHADE, STONE, CAP = (.86, .87, .87), (.55, .57, .58), (.62, .56, .46), (.70, .66, .58)
CZ, SADDLE, SIDE, PIER = 11.4, 36.3, 44.3, 3.2      # cables beside the axis, their height over the road, side span, top of the piers over the water


def middle(d, ax, nrm):
    """the deck's own middle line: the outline's rectangle is askew because of the flared ends"""
    S, M = [], []
    for s in np.arange(60, min(d['L'], 330), 15):
        q = d['a']+ax*s; o = LineString([q-nrm*60, q+nrm*60]).intersection(d['poly'])
        if o.geom_type != 'LineString' or o.is_empty: continue
        v = np.array(o.coords)@nrm-q@nrm; S.append(s); M.append(v.mean())
    return np.polyfit(S, M, 1) if len(S) > 2 else (0., 0.)


def edge(d, g, xa, za, xb, zb, ya, yb):
    """the outer edge: white fascia and an open railing"""
    props, beam = g['props'], g['beam']
    p, q = np.array((xa, ya, za)), np.array((xb, yb, zb)); L = float(np.linalg.norm(q-p)); up = lambda h: np.array((0, h, 0))
    if L < .05: return True
    props.quad((xa, ya+.25, za), (xb, yb+.25, zb), (xb, yb-1.8, zb), (xa, ya-1.8, za), WHITE)
    beam(p+up(1.15), q+up(1.15), .12, .09, WHITE); beam(p+up(.4), q+up(.4), .06, .06, WHITE)
    n = max(round(L/.6), 1)
    for i in range(n):
        v = p+(q-p)*i/n; w = .1 if i % 4 == 0 else .045
        beam(v+up(.2), v+up(1.15), w, w, WHITE)
    return True


def draw(d, g, river):
    """g: build_data's names (props, beam, deck_y, cdt, ground)"""
    props, beam, deck_y = g['props'], g['beam'], g['deck_y']
    ax = (d['b']-d['a'])/d['L']; nrm = np.array([-ax[1], ax[0]]); k, m = middle(d, ax, nrm)
    wet = LineString([d['a'], d['b']]).intersection(river); wet = max(getattr(wet, 'geoms', [wet]), key=lambda q: q.length)
    cs = [float(np.dot(np.array(c)-d['a'], ax)) for c in wet.coords]; T = [min(cs), max(cs)]; A = [max(T[0]-SIDE, 1), min(T[1]+SIDE, d['L']-2)]
    def at(s, off, y): q = d['a']+ax*s+nrm*(off+k*s+m); return np.array((q[0], y, q[1]))
    dy = lambda s: deck_y(d, *(d['a']+ax*s))
    up = (nrm[0], 0, nrm[1])
    def block(s0, s1, half, y0, y1, col): beam(at((s0+s1)/2, 0, y0), at((s0+s1)/2, 0, y1), s1-s0, 2*half, col, up)

    with np.load(Path(__file__).with_name('models')/'elisabeth.npz') as f_: v, f, col = f_['v'].astype(float), f_['f'], f_['c']/255.
    for s in T:
        V = [tuple(at(s+x, z, dy(s)+(h if h >= 0 else h*(dy(s)-PIER)/10))) for x, h, z in v]
        for (a, b, c), cl in zip(f, col): props.tri(V[a], V[b], V[c], tuple(cl))
        # the stone pier in the edge of the river
        block(s-4.5, s+4.5, CZ+3.2, -4, PIER-.7, STONE); block(s-4.9, s+4.9, CZ+3.6, PIER-.7, PIER, CAP)

    # cables: straight back stays, the main cable a parabola down to 1.5 m over the road in the middle
    top = [dy(s)+SADDLE for s in T]; mid = sum(T)/2
    sag = (top[0]+top[1])/2-(dy(mid)+1.5)
    cable = lambda s: top[0]+(top[1]-top[0])*(s-T[0])/(T[1]-T[0])-sag*4*(s-T[0])*(T[1]-s)/(T[1]-T[0])**2
    for o in (-CZ, CZ):
        for i, s in enumerate(T):
            foot = at(A[i], o, dy(A[i])+.5); head = at(s, o, top[i])
            beam(foot, head, .62, .62, WHITE)
            for j in range(1, 5):      # the collars of the stay
                p = foot+(head-foot)*j/5; e = (head-foot)/np.linalg.norm(head-foot); beam(p-e*.35, p+e*.35, .8, .8, SHADE)
            sd = 1 if i == 0 else -1
            beam(at(A[i]-sd*1.1, o, dy(A[i])+.45), at(A[i]+sd*1.6, o, dy(A[i])+.45), 1.4, .9, WHITE)      # its shoe on the road
        S = np.linspace(T[0], T[1], 57)
        for s0, s1 in zip(S, S[1:]): beam(at(s0, o, cable(s0)), at(s1, o, cable(s1)), .66, .66, WHITE)
        for j in range(1, 28):
            s = T[0]+(T[1]-T[0])*j/28; y = cable(s)
            beam(at(s-.4, o, y), at(s+.4, o, y), .86, .86, SHADE)
            if y-dy(s) > 1.8:
                for e in (-.22, .22): beam(at(s+e, o, dy(s)), at(s+e, o, y), .09, .09, WHITE)

    # under the river span: the two stiffening girders and the floor beams that carry the walks
    S = np.linspace(T[0]+4.5, T[1]-4.5, 29)
    for s0, s1 in zip(S, S[1:]):
        for o in (-CZ+1.2, CZ-1.2): beam(at(s0, o, dy(s0)-2.5), at(s1, o, dy(s1)-2.5), .9, 1.5, WHITE)
        for o in (-1, 1): beam(at(s0, o*(CZ-1.2), dy(s0)-2.4), at(s0, o*13.6, dy(s0)-1.9), .35, .7, WHITE)
        beam(at(s0, -CZ+1.2, dy(s0)-2.2), at(s0, CZ-1.2, dy(s0)-2.2), .4, .8, SHADE)
    # the floor seen from below
    for i in range(int(d['L']//12)+1):
        s0, s1 = d['a']+ax*(i*12-(2 if i == 0 else 0)), d['a']+ax*((i+1)*12)
        cell = Polygon([s0-nrm*200, s1-nrm*200, s1+nrm*200, s0+nrm*200]).intersection(d['poly'])
        for t in g['cdt'](cell):
            a, b, c = [(x, deck_y(d, x, z)-1.75, z) for x, z in t]; props.tri(a, c, b, SHADE)

    # the Pest anchor block, between the quay streets and the ramp
    s0 = A[1]+.8; q = d['a']+ax*(s0+5)+nrm*(k*(s0+5)+m); y0 = g['far_ground'](*q)-1
    y1 = min(dy(s0), dy(s0+11))-1.9
    if y1-y0 > 1.5:
        h = y0
        while h < y1-.01:
            h1 = min(h+.75, y1); j = int((h-y0)/.75) % 2
            block(s0+.06*j, s0+11-.06*j, 12.6-.06*j, h, h1, tuple(c*(1-.05*j) for c in STONE)); h = h1

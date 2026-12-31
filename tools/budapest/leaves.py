"""Sprigs of leaves for the trees, one card for each kind of leaf, drawn by code: leaves of the true shape and size stand along twigs. The card is 72 cm wide on a street tree.
usage: leaves.py <data/tex>. Writes leaf7 to leaf13: lime, plane and maple, horse chestnut, pinnate (locust, ash), small triangular (poplar, birch), oval (cherry, shrubs), oak.
Mean colours are those of the photographed leaves on the older cards 0 to 2, which the hedges still use."""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
N, Z = 2048, 512; CM = N/72
lin = lambda a: np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)
srgb = lambda a: np.where(a <= .0031308, a*12.92, 1.055*np.clip(a, 0, None)**(1/2.4)-.055)


def blade(w, n=26, teeth=0., tn=9):      # outline from half widths w(t) along the length, with a toothed edge
    t = np.linspace(0, 1, n*2); h = np.array([w(x) for x in t])*(1+teeth*(np.abs((t*tn) % 1-.5)*2-.5)); return np.vstack([np.column_stack([t, h]), np.column_stack([t, -h])[::-1]])
def lobed(tips, depth, teeth):      # a hand of lobes: [(angle, length)], how deep the bays between them are
    P = []; T = sorted(tips)
    for (a, r), (b, q) in zip(T, T[1:]):
        for s in np.linspace(0, 1, 9)[:-1]:
            m = a+(b-a)*s; e = abs(2*s-1); rr = (r+(q-r)*s)*(1-depth*(1-e**1.5))*(1+teeth*(1 if int(s*8) % 2 else -1)); P.append((rr*math.cos(m), rr*math.sin(m)))
    a, r = T[-1]; P.append((r*math.cos(a), r*math.sin(a))); P.append((0., 0.)); return np.array(P)
HEART = blade(lambda t: .52*math.sin(math.pi*min(t*1.02, 1))**.62*(1.18-.62*t) if t > .02 else .12, teeth=.10, tn=14); OVAL = blade(lambda t: .27*math.sin(math.pi*t)**.8, teeth=.05); ROUND = blade(lambda t: .30*math.sin(math.pi*t)**.55)
DELTA = blade(lambda t: .46*min(t*5, 1)**.7*(1-t)**.85*1.12, teeth=.14, tn=10); OBOV = blade(lambda t: .30*math.sin(math.pi*t**1.45)**.8, teeth=.06, tn=12); OAKL = blade(lambda t: .30*math.sin(math.pi*t**1.15)**.7*(.72+.34*abs(math.sin(math.pi*(t*4.5+.2)))))
PLANE = lobed([(-1.95, .42), (-.98, .80), (0, 1.), (.98, .80), (1.95, .42)], .36, .05); MAPLE = lobed([(-2.0, .40), (-1.05, .84), (0, 1.), (1.05, .84), (2.0, .40)], .46, .07)


class Card:
    def __init__(s, seed): s.r = np.random.default_rng(seed); s.im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im); s.todo = []
    def leaf(s, shape, p, a, size, ribs=(), dark=1., stalk=.18):
        """one leaf at p, pointing to a, size in centimetres; tilted by lot, one half in shade along the rib"""
        r = s.r; L = size*CM*r.uniform(.72, 1.12); sq = r.uniform(.55, 1.)*(1 if r.random() < .5 else -1); bend = r.normal(0, .16); u = np.array((math.cos(a), math.sin(a))); v = np.array((-u[1], u[0]))
        def at(q): q = np.atleast_2d(q); x = q[:, 0]+stalk; y = q[:, 1]*sq+bend*x*x*.5; return [tuple(e) for e in p+(x[:, None]*u+y[:, None]*v)*L]
        k = dark*r.uniform(.80, 1.12); warm = r.uniform(-.05, .07); col = lambda f: tuple(int(max(min(c*f*k, 1), 0)*255) for c in (.43+warm, .57+warm*.4, .25))+(255,)
        s.d.line([tuple(p), at([[0, 0]])[0]], fill=col(.95), width=max(int(.20*CM), 1)); s.d.polygon(at(shape), fill=col(1.)); half = shape[shape[:, 1] <= 1e-6] if r.random() < .5 else shape[shape[:, 1] >= -1e-6]
        if len(half) > 3: s.d.polygon(at(np.vstack([half, [[half[:, 0].min(), 0], [half[:, 0].max(), 0]]]) if len(shape) < 30 else half), fill=col(.86))
        for q in ribs: s.d.line(at(np.array(q)), fill=col(1.17), width=max(int(.13*CM), 1), joint='curve')
    def twig(s, p, a, L, step, put, w=.45, wander=.10):
        """a twig from p in direction a, L cm long, a leaf every step cm to the left and right in turn; put(point, direction, place along the twig 0 to 1)"""
        q = np.array(p, float); n = max(int(L/step), 2); side = 1; P = [tuple(q)]
        for i in range(n):
            a += s.r.normal(0, wander); q = q+np.array((math.cos(a), math.sin(a)))*step*CM; P.append(tuple(q)); f = (i+1)/n; s.todo.append((s.r.random()+.35*f, put, q.copy(), a+side*s.r.uniform(.65, 1.25)*(1-.55*f**3), f)); side = -side
        s.todo.append((1.4, put, q.copy(), a, 1.)); s.d.line(P, fill=(92, 78, 52, 255), width=max(int(w*CM), 2), joint='curve')
    def sprig(s, arms, step, put, reach=33, lo=.72, hi=1.):      # several twigs from the middle outwards, each with a branch or two
        r = s.r; s.todo = []; a0 = r.uniform(0, 6.28); c = np.array((N/2, N/2))
        for i in range(arms):
            a = a0+math.tau*i/arms+r.uniform(-.25, .25); L = reach*r.uniform(.72, 1.); s.twig(c+r.uniform(-1, 1, 2)*3*CM, a, L*.86, step, put)
            for e in (-1, 1):
                if r.random() < .8: m = c+np.array((math.cos(a), math.sin(a)))*L*CM*r.uniform(.25, .5); s.twig(m, a+e*r.uniform(.5, .9), L*r.uniform(.35, .55), step, put, .3)
        n = len(s.todo)
        for i, (_, put, q, a, f) in enumerate(sorted(s.todo, key=lambda t: t[0])): put(q, a, lo+(hi-lo)*i/n)
    def save(s, out, i, like):
        """scaled down; colour set to the mean of an older card, and carried on beyond the edges so that they stay clean"""
        e = np.asarray(s.im.resize((Z, Z), Image.LANCZOS)).astype(float)/255; a = np.asarray(s.im.getchannel('A').resize((Z, Z), Image.BOX)).astype(float)[..., None]/255
        prem = np.asarray(s.im, float)/255; prem = (prem[..., :3]*prem[..., 3:]).reshape(Z, N//Z, Z, N//Z, 3).mean((1, 3)); c = lin(prem/np.maximum(a, 1e-3)); m = (c*a).sum((0, 1))/a.sum(); c = c*like/m; c = np.where(a > .02, c, like); rgb = srgb(np.clip(c*a+like*(1-a), 0, 1))
        Image.fromarray((np.concatenate([rgb, a], 2).clip(0, 1)*255+.5).astype(np.uint8)).save(out/f'leaf{i}.png'); return float((a > .42).mean())


def cards(out):
    def mean(i): e = np.asarray(Image.open(out/f'leaf{i}.png').convert('RGBA')).astype(float)/255; k = e[..., 3] > .5; return lin(e[k][:, :3]).mean(0)
    M = [mean(0), mean(1), mean(2)]; mid = [[(0, 0), (.95, 0)]]; vein = lambda w, n, up=.28: [[(t, 0), (min(t+up*w*1.6, .97), e*w*.92*math.sin(math.pi*min(t+.12, 1)))] for t in np.linspace(.12, .78, n) for e in (-1, 1)]; done = {}
    def one(i, seed, arms, step, put, like, reach=33):
        c = Card(seed); f = lambda q, a, k: put(c, q, a, k); c.sprig(arms, step, f, reach*.98, .42, .62); c.sprig(arms, step, f, reach); done[i] = c.save(out, i, like)      # the layer behind lies in shade
    one(7, 7, 6, 4.2, lambda c, q, a, k: c.leaf(HEART, q, a, 8.5, mid+vein(.42, 5), k), M[0])
    hand = lambda t: [[(0, 0), (.9*l*math.cos(a), .9*l*math.sin(a))] for a, l in t]
    one(8, 8, 5, 6.6, lambda c, q, a, k: c.leaf(PLANE if c.r.random() < .5 else MAPLE, q, a, 11.5, hand([(-.98, .8), (0, 1), (.98, .8), (-1.95, .42), (1.95, .42)]), k, .35), M[0], 24)
    def palm(c, q, a, k):
        e = a+c.r.uniform(-.3, .3); s = c.r.uniform(.75, 1.); p = q+np.array((math.cos(e), math.sin(e)))*5*CM
        for t, l in ((-1.9, .55), (1.9, .55), (-1.25, .8), (1.25, .8), (-.6, .95), (.6, .95), (0, 1.)): c.leaf(OBOV, p, e+t, 11.5*l*s, mid+vein(.22, 6, .5), k, .02)
    one(9, 9, 5, 9.5, palm, M[0], 17)
    def pinnate(c, q, a, k):
        L = c.r.uniform(13, 18.5); n = 6; bend = c.r.normal(0, .25); p = np.array(q, float); e = a
        for i in range(n):
            o = p.copy(); e += bend/n; p = p+np.array((math.cos(e), math.sin(e)))*L/n*CM; c.d.line([tuple(o), tuple(p)], fill=(108, 128, 62, 255), width=max(int(.16*CM), 1))
            for s in (-1, 1): c.leaf(ROUND, p, e+s*1.15, 4.4, mid, k, .05)
        c.leaf(ROUND, p, e, 4.6, mid, k, .05)
    one(10, 10, 5, 7.5, pinnate, M[2]*.5+M[0]*.5, 14)
    one(11, 11, 7, 2.5, lambda c, q, a, k: c.leaf(DELTA, q, a, 5.6, mid+vein(.34, 4), k, .42), M[1])
    one(12, 12, 7, 2.9, lambda c, q, a, k: c.leaf(OVAL, q, a, 7.5, mid+vein(.24, 6), k, .12), M[2]*.4+M[0]*.6)
    one(13, 13, 6, 3.4, lambda c, q, a, k: c.leaf(OAKL, q, a, 10., mid+vein(.26, 5), k, .06), M[0])
    print('leaf cards, share covered', {i: round(v, 2) for i, v in done.items()})
if __name__ == '__main__': cards(Path(sys.argv[1]))

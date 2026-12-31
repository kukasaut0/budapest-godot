"""Three more leaf cards for the trees, drawn by code: bare twigs (winter), pine needles, hanging strands of willow leaves. usage: twigs.py <data/tex>"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
N, Z = 512, 3      # drawn three times as large, then made smaller


def card(draw, seed, name, out):
    im = Image.new('RGBA', (N*Z, N*Z), (0, 0, 0, 0)); draw(ImageDraw.Draw(im), np.random.default_rng(seed))
    e = np.asarray(im.resize((N, N), Image.BOX)).astype(float)/255; a = e[..., 3:]; mean = (e[..., :3]*a).sum((0, 1))/a.sum(); e[..., :3] = np.where(a > 0, e[..., :3], mean); e[..., :3] = e[..., :3]*np.clip(a*3, 0, 1)+mean*(1-np.clip(a*3, 0, 1))
    Image.fromarray((e*255).round().astype(np.uint8)).save(Path(out)/name)


def line(d, a, b, w, c): d.line((*a, *b), fill=(*(int(v) for v in c), 255), width=max(int(w), 1))
def twigs(d, r):
    def grow(p, t, L, w, n):
        for _ in range(3):
            q = (p[0]+math.cos(t)*L/3, p[1]+math.sin(t)*L/3); k = r.uniform(.75, 1.1); line(d, p, q, max(w, 2.1)*Z, (118*k, 104*k, 88*k)); p = q; t += r.normal(0, .16); w *= .9
            if n and r.random() < .95: grow(p, t+r.choice((-1, 1))*r.uniform(.45, .95), L*r.uniform(.5, .72), w*.68, n-1)
        if n: grow(p, t+r.normal(0, .3), L*.66, w*.8, n-1)
    c = N*Z/2
    for k in range(7): grow((c+r.normal(0, 60), c+r.normal(0, 60)), 2*math.pi*k/7+r.uniform(-.4, .4), N*Z*.21, 5.5, 3)
def needles(d, r):
    c = N*Z/2
    for j in range(46):      # tufts at the ends of short twigs
        t, q = r.uniform(0, 6.283), r.random()**.6*N*Z*.36; x, y = c+math.cos(t)*q, c+math.sin(t)*q; a = r.uniform(0, 6.283); s = .5+.5*j/46
        line(d, (x, y), (x-math.cos(a)*90, y-math.sin(a)*90), 7, (92*s, 70*s, 48*s))
        for k in range(44): b = a+r.normal(0, .75); L = r.uniform(110, 190); g = s*r.uniform(.8, 1.15); line(d, (x, y), (x+math.cos(b)*L, y+math.sin(b)*L), 4.6, (62*g, 88*g, 54*g))
def strands(d, r):
    for j in range(24):
        x, y = r.uniform(.12, .88)*N*Z, r.uniform(0, .22)*N*Z; end = r.uniform(.68, 1.)*N*Z; s = .5+.5*j/24; sway = r.normal(0, .05)
        while y < end:
            q = (x+sway*26+r.normal(0, 2), y+26); line(d, (x, y), q, 4, (120*s, 112*s, 60*s)); x, y = q
            for side in (-1, 1): b = math.pi/2+side*r.uniform(.25, .75); L = r.uniform(58, 98); g = s*r.uniform(.8, 1.2); line(d, (x, y), (x+math.cos(b)*L, y+math.sin(b)*L), 11, (112*g, 138*g, 58*g))


if __name__ == '__main__':
    for i, (f, n) in enumerate(((twigs, 'leaf4.png'), (needles, 'leaf5.png'), (strands, 'leaf6.png'))): card(f, 40+i, n, sys.argv[1])

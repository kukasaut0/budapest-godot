"""The three bronze groups of the Liberty Statue (Zsigmond Kisfaludi Strobl, 1947), sculpted after photographs in this place's own scale, faces only as shapes: python tools/blender/libertystatue.py
writes models/libertystatue.npz with v, f, c and the first triangle of each group (woman with the palm leaf 14 m, torch bearer and dragon slayer about 4.3 m). (x right, h up, t forward) as the viewer in front sees them."""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from sculpt import Clay
DARK, GREEN, BROWN = np.array((.135, .175, .155)), np.array((.27, .41, .345)), np.array((.19, .165, .125))


def head(c, p, r, face, hair=1., k=.08):
    """skull, jaw, nose, brow and hair; face: where it looks"""
    p = np.array(p, float); f = np.array(face, float); f /= np.linalg.norm(f); up = np.array((0, 1., 0)); up = up-f*(up@f); up /= np.linalg.norm(up); s = np.cross(up, f)
    c.ball(p, r, k); c.limb(p+f*r*.35-up*r*.25, p+f*r*.55-up*r*.85, r*.62, r*.38, k); c.limb(p+f*r*.98+up*r*.18, p+f*r*1.18-up*r*.25, r*.1, r*.17, k*.5); c.limb(p+f*r*.86+up*r*.3-s*r*.45, p+f*r*.86+up*r*.3+s*r*.45, r*.15, r*.15, k*.6)
    for q in (-1, 1): c.cut(np.linalg.norm(c.g-(p+f*r*1.05+up*r*.08+s*q*r*.38).astype(np.float32), axis=-1)-r*.13, .04*r)
    c.limb(p+f*r*.92-up*r*.52-s*r*.22, p+f*r*.92-up*r*.52+s*r*.22, r*.11, r*.11, k*.4)
    if hair:
        for i in range(16):
            a = math.pi*(i/15*1.7-.85)+math.pi; q = p+(f*math.cos(a)+s*math.sin(a))*r*.55+up*r*.55; e = p+(f*math.cos(a)+s*math.sin(a))*r*(1.08+.12*(i % 2))-up*r*(.25+.55*hair); c.limb(q, e, r*.34, r*.24, .05*r)


def hand(c, p, d, r, fingers=0., side=(1, 0, 0), k=.03):
    p, d, s = np.array(p, float), np.array(d, float), np.array(side, float); d /= np.linalg.norm(d); c.limb(p, p+d*r*1.1, r*.8, r*.95, k, (np.cross(d, s), .6))
    if fingers:
        for i in range(4): a = (i-1.5)*.33*fingers; e = d*math.cos(a)+s*math.sin(a); c.limb(p+d*r*1.2+s*(i-1.5)*r*.42, p+d*r*1.4+e*r*1.9, r*.25, r*.17, k*.5)
        c.limb(p+d*r*.6-s*r*.7, p+d*r*1.3-s*r*1.7, r*.27, r*.18, k*.5)
    else: c.ball(p+d*r*1.2, r*1.1, k)


def liberty():
    c = Clay((-5.0, -.1, -2.1), (5.0, 14.4, 2.2), .075)
    c.column([0, .5, 1.6, 3.2, 4.8, 6.0, 6.8, 7.15], [1.24, 1.2, 1.32, 1.46, 1.52, 1.44, 1.2, 1.1], [1.3, 1.15, 1.02, 1.05, 1.12, 1.05, .88, .82], 0., [.05, 0, .02, .1, .16, .1, .03, 0], 15, .34, .06)      # the skirt and its folds
    c.limb((-.45, 5.6, .55), (-.5, 1.2, .55), .72, .42, .5); c.limb((.45, 5.4, .75), (.55, 2.8, .95), .72, .55, .5)      # the legs under the cloth
    for x, h0, h1, t in ((-.05, 6.6, .1, .95), (-.85, 6.0, .2, .8), (.85, 6.2, .1, .85), (.32, 6.3, .3, 1.05), (-.45, 5.6, .1, 1.0)): c.limb((x*.6, h0, t*.75), (x*1.1, h1, t*1.15), .1, .2, .16)
    for s in (-1, 1): c.limb((s*.55, .12, 1.05), (s*.6, .1, 1.5), .22, .17, .08)
    c.column([6.95, 7.2, 7.5], [1.2, 1.24, 1.2], [.9, .93, .9], 0, 0, k=.06)      # the hem of the bodice, bodice, chest
    c.column([7.2, 7.8, 8.5, 9.1, 9.5], [1.14, 1.24, 1.42, 1.3, .8], [.86, .95, 1.05, .82, .55], 0., [0, .08, .12, -.02, -.12], 0, 0, k=.12)
    for s in (-1, 1): c.ball((s*.48, 8.4, .72), (.44, .42, .34), .35)
    c.limb((0, 9.2, -.1), (0, 9.75, -.12), .42, .36, .15); head(c, (-.03, 10.15, -.12), .5, (.02, .42, 1), 1.0, .1)
    for i in range(9): a = math.pi*(1+i/8); c.limb((.45*math.cos(a), 10.3, .4*math.sin(a)-.15), (.66*math.cos(a), 9.2, .52*math.sin(a)-.2), .2, .15, .06)      # hair on the shoulders
    for s, elbow, wrist in ((-1, (-2.35, 10.35, .05), (-2.6, 12.0, .15)), (1, (2.42, 10.6, .05), (2.5, 12.2, .15))):
        c.chain([(s*1.05, 9.05, -.05), (s*1.75, 9.6, 0), elbow, tuple((np.array(elbow)*.55+np.array(wrist)*.45)+(s*.06, 0, 0)), wrist], [.5, .44, .34, .34, .22], .12); hand(c, wrist, (0, 1, .1), .24, 0)
        # the wide sleeve that has slid down to the shoulder
        c.chain([(s*1.1, 9.0, -.15), (s*1.75, 9.35, -.1), (s*2.02, 9.75, -.05)], [.62, .6, .46], .1)
        for i in range(6): a = i*1.05; q = np.array((s*(1.72+.22*math.cos(a)), 9.2, -.1+.42*math.sin(a))); c.limb(q, q+(s*(.18+.05*i % .2), -1.55-.25*math.cos(a*2), -.05), .22, .12, .12)
        c.limb((s*1.25, 8.9, -.2), (s*1.62, 7.7, -.2), .42, .3, .2)
    # the palm leaf
    A = [np.array((-4.55+9.1*q, 12.72+1.02*math.sin(math.pi*min(q*1.02, 1))**.9+(.12-.5*q), .1)) for q in np.linspace(0, 1, 15)]; c.chain(A, [.05]+[.12]*9+[.13, .14, .15, .12, .1], .05)
    for i in range(46):
        q = .06+.76*(i//2)/22; j = q*14; a = A[int(j)]+(A[int(j)+1]-A[int(j)])*(j % 1); d = A[int(j)+1]-A[int(j)]; d /= np.linalg.norm(d); s = 1 if i % 2 else -1; w = .62*math.sin(math.pi*min(q*1.12+.08, 1))**.5+.12
        n = np.array((-d[1], d[0], 0))*s; e = a-d*.75+n*w+np.array((0, 0, .16*math.sin(i*2.1))); c.limb(a, a*.45+e*.55, .16, .17, .05, ((0, 0, 1), .45)); c.limb(a*.45+e*.55, e, .17, .03, .04, ((0, 0, 1), .45))
    c.limb(A[-3], A[-1]+np.array((.25, -.05, 0)), .13, .09, .05); return c


def torch():
    c = Clay((-3.4, -.05, -2.1), (2.6, 7.0, 2.1), .055)
    c.column([0, .22, .42], [2.35, 2.2, 1.5], [1.5, 1.35, .9], 0, 0, k=.15); c.chain([(-.2, .45, .9), (-.62, 2.2, 1.0), (.0, 2.95, .1)], [.24, .36, .52], .14); c.limb((-.42, 1.7, .72), (-.32, 1.0, .72), .3, .2, .15); c.limb((-.2, .45, .85), (-.28, .4, 1.45), .2, .15, .1)
    c.chain([(.25, 2.85, -.1), (.85, 1.6, -.5), (1.55, .62, -.85)], [.52, .34, .17], .14); c.limb((1.2, 1.3, -.85), (1.05, 1.5, -.72), .24, .28, .15); c.limb((1.55, .6, -.85), (1.75, .4, -.55), .16, .13, .08)
    c.column([2.8, 3.3, 3.8, 4.4, 4.85], [.55, .5, .58, .78, .5], [.42, .38, .4, .46, .3], [.15, .1, 0, -.12, -.2], [0, .05, .08, .1, .05], k=.14)
    for s in (-1, 1): c.ball((-.12+s*.3, 4.42, .32), (.34, .2, .14), .14); [c.ball((.08+s*.17-.05*i, 3.15+.3*i, .4), (.17, .14, .12), .06) for i in range(3)]
    c.limb((-.2, 4.8, .05), (-.3, 5.2, .1), .22, .2, .1); head(c, (-.35, 5.52, .16), .33, (-.55, .05, 1), .25)
    c.chain([(-.7, 4.7, .1), (-1.25, 4.72, .2), (-1.8, 4.9, .3), (-2.3, 5.25, .35), (-2.72, 5.58, .4)], [.3, .27, .21, .2, .13], .1); hand(c, (-2.72, 5.58, .4), (-.6, .7, .1), .15); c.limb((-2.72, 5.5, .4), (-3.05, 6.05, .42), .08, .13, .04); c.ball((-3.05, 6.12, .42), .19, .05)
    c.chain([(-3.05, 6.15, .42), (-2.95, 6.5, .42), (-2.65, 6.45, .42), (-2.4, 6.25, .42), (-2.15, 6.35, .42)], [.18, .2, .17, .12, .03], .06)
    c.chain([(.42, 4.72, .05), (.75, 5.0, .05), (.98, 5.35, .1), (1.25, 5.9, .1), (1.42, 6.25, .12)], [.3, .27, .2, .19, .12], .1); hand(c, (1.42, 6.25, .12), (.18, 1, 0), .15, 1.3)
    c.column([2.35, 2.9, 3.25], [.82, .74, .56], [.68, .6, .44], [.15, .15, .12], [.1, .05, .02], 13, .16, .5, .08)      # the cloth at the hips, blown to the side
    for i in range(7): z = -.45+.15*i; c.chain([(.3, 3.0-.06*i, z*.8), (1.1, 2.95-.07*i-.1*(i % 2), z), (1.75, 2.7-.09*i, z*1.1), (2.25-.06*i, 2.35-.1*i-.12*(i % 2), z*1.2)], [.22, .17, .16, .09], .09)
    c.chain([(.1, 2.6, -.2), (.45, 1.5, -.35), (.8, .5, -.4)], [.4, .36, .42], .2); return c


def slayer():
    c = Clay((-3.4, -.05, -2.0), (2.9, 7.1, 2.1), .055)
    c.column([0, .22, .45], [2.7, 2.5, 1.7], [1.4, 1.25, .85], -.1, 0, k=.15)
    c.chain([(-.75, 2.75, .25), (.05, 2.35, .75), (.45, 2.0, .85), (.25, 1.35, .6), (-.05, .6, .45)], [.52, .42, .32, .27, .16], .13); c.limb((-.05, .58, .45), (.4, .45, .75), .17, .13, .08)
    c.chain([(-.95, 2.65, -.2), (-1.55, 1.75, -.35), (-1.85, 1.35, -.4), (-2.3, .85, -.5), (-2.65, .55, -.5)], [.52, .36, .27, .27, .14], .13); c.limb((-2.65, .55, -.5), (-2.75, .35, -.2), .15, .12, .08)
    c.column([2.55, 3.1, 3.6, 4.2, 4.65], [.58, .5, .56, .74, .5], [.46, .4, .42, .48, .32], [-.75, -.55, -.35, -.08, .1], [.05, .1, .15, .2, .15], k=.15)
    for s in (-1, 1): c.ball((.02+s*.3, 4.17-.1*s, .48), (.33, .2, .14), .14); [c.ball((-.62+.12*i+s*.17, 3.0+.3*i, .45), (.17, .14, .12), .06) for i in range(3)]
    c.limb((.2, 4.6, .15), (.42, 4.85, .25), .24, .22, .1); head(c, (.55, 5.05, .32), .34, (.75, -.45, .75), .3)
    c.chain([(-.5, 4.55, .1), (-.72, 5.0, .05), (-.68, 5.5, .05), (-.45, 6.0, .1), (-.28, 6.4, .12)], [.32, .29, .22, .21, .14], .1); hand(c, (-.28, 6.4, .12), (.15, 1, 0), .17)
    c.chain([(.62, 4.1, .2), (.95, 3.65, .3), (1.12, 3.15, .4), (1.4, 2.95, .45), (1.65, 2.85, .4)], [.3, .28, .21, .19, .14], .1); hand(c, (1.65, 2.85, .4), (.7, -.3, 0), .17)
    # the dragon: body under him, three necks, claws, a tail with spines
    c.chain([(-2.3, .55, .3), (-1.4, .7, .1), (-.5, 1.0, 0), (.4, 1.15, 0), (1.0, 1.3, .1), (1.3, 2.0, .15), (1.5, 2.6, .2), (1.85, 3.15, .25)], [.2, .34, .5, .58, .5, .36, .3, .27], .12); c.chain([(-2.3, .55, .3), (-2.8, .5, .7), (-2.6, .5, 1.05), (-2.1, .5, 1.1)], [.2, .16, .11, .04], .06)
    for P in ([(1.85, 3.15, .25), (2.2, 3.5, .3)], [(2.0, 1.15, .6), (2.35, 1.35, .7)], [(1.0, .9, 1.15), (1.25, 1.1, 1.5)]):
        a, b = map(np.array, P); d = b-a; d = d/np.linalg.norm(d); u = np.array((-d[1], d[0], 0)); c.ball(a, .3, .08); c.limb(a+u*.1, a+d*.62+u*.24, .24, .11, .05); c.limb(a-u*.12, a+d*.5-u*.3, .19, .08, .05); [c.limb(a+u*.2+s*np.array((0, 0, .15)), a-d*.35+u*.42+s*np.array((0, 0, .2)), .09, .03, .04) for s in (-1, 1)]
    c.chain([(.8, 1.0, .1), (1.4, .8, .35), (2.0, 1.15, .6)], [.45, .33, .26], .1); c.chain([(.6, .9, .4), (.8, .7, .9), (1.0, .9, 1.15)], [.4, .28, .24], .1)
    for a, b in (((.2, .7, .8), (.35, .4, 1.15)), ((-.8, .7, .6), (-.7, .4, 1.0)), ((1.3, .7, -.4), (1.5, .4, -.8))): c.limb(a, b, .22, .13, .1); [c.limb(b, np.array(b)+(j*.13, -.05, .28), .08, .03, .03) for j in (-1, 0, 1)]
    for a, h, z in [(-1.9+.32*i, .95+.1*min(i, 7)+.02*i, .08) for i in range(9)]+[(1.0+.09*i, 1.75+.32*i, 0.) for i in range(5)]: c.limb((a, h-.15, z), (a-.16, h+.24, z-.03), .13, .02, .04)
    return c


V, F, K, start = [], [], [], [0]; n = 0
for make, size in ((liberty, 1.), (torch, .64), (slayer, .64)):
    c = make(); v, f = c.mesh(); a, b, d = (v[f[:, i]] for i in range(3)); m = np.cross(b-a, d-a); m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]
    # patina: green where rain runs, dark in the hollows
    rng = np.random.default_rng(4); q = (a+b+d)/3; w = np.clip(.38+.42*m[:, 1]+.22*np.sin(q[:, 0]*3.1+q[:, 1]*1.3)*np.sin(q[:, 1]*2.3-q[:, 2]*2.9)+rng.normal(0, .05, len(q)), 0, 1)[:, None]; base = DARK if size == 1. else DARK*.55+BROWN*.45
    V.append(v*size); F.append(f+n); K.append(base+(GREEN-base)*w*(.95 if size == 1. else .55)); n += len(v); start.append(start[-1]+len(f)); print(make.__name__, len(f), 'triangles', v.min(0).round(2), v.max(0).round(2))
np.savez_compressed(Path(__file__).resolve().parents[1]/'budapest/models/libertystatue.npz', v=np.concatenate(V).astype(np.float32), f=np.concatenate(F).astype(np.int32), c=(np.clip(np.concatenate(K), 0, 1)*255+.5).astype(np.uint8), start=np.array(start))

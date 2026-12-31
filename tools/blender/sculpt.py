"""Sculpting with distances: limbs, bellies and slabs that melt into each other, turned into one closed skin (surface nets). Plain numpy, no Blender. Coordinates (x to the viewer's right, h up, t towards the viewer)."""
import numpy as np


class Clay:
    def __init__(s, lo, hi, step):
        s.lo, s.step = np.array(lo, float), step; n = np.ceil((np.array(hi)-s.lo)/step).astype(int)+1; s.n = n
        s.g = np.stack(np.meshgrid(*[s.lo[i]+np.arange(n[i])*step for i in range(3)], indexing='ij'), -1).astype(np.float32); s.d = np.full(n, 9., np.float32)
    def add(s, d, k=.1):
        """smooth union with the distances d"""
        h = np.clip(.5+.5*(s.d-d)/k, 0, 1); s.d = s.d+(d-s.d)*h-k*h*(1-h)
    def cut(s, d, k=.03): h = np.clip(.5-.5*(s.d+d)/k, 0, 1); s.d = s.d+(-d-s.d)*h+k*h*(1-h)
    def limb(s, a, b, ra, rb, k=.1, flat=None):
        """a bone from a to b, ra and rb thick; flat: (direction, factor) presses it"""
        a, b = np.array(a, np.float32), np.array(b, np.float32); p = s.g-a; v = b-a; t = np.clip((p@v)/max(v@v, 1e-9), 0, 1); q = p-t[..., None]*v; r = ra+(rb-ra)*t
        if flat is not None: o = np.array(flat[0], np.float32); o /= np.linalg.norm(o); q = q+(q@o)[..., None]*o*(1/flat[1]-1)
        s.add(np.linalg.norm(q, axis=-1)-r, k)
    def chain(s, P, R, k=.1, flat=None):
        for a, b, ra, rb in zip(P, P[1:], R, R[1:]): s.limb(a, b, ra, rb, k, flat)
    def ball(s, c, r, k=.1):
        r = np.array(r if np.ndim(r) else (r, r, r), np.float32); q = (s.g-np.array(c, np.float32))/r; n = np.linalg.norm(q, axis=-1); s.add((n-1)*r.min()*.5+(n-1)*n*r.min()*.5, k)
    def column(s, H, W, T, X=0., TT=0., folds=0, deep=0., turn=0., k=.05):
        """a body of oval sections: heights H, half widths W, half depths T, middle X and TT; folds: number of hollows round it"""
        x, h, t = s.g[..., 0], s.g[..., 1], s.g[..., 2]; f = lambda v: np.interp(h, H, np.broadcast_to(v, len(H))); w, u = f(W), f(T); a, b = (x-f(X))/w, (t-f(TT))/u; r = np.sqrt(a*a+b*b); m = np.minimum(w, u); e = 0
        if folds: ang = np.arctan2(b, a); fade = np.clip((H[-1]-h)/(H[-1]-H[0]), 0, 1); e = deep*(np.abs(np.sin(ang*folds/2+turn*h+.6*np.sin(h*1.7)))**1.5-.5)*(.25+.75*fade)
        s.add(np.maximum((r-1)*m-e, np.maximum(H[0]-h, h-H[-1])), k)
    def mesh(s):
        """corners and triangles of the skin"""
        d = s.d; neg = d < 0; V = np.zeros((*[n-1 for n in s.n], 3)); C = np.zeros([n-1 for n in s.n]); I = [slice(0, -1), slice(1, None)]
        for ax in range(3):
            for u in (0, 1):
                for v in (0, 1):
                    o = [0, 0, 0]; o[(ax+1) % 3], o[(ax+2) % 3] = u, v; q = list(o); q[ax] = 1; A, B = d[tuple(I[i] for i in o)], d[tuple(I[i] for i in q)]; x = (A < 0) != (B < 0); t = np.where(x, A/np.where(x, A-B, 1), 0)
                    for i in range(3): V[..., i] += x*(t if i == ax else o[i])
                    C += x
        on = C > 0; idx = np.full(C.shape, -1); idx[on] = np.arange(on.sum()); ij = np.argwhere(on); P = s.lo+(ij+V[on]/C[on][:, None])*s.step; F = []
        for ax in range(3):
            a, b = (ax+1) % 3, (ax+2) % 3; sl = [slice(1, -1)]*3; sl[ax] = slice(0, -1); sm = list(sl); sm[ax] = slice(1, None); x = neg[tuple(sl)] != neg[tuple(sm)]; e = np.argwhere(x); e = e+[0 if i == ax else 1 for i in range(3)]
            inn = neg[tuple(e.T)]; c = []
            for u, v in ((-1, -1), (0, -1), (0, 0), (-1, 0)): w = e.copy(); w[:, a] += u; w[:, b] += v; c.append(idx[tuple(w.T)])
            c = np.array(c).T; c[~inn] = c[~inn][:, ::-1]; F += [c[:, [0, 1, 2]], c[:, [0, 2, 3]]]
        return P, np.concatenate(F)

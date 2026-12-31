"""Strict test of a modelled house front, without looking at it:  python tools/blender/check_front.py NAME ID EDGE[,EDGE..] [height] [--sheet photo.jpg render.png out.jpg]
Looks straight at each wall through a grid of 10 cm and reports holes, faces turned away, layers so close that they flicker, a front without relief, wrong size.
Ends with PASS or FAIL. --sheet also puts photo and render side by side in one picture."""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; a = sys.argv[1:]; sheet = a[a.index('--sheet')+1:] if '--sheet' in a else []; a = a[:a.index('--sheet')] if sheet else a
if sheet:
    from PIL import Image
    p = [Image.open(f).convert('RGB') for f in sheet[:2]]; p = [i.resize((max(1, round(i.width*700/i.height)), 700)) for i in p]; c = Image.new('RGB', (sum(i.width for i in p)+10, 700), 'white'); c.paste(p[0], (0, 0)); c.paste(p[1], (p[0].width+10, 0)); c.thumbnail((1500, 700)); c.save(sheet[2])
name, id_, edges = a[0], int(a[1]), [int(k) for k in a[2].split(',')]; q = np.load(ROOT/f'tools/budapest/models/{name}.npz'); T = q['v'][q['f']].astype(float); col = q['c'].astype(int)
b = max((b for b in json.load(open(ROOT/'data/buildings.json')) if b['id'] == id_), key=lambda b: b['a']); P = np.reshape(b['r'][0], (-1, 2)).astype(float); H = float(a[3]) if len(a) > 3 else b['h']; bad = []
s = np.sign(np.dot(P[:, 0], np.roll(P[:, 1], -1))-np.dot(P[:, 1], np.roll(P[:, 0], -1))); G = .1; long = 0
def say(ok, text): print('  ok  ' if ok else '  BAD ', text); ok or bad.append(text)
def spots(m, n=6):      # the largest patches of a mask as places along the wall
    from collections import deque
    m = m.copy(); out = []
    for i, j in np.argwhere(m):
        if not m[i, j]: continue
        Q = deque([(i, j)]); m[i, j] = False; C = []
        while Q:
            x, y = Q.popleft(); C.append((x, y))
            for u, v in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                if 0 <= u < m.shape[0] and 0 <= v < m.shape[1] and m[u, v]: m[u, v] = False; Q.append((u, v))
        C = np.array(C); out.append((len(C), C.min(0)*G, (C.max(0)+1)*G))
    return '; '.join(f'u {lo[0]:.1f}-{hi[0]:.1f} h {lo[1]:.1f}-{hi[1]:.1f}' for _, lo, hi in sorted(out, key=lambda r: -r[0])[:n])
for k in edges:
    A, B = P[k], P[(k+1) % len(P)]; L = np.hypot(*(B-A)); long += L; d = (B-A)/L; o = np.array((d[1], -d[0]))*s
    if d @ np.array((o[1], -o[0])) < 0: A, d = B, -d      # u from left to right as seen from the street
    u, h, e = (T[:, :, [0, 2]]-A)@d, T[:, :, 1], (T[:, :, [0, 2]]-A)@o; n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); face = -(n[:, [0, 2]]@o)/np.maximum(np.linalg.norm(n, axis=1), 1e-12)
    mine = (e.max(1) > -.6) & (e.min(1) < 3.05) & (u.max(1) > -1.5) & (u.min(1) < L+1.5); nu, nh = int(L/G), int((H-.2)/G); D = np.full((nu, nh), -9.); W = np.full((nu, nh), -1)
    print(f'edge {k}: {L:.1f} m long, wall {H:.1f} m, {mine.sum()} triangles')
    for t in np.flatnonzero(mine & (abs(face) > .02)):
        i0, i1 = max(int(u[t].min()/G-.5), 0), min(int(u[t].max()/G+.5)+1, nu); j0, j1 = max(int(h[t].min()/G-.5), 0), min(int(h[t].max()/G+.5)+1, nh)
        if i0 >= i1 or j0 >= j1: continue
        x, y = np.meshgrid((np.arange(i0, i1)+.463)*G, (np.arange(j0, j1)+.463)*G, indexing='ij'); (x0, x1, x2), (y0, y1, y2) = u[t], h[t]; det = (y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(det) < 1e-9: continue
        l0 = ((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/det; l1 = ((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/det; l2 = 1-l0-l1; z = l0*e[t, 0]+l1*e[t, 1]+l2*e[t, 2]; hit = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
        R, V = D[i0:i1, j0:j1], W[i0:i1, j0:j1]; f = hit & (z > R); R[f], V[f] = z[f], t
    first = W; hole = D < -.4; say(hole.mean() < .002, f'holes in {hole.mean()*100:.1f} % of the wall'+(f' at {spots(hole)}' if hole.mean() >= .002 else ''))
    back = (first >= 0) & (face[first] < 0); back[:6] &= (k+1) % len(P) in edges; back[-6:] &= (k-1) % len(P) in edges      # at a step to an unmodelled wall the map's wall closes the corner
    say(back.mean() < .002, f'faces turned away in {back.mean()*100:.1f} %'+(f' at {spots(back)}' if back.mean() >= .002 else ''))
    flick = np.zeros((nu, nh), bool)
    for t in np.flatnonzero(mine & (abs(face) > .9)):      # another colour less than 15 mm behind the foremost layer
        i0, i1 = max(int(u[t].min()/G), 0), min(int(u[t].max()/G)+1, nu); j0, j1 = max(int(h[t].min()/G), 0), min(int(h[t].max()/G)+1, nh)
        if i0 >= i1 or j0 >= j1: continue
        x, y = np.meshgrid((np.arange(i0, i1)+.463)*G, (np.arange(j0, j1)+.463)*G, indexing='ij'); (x0, x1, x2), (y0, y1, y2) = u[t], h[t]; det = (y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(det) < 1e-9: continue
        l0 = ((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/det; l1 = ((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/det; l2 = 1-l0-l1; z = l0*e[t, 0]+l1*e[t, 1]+l2*e[t, 2]; F = first[i0:i1, j0:j1]
        flick[i0:i1, j0:j1] |= (l0 > 1e-3) & (l1 > 1e-3) & (l2 > 1e-3) & (F >= 0) & (F != t) & (D[i0:i1, j0:j1]-z < .015) & (abs(col[F]-col[t]).max(2) > 20)
    say(flick.mean() < .002, f'flickering layers in {flick.mean()*100:.1f} %'+(f' at {spots(flick)}' if flick.mean() >= .002 else ''))
    z = D[~hole]; levels = len(np.unique(np.round(z/.03))) if z.size else 0; top = np.bincount(np.round((z-z.min())/.03).astype(int)).max()/max(z.size, 1) if z.size else 1; say(levels >= 8 and top < .8, f'{levels} depths, the commonest covers {top*100:.0f} % (at least 8 depths, under 80 %)')
    inner = mine & (u.min(1) > 1) & (u.max(1) < L-1)      # near the ends the next wall's parts come into view
    say(e[inner].max() < 2.0, f'stands out {e[inner].max():.2f} m at most (limit 2.0)')
    reach = (float(u[mine].min()), float(u[mine].max()-L)); len(edges) > 1 or say(reach[0] > -.7 and reach[1] < .7, f'reaches {-reach[0]:.2f} m past the left end and {reach[1]:.2f} m past the right end (limit 0.7)')
    say(h[mine].min() < -1, f'goes down to {h[mine].min():.1f} m (must be -1.5)'); say(h[mine].max() < H+14, f'top at {h[mine].max():.1f} m')
    glass = (abs(col-np.array((.05, .115, .125))*255).max(1) < 6); g = np.isin(first, np.flatnonzero(glass)).mean(); say(.05 < g < .6, f'glass covers {g*100:.0f} % (5 to 60)')
for k in edges:      # where two modelled walls meet: looked at from the corner's own direction, nothing may be open
    if (k+1) % len(P) not in edges: continue
    c = P[(k+1) % len(P)]; o = []
    for i in (k, k+1): d = P[(i+1) % len(P)]-P[i % len(P)]; d /= np.hypot(*d); o.append(np.array((d[1], -d[0]))*s)
    if (P[(k+2) % len(P)]-c)@o[0] > 0 or o[0]@o[1] > .98: continue      # an inner corner, or nearly straight
    f = (o[0]+o[1])/np.hypot(*(o[0]+o[1])); d = np.array((-f[1], f[0])); u, h, e = (T[:, :, [0, 2]]-c)@d, T[:, :, 1], (T[:, :, [0, 2]]-c)@f; X, Y = np.meshgrid(np.arange(-.6, .61, .05), np.arange(.3, H-.3, .2), indexing='ij'); full = np.zeros(X.shape, bool)
    for t in np.flatnonzero((abs(u).min(1) < 40) & (u.min(1) < .6) & (u.max(1) > -.6) & (e.max(1) > -.6)):
        (x0, x1, x2), (y0, y1, y2) = u[t], h[t]; det = (y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(det) < 1e-9: continue
        l0 = ((y1-y2)*(X-x2)+(x2-x1)*(Y-y2))/det; l1 = ((y2-y0)*(X-x2)+(x0-x2)*(Y-y2))/det; l2 = 1-l0-l1; full |= (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6) & (l0*e[t, 0]+l1*e[t, 1]+l2*e[t, 2] > -.9)
    say(full.mean() > .98, f'corner between edge {k} and {k+1}: {100-full.mean()*100:.0f} % open (let both walls run on past the corner until they meet)')
n = len(T); say(1500 <= n <= max(36000, long*500), f'{n} triangles (1500 to {max(36000, long*500):.0f})')
print('PASS' if not bad else f'FAIL: {len(bad)} faults')

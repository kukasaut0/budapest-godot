"""Great Market Hall: tools/blender/market.py (market_base.npz) with photographed walls: the great gable, the wings, the towers, one bay of the side repeated twelve times; brick and glazed tiles from the same pictures."""
from pathlib import Path
import runpy
import numpy as np
import atlas
from sheet_kit import Model, STONE, ROOF, PLAIN, GLASS, LIGHT

HERE = Path(__file__).resolve().parent; MODELS = HERE.parents[1]/'tools/budapest/models'; runpy.run_path(str(HERE/'market_flat.py'))
Q = atlas.config('market'); F = atlas.Frame(Q['frame']); M = Model(F, Q['sheets']); K = {n: i for i, n in enumerate(Q['sheets'])}
z = np.load(MODELS/'market_base.npz'); v = z['v'].astype(float)[z['f']]; c = z['c'].astype(int)
rock = (c[:, 0] > 195) & (c[:, 1] < 60) & (c[:, 2] > 195); tile = (c[:, 0] < 60) & (c[:, 1] > 170) & (c[:, 2] > 170); glass = (np.abs(c-np.array((41, 51, 59))).max(1) < 14)
kind = np.where(rock, STONE, np.where(tile, ROOF, np.where(glass, GLASS, PLAIN))); c[rock] = np.array(LIGHT)*255; c[tile] = 255; c[glass] = (34, 40, 48)
def poly(name, pts):      # (u, e, h) on the wall, (u, h) on the sheet
    for i in range(1, len(pts)-1): M.tri([pts[k][0] for k in (0, i, i+1)], LIGHT, K[name], [pts[k][1] for k in (0, i, i+1)])
# walls run from their right end to their left end
E = 1.3; M.panel('gable', (10.1, E), (-10.1, E), -10.1, 10.1, 2.6, 18.4)      # seen from the square, u runs to the left: the sheet is turned round so that the name reads right
poly('gable', [((u, E, h), (-u, h)) for u, h in ((10.1, 18.4), (-10.1, 18.4), (-3.0, 22.3), (3.0, 22.3))])
M.quad((3.0, 1.62, 21.1), (-3.0, 1.62, 21.1), (-3.0, 1.62, 23.0), (3.0, 1.62, 23.0), LIGHT, K['gable'], ((-3.0, 21.1), (3.0, 21.1), (3.0, 23.0), (-3.0, 23.0)))
M.quad((1.0, 1.42, 24.3), (-1.0, 1.42, 24.3), (-1.0, 1.42, 25.95), (1.0, 1.42, 25.95), LIGHT, K['gable'], ((-.9, 24.4), (1.05, 24.4), (1.05, 26.0), (-.9, 26.0)))
M.panel('wing', (22.3, .15), (10.1, .15), 22.3, 10.1, 2.6, 9.7); M.panel('wing', (-10.1, .15), (-22.3, .15), 10.1, 22.3, 2.6, 9.7)
M.panel('tower', (28.5, .7), (22.3, .7), 28.5, 22.3, 4.0, 13.6); M.panel('tower', (-22.3, .7), (-28.5, .7), 22.3, 28.5, 4.0, 13.6)
M.panel('towerside', (28.5, -8.9), (28.5, .7), 9.6, 0, 4.0, 13.6); M.panel('towerside', (-28.5, .7), (-28.5, -8.9), 0, 9.6, 4.0, 13.6)
for s in (-1, 1):
    for i in range(6):
        e = lambda x: -9.6-23.3*i-x; q = lambda x, h, a=None: ((s*28.47, e(x), h), (x if a is None else a, h))
        for x0, x1, h0, h1 in ((0, 3.4, 4.7, 10.2), (3.4, 23.3, 4.7, 12.8)): poly('bay', [q(*p) for p in (((x1, h0), (x0, h0), (x0, h1), (x1, h1)) if s > 0 else ((x0, h0), (x1, h0), (x1, h1), (x0, h1)))])
        for tri in ((q(13.45, 12.8), q(3.4, 12.8), q(13.45, 17.9, 14.35)), (q(23.3, 12.8), q(13.45, 12.8), q(13.45, 17.9, 14.35))): poly('bay', tri if s > 0 else tri[::-1])
n = len(c); V = np.concatenate([v.reshape(-1, 3), np.array(M.v, float).reshape(-1, 3)]).astype(np.float32)
np.savez_compressed(MODELS/'market.npz', v=V, f=np.arange(len(V), dtype=np.int32).reshape(-1, 3), c=np.concatenate([c, (np.clip(M.c, 0, 1)*255+.5).astype(int)]).astype(np.uint8),
                    kind=np.concatenate([kind, M.k]).astype(np.int16), uv=np.concatenate([np.zeros((n, 3, 2)), np.array(M.uv, float)]).astype(np.float32), names=np.array(M.names))
print('market', len(V)//3, 'triangles, top', V[:, 1].max().round(1))

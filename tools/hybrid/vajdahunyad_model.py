"""Vajdahunyad Castle: tools/blender/vajdahunyad.py (vajdahunyad_base.npz) with photographed stone and tiles, and the gate wall towards the bridge as a photograph."""
from pathlib import Path
import math, runpy
import numpy as np
import atlas
from sheet_kit import Model, STONE, ROOF, PLAIN, GLASS, LIGHT, SHADE

HERE = Path(__file__).resolve().parent; MODELS = HERE.parents[1]/'tools/budapest/models'; runpy.run_path(str(HERE/'vajdahunyad_flat.py'))
Q = atlas.config('vajdahunyad'); F = atlas.Frame(Q['frame']); M = Model(F, Q['sheets']); L = 13.83; K = 0; PALE = (.62, .57, .48)
z = np.load(MODELS/'vajdahunyad_base.npz'); v = z['v'].astype(float)[z['f']]; c = z['c'].astype(int)
rock = (c[:, 0] > 195) & (c[:, 1] < 60) & (c[:, 2] > 195); tile = (c[:, 0] < 40) & (c[:, 1] > 170) & (c[:, 2] > 170); glass = (c.max(1) < 24)
kind = np.where(rock, STONE, np.where(tile, ROOF, np.where(glass, GLASS, PLAIN))); c[rock] = np.array(LIGHT)*255; c[tile] = 255; c[glass] = (34, 40, 48)
# the gate: u runs to the right as seen from the bridge, from the tower's side
M.panel('gate', (L, 0), (0, 0), L, 0, .06, 8.9, .92); M.quad((L, .92, -2), (0, .92, -2), (0, .92, .06), (L, .92, .06))
M.quad((L, 1.12, 9.05), (0, 1.12, 9.05), (0, 1.12, 10.42), (L, 1.12, 10.42), LIGHT, K, ((L, 9.02), (0, 9.02), (0, 10.4), (L, 10.4)))
for k in range(9):
    u = L*(k+.5)/9; M.quad((u+.5, 1.13, 10.4), (u-.5, 1.13, 10.4), (u-.5, 1.13, 11.3), (u+.5, 1.13, 11.3), LIGHT, K, ((3.0, 9.05), (2.3, 9.05), (2.3, 9.75), (3.0, 9.75)))
# the porch of the chapel: the sheet stands .6 (its foot) to 13.2 (its tip) over the ground
G = Model(atlas.Frame(Q['chapel_frame']), Q['sheets']); KC = 1; u0 = 2.3; S = lambda u, h: ((u, 1.32, h), (u-u0, h)); pt = [S(*q) for q in ((u0+8.9, .6), (u0, .6), (u0, 8.75), (u0+4.45, 12.95), (u0+8.9, 8.75))]
for i in (1, 2, 3): G.tri((pt[0][0], pt[i][0], pt[i+1][0]), LIGHT, KC, (pt[0][1], pt[i][1], pt[i+1][1]))
for m in 'v', 'c', 'k', 'uv': getattr(M, m).extend(getattr(G, m))
n = len(c); V = np.concatenate([v.reshape(-1, 3), np.array(M.v, float).reshape(-1, 3)]).astype(np.float32)
np.savez_compressed(MODELS/'vajdahunyad.npz', v=V, f=np.arange(len(V), dtype=np.int32).reshape(-1, 3), c=np.concatenate([c, (np.clip(M.c, 0, 1)*255+.5).astype(int)]).astype(np.uint8),
                    kind=np.concatenate([kind, M.k]).astype(np.int16), uv=np.concatenate([np.zeros((n, 3, 2)), np.array(M.uv, float)]).astype(np.float32), names=np.array(M.names))
print('vajdahunyad', len(V)//3, 'triangles, top', V[:, 1].max().round(1))

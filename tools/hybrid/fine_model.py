"""Museum of Fine Arts: tools/blender/fine.py (fine_base.npz) with the figures of the gable, the band with the name and the rough stone of the ground floor from photographs."""
from pathlib import Path
import runpy
import numpy as np
import atlas
from sheet_kit import Model, STONE, PLAIN, GLASS, LIGHT

HERE = Path(__file__).resolve().parent; MODELS = HERE.parents[1]/'tools/budapest/models'; runpy.run_path(str(HERE/'fine_flat.py'))
Q = atlas.config('fine'); F = atlas.Frame(Q['frame']); M = Model(F, Q['sheets']); BAND, GABLE = list(Q['sheets']).index('band'), list(Q['sheets']).index('gable')
z = np.load(MODELS/'fine_base.npz'); v = z['v'].astype(float)[z['f']]; c = z['c'].astype(int)
rock = (c[:, 0] > 195) & (c[:, 1] < 60) & (c[:, 2] > 195); glass = (c.max(1) < 60) & (c[:, 2] > c[:, 0]+4)
kind = np.where(rock, STONE, np.where(glass, GLASS, PLAIN)); c[rock] = np.array(LIGHT)*255; c[glass] = (34, 40, 48)
q = lambda a, h, e: (a, e, h)
M.quad(q(14.5, 17.66, -.66), q(-14.5, 17.66, -.66), q(-14.5, 20.35, -.66), q(14.5, 20.35, -.66), LIGHT, BAND, ((14.45, 17.66), (-14.4, 17.66), (-14.4, 20.35), (14.45, 20.35)))
T = [((13.2, 21.22), (13.0, 21.3)), ((-13.4, 21.22), (-13.4, 21.3)), ((0, 24.62), (0, 24.5))]
M.tri([q(a, h, -.9) for (a, h), _ in T], LIGHT, GABLE, [uv for _, uv in T])
n = len(c); V = np.concatenate([v.reshape(-1, 3), np.array(M.v, float).reshape(-1, 3)]).astype(np.float32)
np.savez_compressed(MODELS/'fine.npz', v=V, f=np.arange(len(V), dtype=np.int32).reshape(-1, 3), c=np.concatenate([c, (np.clip(M.c, 0, 1)*255+.5).astype(int)]).astype(np.uint8),
                    kind=np.concatenate([kind, M.k]).astype(np.int16), uv=np.concatenate([np.zeros((n, 3, 2)), np.array(M.uv, float)]).astype(np.float32), names=np.array(M.names))
print('fine', len(V)//3, 'triangles, top', V[:, 1].max().round(1))

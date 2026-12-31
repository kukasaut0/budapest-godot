"""Puts <sight>_base.npz (the plain model; colour (1,0,1) becomes the repeated piece of wall, dark bluish colours window glass) and <sight>_panels.npz (tools/blender/sheets.py) together."""
from pathlib import Path
import runpy
import numpy as np
import atlas
from sheet_kit import STONE, PLAIN, GLASS, LIGHT

HERE = Path(__file__).resolve().parent; MODELS = HERE.parents[1]/'tools/budapest/models'


def join(sight):
    runpy.run_path(str(HERE/f'{sight}_flat.py')); NAMES = list(atlas.config(sight)['sheets']); z, p = np.load(MODELS/f'{sight}_base.npz'), np.load(MODELS/f'{sight}_panels.npz')
    v = z['v'].astype(float)[z['f']]; c = z['c'].astype(int); rock = (c[:, 0] > 195) & (c[:, 1] < 60) & (c[:, 2] > 195); glass = (c.max(1) < 60) & (c[:, 2] > c[:, 0]+4)
    kind = np.where(rock, STONE, np.where(glass, GLASS, PLAIN)); c[rock] = np.array(LIGHT)*255; c[glass] = (34, 40, 48); n, m = len(c), len(p['k'])
    own = np.array([NAMES.index(str(s)) for s in p['names']])[p['k']]; V = np.concatenate([v.reshape(-1, 3), p['v'].reshape(-1, 3)]).astype(np.float32)
    np.savez_compressed(MODELS/f'{sight}.npz', v=V, f=np.arange(len(V), dtype=np.int32).reshape(-1, 3), c=np.concatenate([c, np.tile((np.array(LIGHT)*255).astype(int), (m, 1))]).astype(np.uint8),
                        kind=np.concatenate([kind, own]).astype(np.int16), uv=np.concatenate([np.zeros((n, 3, 2)), p['uv']]).astype(np.float32), names=np.array(NAMES))
    print(sight, len(V)//3, 'triangles, top', V[:, 1].max().round(1))

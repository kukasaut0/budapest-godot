"""A sight without its photographs: <sight>_base.npz and <sight>_panels.npz (tools/blender) put together, the photographed panels in plain stone.
python tools/hybrid/plain.py <sight>     does nothing where the model is already whole"""
import sys
from pathlib import Path
import numpy as np
M = Path(__file__).resolve().parents[1]/'budapest/models'; sight = sys.argv[1]; base, panels, out = (M/f'{sight}{e}.npz' for e in ('_base', '_panels', ''))
if base.exists():
    z = np.load(base); v = z['v'].astype(np.float32)[z['f']].reshape(-1, 3); c = z['c'].astype(int); rock = (c[:, 0] > 195) & (c[:, 1] < 60) & (c[:, 2] > 195); c[rock] = (202, 190, 166)      # that colour marks repeated photographs of stone
    if panels.exists(): p = np.load(panels)['v'].reshape(-1, 3).astype(np.float32); v = np.concatenate([v, p]); c = np.concatenate([c, np.tile((202, 190, 166), (len(p)//3, 1))])
    np.savez_compressed(out, v=v, f=np.arange(len(v), dtype=np.int32).reshape(-1, 3), c=c.astype(np.uint8)); print(sight, 'plain,', len(c), 'triangles')
elif not out.exists(): sys.exit(f'{sight}: no model')

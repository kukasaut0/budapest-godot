"""Marks where no blade of grass may grow: alpha 254 instead of 255 in the ground pictures, read by nature.gd. The colour stays, so the edge of a street looks as before.
The pictures know a street only to a pixel (2 m, 25 to 50 cm on the hand-made hills); without the mark grass grows through the asphalt along its edges."""
import json
import numpy as np, shapely
from PIL import Image, ImageDraw


def mark(A, out, x0, z0, x1, z1):
    """A: picture (rows from north to south, RGBA) of the hand-made ground between these corners; out: folder with roads.json"""
    A = np.array(A); H, W = A.shape[:2]; lay = Image.new('L', (W, H), 0); d = ImageDraw.Draw(lay); window = shapely.box(x0-20, z0-20, x1+20, z1+20)
    lines = [(shapely.LineString(np.reshape(r['p'], (-1, 2))), r) for r in json.loads((out/'roads.json').read_text()) if not r['br'] and len(r['p']) > 3]
    if (out/'byways.json').exists(): lines += [(shapely.LineString(np.reshape(r['p'], (-1, 2))), r) for r in json.loads((out/'byways.json').read_text())]
    area = [l.buffer((1.6 if r['k'] == 'tram' else r['w']/2)+.3) for l, r in lines if l.intersects(window)]
    if (out/'turns.wkb').exists(): area += [p.buffer(.2) for p in shapely.from_wkb((out/'turns.wkb').read_bytes()).geoms if p.intersects(window)]
    for p in shapely.get_parts(shapely.union_all(area)):
        for ring, v in [(p.exterior, 255)]+[(q, 0) for q in p.interiors]: q = shapely.get_coordinates(ring); d.polygon([tuple(t) for t in np.column_stack(((q[:, 0]-x0)/(x1-x0)*W, (q[:, 1]-z0)/(z1-z0)*H))], fill=v)
    A[(np.asarray(lay) > 0) & (A[..., 3] >= 254.5), 3] = 254; return A

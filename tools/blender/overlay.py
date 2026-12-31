"""Draws the measures of a house front (measures.json) over the straightened photo, and refuses incomplete ones.  python -I tools/blender/overlay.py folder edges.txt
measures.json: {"height": 19.9, "edges": {"3": {"image": "front_3.jpg" or null, "x0": pixel of the left end, "x1": pixel of the right end, "foot": pixel row of the pavement, "ppm_v": pixels per metre upright (may be left out),
 "rows": [{"name": "ground", "kind": "window|door|arch|niche", "u": [2.5, 5.8], "w": 1.3, "sill": 0.5, "top": 4.3, "head": "straight|segment|round|pointed", "guessed": [numbers in u that are hidden]}],
 "bands": [{"name": "cornice", "from": 18.9, "to": 19.9, "out": 0.6}], "like": "3" (instead of rows, for a front without a photo)}}}
Writes check_EDGE_1.jpg ... (enlarged pieces, left to right, a rectangle for each opening) and prints the counts, then PASS or FAIL."""
import json, re, sys
from pathlib import Path
from PIL import Image, ImageDraw
F = Path(sys.argv[1]); M = json.loads((F/'measures.json').read_text()); E = {m[1]: float(m[2]) for m in re.finditer(r'edge (\d+):.*?length ([\d.]+).*?(?<!the) street: [^\s|]', Path(sys.argv[2]).read_text())}; bad = []
for e in E:
    if e not in M['edges']: bad.append(f'edge {e} ({E[e]} m, on a street) is missing; without a photo write "like"')
for e, f in M['edges'].items():
    L = E.get(e)
    if L is None: bad.append(f'edge {e} is not a street front in edges.txt'); continue
    if f.get('like'):
        if not M['edges'].get(f['like'], {}).get('rows'): bad.append(f'edge {e}: like {f["like"]} has no rows')
        continue
    rows = f.get('rows') or []
    if len(rows) < 2: bad.append(f'edge {e}: only {len(rows)} rows')
    if not f.get('bands'): bad.append(f'edge {e}: no bands or cornice')
    high = max([r['top'] for r in rows]+[b['to'] for b in f.get('bands', [])]+[0])
    if high < M['height']-1.5: bad.append(f'edge {e}: nothing drawn above {high} m, but the wall is {M["height"]} m high; read or guess the rest')
    for r in rows:
        u, w = sorted(r['u']), r['w']
        if u and (u[0]-w/2 < -.05 or u[-1]+w/2 > L+.05): bad.append(f'edge {e} {r["name"]}: opening beyond the ends 0..{L}')
        if any(b-a < w for a, b in zip(u, u[1:])): bad.append(f'edge {e} {r["name"]}: openings overlap')
        if r['top']-r['sill'] < .3: bad.append(f'edge {e} {r["name"]}: no height')
        print(f'edge {e} {r["name"]}: {len(u)} {r["kind"]}, {len(r.get("guessed", []))} guessed')
    if not f.get('image'):
        if not rows: bad.append(f'edge {e}: neither image nor like')
        else: print(f'edge {e}: no photo, rows counted only (GUESSED, no check picture)')
        continue
    im = Image.open(F/f['image']).convert('RGB'); s = (f['x1']-f['x0'])/L; v = f.get('ppm_v', s); y = lambda h: f['foot']-h*v; x = lambda u: f['x0']+u*s
    if abs(v/s-1) > .06: bad.append(f'edge {e}: metres across and upright differ by {abs(v/s-1)*100:.0f} %; wrong end, or the picture is not straight')
    n = max(2, round(L/11)); step = L/n; top = max(0, int(y(high+1.5))); foot = min(im.height, int(f['foot']+v)); k = min(1000/((step+2)*s), 4)
    for i in range(n):
        a = i*step-1; box = (int(x(a)), top, int(x(a+step+2)), foot); c = im.crop(box); c = c.resize((round(c.width*k), round(c.height*k)), Image.LANCZOS); d = ImageDraw.Draw(c); X = lambda u: (x(u)-box[0])*k; Y = lambda h: (y(h)-top)*k
        for b in f.get('bands', []): d.rectangle([X(0), Y(b['to']), X(L), Y(b['from'])], outline='cyan'); d.text((max(X(0), 0)+3, Y(b['to'])), b['name'], fill='cyan')
        for r in rows:
            for j, u in enumerate(r['u']): d.rectangle([X(u-r['w']/2), Y(r['top']), X(u+r['w']/2), Y(r['sill'])], outline='orange' if u in r.get('guessed', []) else 'red', width=2); d.text((X(u)-4, Y(r['top'])+3), str(j), fill='yellow')
        c.save(F/f'check_{e}_{i+1}.jpg'); print('look at', F/f'check_{e}_{i+1}.jpg')
print('\n'.join(bad)); print('FAIL' if bad else 'PASS: now look at every check picture; each rectangle must sit on its window, no window may be without one')

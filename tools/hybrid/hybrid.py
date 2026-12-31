"""The photo workflow for a sight (README.md). Run: ../budapest_source/venv/bin/python tools/hybrid/hybrid.py <step> <sight> ...
  fetch <sight> words...          free photographs from Wikimedia Commons -> ../budapest_source/photos/<sight>/ and a contact sheet
  zoom  <sight> file x0,y0,x1,y1  crops with a pixel ruler, to read photo points
  draw  <sight>                   the model's four elevations and a plan with a metre ruler, to read s, e, h
  measure <sight> view u0 u1 h0 h1 depth [ppm] [ends]   a photograph straightened with a metre grid
  atlas <sight>                   solve the cameras, pack the photographs
  skin  <sight>                   lay them on the model, alone (in the city landmarks.py does this)
  top   <sight>                   the model from above under the mapped ground plan: courtyards, missing blocks
  check <sight> view...           the model's outline over the photograph
  view  <sight> [night]           pictures of the model alone -> shots/<sight>/"""
import json, re, subprocess, sys, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT/'tools/blender')]
import atlas, skin

WORK = ROOT.parent/'budapest_source/hybrid'      # drawings, crops and overlays; may be deleted at any time


def out(sight):
    (WORK/sight).mkdir(parents=True, exist_ok=True); return WORK/sight


def measure(sight, view, u0, u1, h0, h1, depth, ppm=12, ends=''):
    """the photograph straightened on one upright plane, with a metre grid: read bays and heights here"""
    F = atlas.Frame(atlas.config(sight)['frame']); q = atlas.config(sight)['views'][view]; A = json.loads((atlas.SKINS/f'{sight}.atlas.json').read_text())
    u0, u1, h0, h1, depth, ppm = map(float, (u0, u1, h0, h1, depth, ppm)); im = atlas.straight(F, A['views'][view], Image.open(atlas.photos(sight)/q['file']).convert('RGB'), u0, u1, h0, h1, depth, ppm, bool(ends)); d = ImageDraw.Draw(im)
    for m in range(int(np.ceil(u0)), int(u1)+1):
        if m % 5 == 0: x = (m-u0)*ppm; d.line((x, 0, x, im.height), (255, 0, 0) if m % 10 == 0 else (255, 160, 0)); d.text((x+2, 2), str(m), (255, 0, 0))
    for m in range(int(np.ceil(h0)), int(h1)+1):
        if m % 5 == 0: y = (h1-m)*ppm; d.line((0, y, im.width, y), (0, 90, 255) if m % 10 == 0 else (0, 200, 255)); d.text((2, y+1), str(m), (0, 0, 255))
    D = ROOT.parent/'budapest_source/hybrid'/sight; D.mkdir(parents=True, exist_ok=True); f = D/f'measure_{view}_{u0:.0f}_{h0:.0f}.jpg'; im.save(f, quality=90); print(f)


def fetch(sight, *words):
    import commons
    D = atlas.photos(sight); D.mkdir(parents=True, exist_ok=True)
    meta = json.loads((D/'meta.json').read_text()) if (D/'meta.json').exists() else {}
    P = commons.api('commons.wikimedia.org', action='query', generator='search', gsrsearch=' '.join(words)+' filetype:bitmap', gsrnamespace=6, gsrlimit=40, prop='imageinfo', iiprop='url|size|extmetadata', iiurlwidth=500).get('query', {}).get('pages', {}).values()
    for p in sorted(P, key=lambda p: p.get('index', 0)):
        if 'imageinfo' not in p: continue
        q = p['imageinfo'][0]; m = q.get('extmetadata', {}); g = lambda n: re.sub('<.*?>', '', str(m.get(n, {}).get('value', ''))).strip()
        lic = g('LicenseShortName'); title = p['title'][5:]
        if not re.match(r'(CC0|Public domain|CC BY(-SA)? [\d.]+)', lic) or q['width'] < 2000 or commons.INSIDE.search(title) or any(r['title'] == title for r in meta.values()): continue
        b = commons.get(q['thumburl']); time.sleep(1)
        if not b: continue
        n = str(len(meta)); (D/f'thumb_{n}.jpg').write_bytes(b); meta[n] = dict(title=title, w=q['width'], h=q['height'], url=q['url'], licence=lic, author=g('Artist')[:80])
    (D/'meta.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    sheet = Image.new('RGB', (1500, 260*((len(meta)+4)//5) or 260)); d = ImageDraw.Draw(sheet)
    for i, n in enumerate(meta):
        if (D/f'thumb_{n}.jpg').exists():
            im = Image.open(D/f'thumb_{n}.jpg').convert('RGB'); im.thumbnail((298, 244)); sheet.paste(im, (i % 5*300, i//5*260))
        d.text((i % 5*300+2, i//5*260+246), f"{n} {meta[n]['w']}x{meta[n]['h']} {meta[n]['title'][:36]}", fill='white')
    sheet.save(out(sight)/'sheet.jpg', quality=85); print(len(meta), 'photographs;', out(sight)/'sheet.jpg')


def get(sight, *picks):
    """get <sight> n=name ...: the full picture of thumbnail n as <name>.jpg"""
    import commons
    D = atlas.photos(sight); meta = json.loads((D/'meta.json').read_text())
    for pk in picks:
        n, name = pk.split('='); b = commons.get(meta[n]['url'])
        if not b: print('failed', name); continue
        (D/f'{name}.jpg').write_bytes(b); meta[n]['file'] = f'{name}.jpg'; print(name, meta[n]['w'], 'x', meta[n]['h']); time.sleep(2)
    (D/'meta.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1))


def zoom(sight, file, *boxes):
    im = Image.open(atlas.photos(sight)/file).convert('RGB'); rows = []
    for a in boxes or [f'0,0,{im.width},{im.height}']:
        x0, y0, x1, y1 = map(int, a.split(',')); k = 1400/(x1-x0); t = im.crop((x0, y0, x1, y1)).resize((1400, int((y1-y0)*k)), Image.LANCZOS); d = ImageDraw.Draw(t)
        st = 50 if x1-x0 < 900 else 100 if x1-x0 < 2500 else 500
        for x in range((x0//st+1)*st, x1, st): X = (x-x0)*k; d.line((X, 0, X, 10), fill='red'); d.text((X-10, 12), str(x), fill='red')
        for y in range((y0//st+1)*st, y1, st): Y = (y-y0)*k; d.line((0, Y, 10, Y), fill='red'); d.text((12, Y-5), str(y), fill='red')
        rows.append(t)
    s = Image.new('RGB', (1400, sum(t.height+8 for t in rows)), 'white'); y = 0
    for t in rows: s.paste(t, (0, y)); y += t.height+8
    s.save(out(sight)/'zoom.jpg', quality=88); print(out(sight)/'zoom.jpg')


def draw(sight):
    t, c = skin.model(sight)
    if (HERE/f'{sight}.json').exists(): F = atlas.Frame(atlas.config(sight)['frame'])
    else: F = atlas.Frame(dict(origin=(t.reshape(-1, 3).max(0)+t.reshape(-1, 3).min(0))[[0, 2]]/2, along=(1, 0), east=(0, 1))); print('no config yet; frame:', F.o.round(1).tolist(), 'along east(x), e south(z)')
    d = t[..., [0, 2]]-F.o; s = d@F.along; e = d@F.east; h = t[..., 1]
    nrm = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); nrm /= np.maximum(np.linalg.norm(nrm, axis=1), 1e-9)[:, None]
    light = .55+.45*np.abs(nrm@np.array((.4, .8, .45)))
    # name: across, up, nearness to the viewer
    for name, u, v, near, label in (('front', s, h, e, 's, h (seen from +e)'), ('back', -s, h, -e, '-s, h'), ('end_plus', -e, h, s, '-e, h (from +s)'), ('end_minus', e, h, -s, 'e, h (from -s)'), ('plan', s, -e, h, 's, -e (from above)')):
        u0, u1, v0, v1 = u.min()-3, u.max()+3, v.min()-3, v.max()+3; k = 2000/(u1-u0); k = min(k, 1400/(v1-v0))
        im = Image.new('RGB', (int((u1-u0)*k), int((v1-v0)*k)), 'white'); g = ImageDraw.Draw(im)
        for i in np.argsort(near.mean(1)):
            g.polygon([((u[i, j]-u0)*k, (v1-v[i, j])*k) for j in range(3)], fill=tuple(int(x*light[i]) for x in c[i]))
        step = 10 if u1-u0 < 200 else 20
        for x in range(int(u0//step+1)*step, int(u1), step): X = (x-u0)*k; g.line((X, 0, X, 12), fill='red'); g.text((X-8, 14), str(x), fill='red')
        for y in range(int(v0//10+1)*10, int(v1), 10): Y = (v1-y)*k; g.line((0, Y, 12, Y), fill='red'); g.text((14, Y-5), str(y), fill='red')
        g.text((40, im.height-14), label, fill='red'); im.save(out(sight)/f'{name}.png')
    print(out(sight))


def check(sight, *names):
    Q = atlas.config(sight); F = atlas.Frame(Q['frame']); A = json.loads((atlas.SKINS/f'{sight}.atlas.json').read_text()); t, _ = skin.model(sight)
    for name in names or list(A['views']):
        v = A['views'][name]; cam = v['cam']; m3 = F.mirror if v['mirror'] else (lambda X: X); px, z = F.project(cam, m3(t)); px = px.reshape(-1, 3, 2); z = z.reshape(-1, 3)
        Z = skin.zbuffer(px*.25, z, (cam['size'][0]//4, cam['size'][1]//4)); m = np.isfinite(Z)
        src = Q['views'][name].get('file') or Q['views'][Q['views'][name]['like']]['file']
        im = np.array(Image.open(atlas.photos(sight)/src).convert('RGB').resize((m.shape[1], m.shape[0])), float)
        edge = np.array(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES)) > 0
        Zf = np.where(m, Z, 1e4); step = (np.abs(np.diff(Zf, axis=0, prepend=Zf[:1])) > 2.5) & m
        im[m] = im[m]*.65+np.array((0, 255, 0))*.35; im[edge | step] = (255, 0, 0)
        x0, y0, x1, y1 = v['crop']; Image.fromarray(im.astype(np.uint8)).crop((x0//4, y0//4-30, x1//4, y1//4)).save(out(sight)/f'over_{name}.png'); print(out(sight)/f'over_{name}.png')


def top(sight):
    """the model from above under the mapped ground plan: red = outline, blue = courtyard. Prints what is roofed over or missing"""
    import math
    import shapely
    from shapely.geometry import LineString, Point, box
    F = atlas.Frame(atlas.config(sight)['frame']); z = np.load(ROOT/f'tools/budapest/models/{sight}.npz'); T = z['v'].reshape(-1, 3, 3).astype(float)
    C = z['c'].reshape(len(T), -1, z['c'].shape[-1])[:, 0, :3].astype(float); C = C if z['c'].dtype == np.uint8 else np.clip(C, 0, 1)*255
    o = np.array(F.place(0, 0, 0))[[0, 2]]; A = np.array(F.place(1, 0, 0))[[0, 2]]-o; E = np.array(F.place(0, 1, 0))[[0, 2]]-o
    P = np.stack(((T[..., [0, 2]]-o) @ A, (T[..., [0, 2]]-o) @ E), -1)
    s0, e0 = P.reshape(-1, 2).min(0)-20; s1, e1 = P.reshape(-1, 2).max(0)+20; k = 1600/max(s1-s0, e1-e0); size = (int((s1-s0)*k), int((e1-e0)*k))
    px = lambda q: [((s-s0)*k, (e-e0)*k) for s, e in q]
    im = Image.new('RGB', size, 'white'); d = ImageDraw.Draw(im); solid = Image.new('1', size); ds = ImageDraw.Draw(solid)
    h = T[..., 1].max(1); low = min(h.min()+.25*(h.max()-h.min()), atlas.config(sight).get('low', 1e9))      # paving and plinths do not count as built
    for i in np.argsort(h):
        d.polygon(px(P[i]), fill=tuple(int(x) for x in C[i]))
        if h[i] > low: ds.polygon(px(P[i]), fill=1, outline=1)
    solid = np.array(solid)

    def se(g):
        R = 6378137.0
        q = np.array([((p['lon']-19.0550)*math.pi/180*R*math.cos(math.radians(47.4975)), -(p['lat']-47.4975)*math.pi/180*R) for p in g if p]).reshape(-1, 2)-o
        return [(float(v @ A), float(v @ E)) for v in q]

    def rings(lines):
        return list(shapely.polygonize(list(getattr(shapely.line_merge(shapely.union_all([LineString(l) for l in lines if len(l) > 1])), 'geoms', [])) or
                                       [shapely.line_merge(shapely.union_all([LineString(l) for l in lines if len(l) > 1]))]).geoms) if lines else []

    def mask(g):
        m = Image.new('1', size); ImageDraw.Draw(m).polygon(px(g.exterior.coords), fill=1); return np.array(m)
    seen = set(); view_ = box(s0, e0, s1, e1)
    for f in [ROOT.parent/'budapest_source/city/osm/b.json']:      # the buildings
        try: els = json.loads(f.read_text())['elements']
        except (ValueError, KeyError, TypeError): continue
        for q in els:
            key = (q.get('type'), q.get('id')); tags = q.get('tags', {})
            if key in seen or 'building' not in tags: continue
            if q['type'] == 'way': outer, inner = [se(q.get('geometry', []))], []
            else: outer, inner = ([se(m.get('geometry', [])) for m in q.get('members', []) if (m.get('role') == 'inner') == w] for w in (False, True))
            if not any(len(l) > 1 and view_.intersects(LineString(l)) for l in outer): continue
            seen.add(key); O, I = rings(outer), rings(inner)
            for l in outer: d.line(px(l), (255, 0, 0), 2)
            for l in inner: d.line(px(l), (0, 0, 255), 2)
            if not O: continue
            whole = np.logical_or.reduce([mask(g) for g in O]); court = np.logical_or.reduce([mask(g) for g in I]) if I else np.zeros_like(whole); built = whole & ~court
            if not built.any() or solid[built].mean() < .15: continue      # a neighbour, not this sight
            name = tags.get('name', f'{key[0]} {key[1]}'); line = f'{name}: footprint missing {(built & ~solid).sum()/k/k:.0f} m2'
            if court.any(): line += f', courtyard roofed over {(court & solid).sum()/k/k:.0f} of {court.sum()/k/k:.0f} m2'
            print(line)
    f = out(sight)/'top.jpg'; im.save(f, quality=90); print(f)


def view(sight, *a):
    godot = 'godot'
    r = subprocess.run([godot, '--path', str(ROOT), '-s', 'tools/hybrid/view.gd', '--', sight, *a], capture_output=True, text=True)
    print('\n'.join(l for l in (r.stdout+r.stderr).splitlines() if 'ERROR' in l or 'view ok' in l))
    ims = [Image.open(ROOT/f'shots/{sight}/{n}.jpg').resize((800, 450)) for n in ('front', 'near', 'back', 'end_plus', 'end_minus', 'air')]
    s = Image.new('RGB', (1600, 1350))
    for i, im in enumerate(ims): s.paste(im, (i % 2*800, i//2*450))
    s.save(out(sight)/'view.jpg', quality=88); print(out(sight)/'view.jpg')


if __name__ == '__main__':
    step, sight, *rest = sys.argv[1:]
    {'fetch': fetch, 'get': get, 'zoom': zoom, 'draw': draw, 'atlas': atlas.build, 'skin': skin.build, 'check': check, 'view': view, 'measure': measure, 'top': top}[step](sight, *rest)

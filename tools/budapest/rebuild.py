"""The whole city from the files setup.py fetched, in the right order. Run it with ../budapest_source/venv/bin/python; after a stop run it again, it goes on where it was.
  rebuild.py              everything
  rebuild.py --core       only the inner city and the XII district
  rebuild.py --list       the stages and which are done
  rebuild.py --from X     do stage X and all after it again
  rebuild.py --no-photos  famous sights without photographs on them (nothing is fetched from Wikimedia Commons)
Settings: GODOT and BLENDER (the programs), BUDAPEST_DATE (day of the timetable, YYYYMMDD). Logs: data/rebuild/<stage>.log
After the first time, a change to the code only needs build.py (core) and blocks.py --bake (the rest)."""
import argparse, datetime, json, os, pickle, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
T = Path(__file__).resolve().parent; ROOT = T.parents[1]; SRC = ROOT.parent/'budapest_source'; OSM, MAP, DATA = SRC/'osm', SRC/'city/osm', ROOT/'data'; LOGS = DATA/'rebuild'; MODELS = T/'models'; HYBRID = ROOT/'tools/hybrid'; PY = sys.executable


def program(var, names):
    for n in (os.environ.get(var), *names):
        if n and (Path(n).exists() or shutil.which(n)): return n
    sys.exit(f'{var} not found: install it, or set {var}=<path to the program>')


def godot(): return program('GODOT', ['/Applications/Godot_4.8.app/Contents/MacOS/Godot', '/Applications/Godot.app/Contents/MacOS/Godot', 'godot4', 'godot'])
def blender(): return program('BLENDER', ['/Applications/Blender.app/Contents/MacOS/Blender', 'blender'])


def run(log, *cmd, ok=False, word=''):
    """a program with its output in data/rebuild/<log>.log"""
    LOGS.mkdir(parents=True, exist_ok=True); f = LOGS/f'{log}.log'; r = subprocess.run([str(c) for c in cmd], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', env=dict(os.environ, GODOT=godot()))
    with open(f, 'a') as o: o.write(f'$ {" ".join(map(str, cmd))}\n{r.stdout}\n')
    if (r.returncode or word not in r.stdout) and not ok: raise SystemExit(f'{r.stdout[-2500:]}\nFAILED: {Path(str(cmd[1])).name if len(cmd) > 1 else cmd[0]} (all of it in {f})')
    return r


py = lambda log, name, *a, **k: run(log, PY, T/f'{name}.py', *a, **k)


def maps():
    py('maps', 'mapdata')
    for n in ('flowerbeds', 'xmas', 'facing', 'refresh_core'): py('maps', n)


def ground():
    """The streets need the bridges, the bridges need the ground, the ground needs the streets: start without bridges and go round twice."""
    for n in ('fly', 'dip'):
        if not (MAP/f'{n}.json').exists(): (MAP/f'{n}.json').write_text('[]')
    for n in ('levels', 'roofs'):
        if not (MAP/f'{n}.json').exists(): (MAP/f'{n}.json').write_text('{}')
    DATA.mkdir(exist_ok=True); (DATA/'skins').mkdir(exist_ok=True); py('ground', 'kerbs')
    for turn in range(2):
        py('ground', 'roadplan'); py('ground', 'build_data', OSM, DATA, 'terrain'); py('ground', 'cityground')
        if not turn: py('ground', 'storeys')
        for n in ('flyovers', 'dips', 'subways'): py('ground', n)


def pictures():
    d = DATA/'tex'; d.mkdir(parents=True, exist_ok=True); py('pictures', 'pack_textures', SRC/'textures', d); py('pictures', 'twigs', d); py('pictures', 'leaves', d)
    py('pictures', 'skyphoto', SRC/'hdri/kloofendal_48d_partly_cloudy_puresky.hdr', 'high'); run('pictures', godot(), '--headless', '--path', ROOT, '--import', ok=True); run('pictures', godot(), '--headless', '--path', ROOT, '-s', 'tools/budapest/skyphoto.gd')


def makers(): return json.loads((T/'makers.json').read_text())      # Blender script -> the models it writes


def models():
    """models made by Blender, four at a time; only those that are not there"""
    M = makers(); todo = [s for s, out in M['models'].items() if not all((MODELS/f'{n}.npz').exists() for n in out)]
    def one(s): r = run('models_'+s, blender(), '-b', '--factory-startup', '--python-exit-code', '3', '-P', ROOT/f'tools/blender/{s}.py', ok=True); return s, r.returncode == 0 and all((MODELS/f'{n}.npz').exists() for n in M['models'][s])
    with ThreadPoolExecutor(4) as ex: bad = [s for s, ok in ex.map(one, todo) if not ok]
    if bad: raise SystemExit(f'not made: {", ".join(bad)} (see data/rebuild/models_<name>.log)')
    table = ROOT/'assets/budapest/blender.bin'
    for s in M['vehicles']:      # these add to one file, so one after the other
        mark = LOGS/f'{s}.made'
        if not table.exists() or not mark.exists(): run('models_'+s, blender(), '-b', '--factory-startup', '--python-exit-code', '3', '-P', ROOT/f'tools/blender/{s}.py'); mark.write_text('')
    print(f'  {len(todo)} scripts')


def sights(photos=True):
    """photographs from Wikimedia Commons on the famous sights; one that fails keeps its plain model"""
    names = sorted(p.stem for p in HYBRID.glob('*.json') if p.stem != 'photos'); plain = []
    if photos: run('sights', PY, HYBRID/'fetch_photos.py', ok=True)
    for n in names:
        done = photos
        for s in (f'{n}_flat', f'{n}_model'):
            if done and (HYBRID/f'{s}.py').exists(): done = run('sights', PY, HYBRID/f'{s}.py', ok=True).returncode == 0
        if not done:      # some models are written by the sight's own script, which does not read the pictures
            own = not (MODELS/f'{n}_base.npz').exists() and not (MODELS/f'{n}.npz').exists(); run('sights', PY, HYBRID/(f'{n}_model.py' if own else 'plain.py'), *([] if own else [n])); plain.append(n)
    if plain: print('  without photographs:', ', '.join(plain))


def timetable():
    G = SRC/'gtfs'; G.mkdir(exist_ok=True); sys.path.insert(0, str(T)); import timetable as tt
    py('timetable', 'trainlines'); day = lambda: pickle.load(open(G/'day.pkl', 'rb'))['lines'] if (G/'day.pkl').exists() else []; (G/'day.pkl').unlink(missing_ok=True)
    if (G/'bkk.zip').exists():
        d = datetime.date.today(); d += datetime.timedelta((1-d.weekday()) % 7 or 7)      # the next Tuesday, when the planned day is not in the file
        for date in dict.fromkeys([os.environ.get('BUDAPEST_DATE') or tt.DATE, *(f'{d+datetime.timedelta(7*k):%Y%m%d}' for k in range(4))]):
            py('timetable', 'timetable', '--date', date, ok=True)
            if len(day()) > 50: print('  timetable of', date); return
    pickle.dump(dict(date='', lines=[]), open(G/'day.pkl', 'wb')); print('  no timetable: only trains run on a schedule')


def core(): py('core', 'build')
def outer(): (LOGS/'outer.log').unlink(missing_ok=True); run('outer', PY, T/'blocks.py', '--bake')
def last(): py('last', 'boats', '--test', ok=True); py('last', 'citytraffic'); py('last', 'citylamps')


STAGES = dict(maps=maps, ground=ground, pictures=pictures, models=models, sights=sights, timetable=timetable, core=core, outer=outer, last=last)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--core', action='store_true'); ap.add_argument('--list', action='store_true'); ap.add_argument('--from', dest='first', choices=STAGES); ap.add_argument('--no-photos', action='store_true'); a = ap.parse_args()
    if not (SRC/'city').exists(): sys.exit('run tools/budapest/setup.py first')
    STATE = DATA/'rebuild.json'; done = json.loads(STATE.read_text()) if STATE.exists() else {}
    if a.first: done = {k: v for k, v in done.items() if list(STAGES).index(k) < list(STAGES).index(a.first)}
    todo = [s for s in STAGES if s not in done and not (a.core and s == 'outer')]
    if a.list: [print(f'{s:10}', f'done in {done[s]} s' if s in done else 'to do') for s in STAGES]; sys.exit()
    godot(); 'models' in todo and blender()
    for s in todo:
        t0 = time.time(); print(f'{s} ...', flush=True); (LOGS/f'{s}.log').unlink(missing_ok=True)
        STAGES[s](not a.no_photos) if s == 'sights' else STAGES[s](); print(f'{s}: {time.time()-t0:.0f} s', flush=True)
        if not (a.core and s == 'last'): done[s] = round(time.time()-t0); DATA.mkdir(exist_ok=True); STATE.write_text(json.dumps(done))
    print('ready: open the project in Godot and press F5, or run  godot --path .')

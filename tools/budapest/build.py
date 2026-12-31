"""Builds the city in the right order, and only the steps whose inputs changed.
  python tools/budapest/build.py            build what is out of date
  python tools/budapest/build.py --list     show what would run, and why
  python tools/budapest/build.py --from X   also redo step X and everything after it
  python tools/budapest/build.py --to X     stop after step X
  python tools/budapest/build.py --mark     accept the present files as up to date without building
Run it with ../budapest_source/venv/bin/python. A step is out of date when one of its own inputs changed or an earlier step it needs was run again.
Of the Python code only the functions count that really ran the last time (stamps.py): a comment, or a change to a house in an outer block, does not rebuild the core."""
import argparse, hashlib, json, os, shutil, subprocess, sys, time
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path
import stamps
TOOLS = Path(__file__).resolve().parent; ROOT = TOOLS.parent.parent; SRC = ROOT.parent/'budapest_source'; OSM = SRC/'osm'; CITYMAP = SRC/'city'/'osm'; DATA = ROOT/'data'; CITY = ROOT/'city'
GODOT = os.environ.get('GODOT', '/Applications/Godot_4.8.app/Contents/MacOS/Godot'); FONT = SRC/'fonts/BarlowCondensed-SemiBold.ttf'; STATE = DATA/'.build.json'; MIN_FREE = 4e9
py = lambda name, *a: [sys.executable, TOOLS/f'{name}.py', *a]
gd = lambda name, *a: [GODOT, *a, '--path', ROOT, '-s', f'scripts/budapest/{name}.gd']
code = lambda *n: [TOOLS/f'{k}.py' for k in n]
osm = lambda *n: [OSM/f'{k}.json' for k in n]
SHADERS = sorted((ROOT/'assets').rglob('*.gdshader*')); SHADERS = [p for p in SHADERS if p.suffix != '.uid']
# step: (command, own inputs, earlier steps, files that must be fresh afterwards, word its output must contain)
# citymap.py is shared by the last three map steps. villas.py is also read by build_data.py, but only for quarter(); after changing that function use --from data.
BUILD_DATA = [*sorted((ROOT/'tools/hybrid').glob('*.json')), ROOT/'tools/hybrid/atlas.py', ROOT/'tools/hybrid/skin.py', ROOT/'tools/hybrid/sheet_kit.py', SRC/'city/crowns.npy', SRC/'city/bushes.npy', SRC/'city/osm/satroofs.json', SRC/'city/osm/crops.npz', SRC/'city/osm/beds.json', SRC/'city/osm/xmas.json', *code('build_data', 'crowns', 'bushes', 'doors', 'flowerbeds', 'memorials', 'murals', 'rarities', 'crags', 'flatroofs', 'fields', 'extras', 'estates', 'sites', 'bays', 'fencing', 'corners', 'grading', 'drape', 'lanes', 'roadsmooth', 'lamps', 'trolley', 'treekinds', 'smallways', 'railways', 'flyovers', 'dips', 'subways', 'passages', 'railside', 'grounds', 'streams', 'stations', 'parliament', 'andrassy', 'citypark', 'budavar', 'hegyvidek', 'rozsadomb', 'obuda', 'kobanya', 'wekerle', 'southpest', 'ujpest', 'airport', 'airplan', 'eastpest', 'memento', 'southbuda', 'figures', 'gellert', 'innercity', 'boulevard', 'jewish', 'island', 'arenas', 'ruins', 'skyline', 'facts', 'pest', 'outerpest', 'northpest', 'ujbuda', 'bigshops', 'halls', 'galleries', 'newfronts', 'kit', 'oldbridges', 'wings', 'landuse', 'elevation', 'landmarks', 'streets', 'gardens', 'tidy', 'castle', 'meshio', 'region', 'xmas'), TOOLS/'altitude.json', *osm('a', 'ar', 'a2', 'b', 'br', 'b2', 'r', 'r2', 'f', 'm', 'sz2', 'sh2', 'om'), OSM/'cop30.npz', *sorted((TOOLS/'models').glob('*.npz')), *(CITYMAP/f'{k}.json' for k in ('t', 'w', 'l', 'r', 'u', 'fly', 'dip', 'under', 'roofs', 'x', 'g', 'e')), *sorted((OSM/'dem').glob('*.png'))]
STEPS = {
    'kerbs': (py('kerbs'), [*code('kerbs'), *(CITYMAP/f'{k}.json' for k in ('r', 'w', 'b'))], [], [SRC/'city/kerbs.json'], 'streets'),
    'plan': (py('roadplan'), [*code('roadplan', 'roadsmooth', 'lanes'), *(CITYMAP/f'{k}.json' for k in ('r', 'fly', 'dip'))], ['kerbs'], [SRC/'city/roadplan.json'], 'roads planned'),
    'ages': (py('ages'), [*code('ages'), *(CITYMAP/f'{k}.json' for k in ('b', 'r', 'roofs'))], [], [SRC/'city/ages.json'], 'ages guessed'),
    'heights': (py('build_data', OSM, DATA, 'terrain'), BUILD_DATA, ['plan'], [DATA/'height.bin'], 'terrain'),      # the ground alone, 20 s, so that the ground of the whole city, and with it the blocks, need not wait for the rest
    'ground': (py('cityground'), [*code('cityground', 'summits', 'blocks', 'banks', 'grading', 'crags', 'roadplan'), TOOLS/'altitude.json', TOOLS/'altitude_check.json', *(CITYMAP/f'{k}.json' for k in ('a', 'b', 'p', 'r', 'l', 'city')), *sorted((CITYMAP.parent/'dem').glob('*.tif'))], ['heights'], [DATA/'city_height.npz'], 'known heights'),
    'data': (py('build_data', OSM, DATA), BUILD_DATA,
             ['kerbs', 'plan', 'ages'], [DATA/'buildings.json', DATA/'meta.json', DATA/'height.bin', DATA/'street.bin', DATA/'inst.bin'], ''),
    'horizon': (py('horizon', OSM, DATA), [*code('horizon', 'outskirts', 'meshio'), *osm('ot', 'ow', 'or'), *sorted((OSM/'dem11').glob('*.png'))], ['ground'], [DATA/'horizon.bin', DATA/'horizon_mask.bin', DATA/'shore.png', DATA/'outblock.mesh'], ''),
    'traffic': (py('traffic', OSM, DATA), code('traffic', 'lanes', 'meshio', 'region'), ['data', 'kerbs'], [DATA/'traffic.json'], ''),
    'monuments': (py('monuments', OSM, DATA, FONT), [CITYMAP/'church.json', *code('monuments', 'churches', 'citypark', 'budavar', 'hegyvidek', 'rozsadomb', 'obuda', 'kobanya', 'wekerle', 'southpest', 'ujpest', 'airport', 'airplan', 'eastpest', 'memento', 'southbuda', 'figures', 'gellert', 'innercity', 'boulevard', 'jewish', 'island', 'arenas', 'facts', 'pest', 'outerpest', 'northpest', 'ujbuda', 'bigshops', 'newfronts', 'kit', 'meshio', 'region', 'citymap', 'kissvab', 'sashegy', 'svabhegy', 'szechenyi', 'orom', 'villas', 'bare'), *osm('kv', 'sh', 'sv', 'sv2', 'sz', 'om', 's')], ['traffic'], [DATA/'monuments.mesh', DATA/'villas.mesh', DATA/'names.png'], ''),
    'shops': (py('shops', OSM, DATA, FONT), [*code('shops', 'meshio', 'region'), *osm('s')], ['monuments'], [DATA/'shops.bin', DATA/'shops.png'], ''),
    'details': (py('details', OSM, DATA, FONT), [*code('details', 'plates', 'memorials', 'region', 'meshio', 'subways'), CITYMAP/'g.json', CITYMAP/'quarters.json', CITYMAP/'districts.json', *osm('m'), CITYMAP/'under.json'], ['shops'], [DATA/'detail.bin', DATA/'plates.png'], ''),
    'signs': (py('signs', ROOT), code('signs'), [], [ROOT/'assets/budapest/signs.png'], ''),
    'materials': (gd('make_materials'), [ROOT/'scripts/budapest/make_materials.gd', TOOLS/'windows.json', *SHADERS, *sorted((DATA/'tex').glob('*.png'))], ['data', 'horizon', 'details', 'signs'], [ROOT/'assets/budapest/terrain.tres', ROOT/'assets/budapest/ground.res'], 'materials ok'),
    'impostors': (gd('make_impostors'), [ROOT/f'scripts/budapest/{n}.gd' for n in ('make_impostors', 'tree_kit')], ['materials'], [ROOT/'assets/budapest/impostor.res'], 'impostors ok'),
    'bake': (gd('bake_city', '--headless'), [ROOT/f'scripts/budapest/{n}.gd' for n in ('bake_city', 'city_host', 'prop_kit', 'tree_kit', 'facade_detail', 'vehicle_kit', 'stream', 'coarse')]+[TOOLS/'windows.json']+sorted((ROOT/'scripts/world').glob('*.gd')), ['data', 'horizon', 'details'], [CITY/'core/base.scn', CITY/'core/region.res'], 'saved err=0'),
    'places': (py('places'), [*code('places', 'blocks', 'cityground'), *(CITYMAP/f'{k}.json' for k in ('a', 'b', 'p', 'r', 'u', 'districts'))], [], [CITY/'places.json'], 'places'),
    'lights': (py('citylamps'), code('citylamps', 'lamps', 'skylight'), ['data'], [CITY/'lamps.bin', CITY/'glows.json', CITY/'sky'/'info.json'], 'lamps'),
    'sounds': (py('sounds'), [*code('sounds'), *(CITYMAP/f'{k}.json' for k in ('a', 'b', 'f', 'u'))], [], [CITY/'sounds'/'sounds.json'], 'sounds'),
    'map': (py('mapimage'), [*code('mapimage', 'cityground', 'blocks'), *(CITYMAP/f'{k}.json' for k in ('a', 'b', 'l', 'r', 'u', 'districts'))], ['horizon'], [DATA/'map.png', CITY/'map.json'], 'map'),
    'mapres': (gd('make_map', '--headless'), [ROOT/'scripts/budapest/make_map.gd'], ['map'], [CITY/'map.res'], 'map ok'),
    'net': (py('citytraffic'), [*code('citytraffic', 'cyclepaths', 'levelcross', 'waiting', 'traffic', 'trafficlights', 'blocks', 'boats', 'lines', 'linesigns', 'timetable'), *sorted((ROOT.parent/'budapest_source'/'gtfs').glob('*.pkl'))], ['data', 'traffic', 'monuments'], [CITY/'traffic.json', CITY/'signs.png'], 'blocks and the core'),
}
# steps that read only a few files of the steps before them: they run again only if one of these is different
PICTURES = ('ground.png', 'horizon.png', 'shore.png', 'horizon.json', 'meta.json', 'plates.png', 'names.png', 'details.png', 'shops.png')
VIA = {'ground': lambda: [DATA/'height.bin'], 'materials': lambda: [*(DATA/n for n in PICTURES), *(f for p in sorted(DATA.glob('*.json')) if p.with_suffix('.png').exists() and p.with_suffix('.png').name not in PICTURES for f in (p, p.with_suffix('.png'))), ROOT/'assets/budapest/signs.png', *sorted((DATA/'skins').glob('*'))]}
AFTER = {'data': ['ground'], 'signs': ['data'], 'places': ['data'], 'materials': ['places'], 'bake': ['materials', 'impostors'], 'mapres': ['bake']}      # only one Godot at a time, and the bake with the new materials

def sig(p):      # code by content; big map files by size and date
    if not p.exists(): return None
    s = p.stat(); return hashlib.md5(p.read_bytes()).hexdigest() if s.st_size < 2e6 else f'{s.st_size} {s.st_mtime_ns}'
_version = []
def version():
    if not _version: _version.append(subprocess.run([GODOT, '--version'], capture_output=True, text=True).stdout.strip().split('\n')[-1])
    return _version[0]
def signature(name): return {**{str(p.relative_to(ROOT.parent)): sig(p) for p in STEPS[name][1]}, **({'Godot version': version()} if STEPS[name][0][0] == GODOT else {})}
def save(st): STATE.write_text(json.dumps(st, indent=0))
traced = lambda name: STEPS[name][0][0] == sys.executable and name not in ('kerbs', 'plan', 'ages', 'signs', 'sounds')      # short ones and those run by hand go by their files
def noted(name):
    """what ran in the step just finished: functions by file, and the numbers in modules that were only read as text"""
    q = json.loads((DATA/f'.note_{name}.json').read_text())
    if q['odd']: return None
    text = [p for p in q['read'] if p.endswith('.py') and p.startswith(str(TOOLS))]
    return dict(versions=stamps.versions(), code=q['code'], text={Path(p).name: stamps.numbers(p) for p in text})
def moved(t):
    """names of the modules whose code is no longer what ran"""
    if t['versions'] != stamps.versions(): return ['versions of Python packages']
    return sorted({Path(f).name for f, m in t['code'].items() if not set(m) <= stamps.marks(str(ROOT.parent/f))} | {f for f, h in t['text'].items() if not (TOOLS/f).exists() or stamps.numbers(TOOLS/f) != h})
def via(name): return stamps.md5(repr([(p.name, stamps.md5(p.read_bytes())) for p in VIA[name]() if p.exists()]).encode())
def why(name, st, rerun):
    now = signature(name); gone = [k for k, v in now.items() if v is None]
    if gone: sys.exit(f'{name}: input missing: {", ".join(gone)}')
    old = st.get(name)
    if any(d in rerun for d in STEPS[name][2]) and not (name in VIA and old and old.get('via') == via(name)): return 'after '+', '.join(d for d in STEPS[name][2] if d in rerun)
    if old is None: return 'never built'
    t = old.get('ran'); ch = [k for k in {*now, *old} if k not in ('ran', 'via') and now.get(k) != old.get(k) and not (t and k.endswith('.py'))]+(moved(t) if t else [])
    if ch: return 'changed: '+', '.join(Path(k).name for k in sorted(ch)[:4])+(f' and {len(ch)-4} more' if len(ch) > 4 else '')
    lost = [p.name for p in STEPS[name][3] if not p.exists()]
    return 'missing: '+', '.join(lost) if lost else ''

def run(name):
    cmd, _, _, outs, word = STEPS[name]; t0 = time.time(); free = shutil.disk_usage(ROOT).free
    if free < MIN_FREE: sys.exit(f'{name}: only {free/1e9:.1f} GB free on the disk, stopping (limit {MIN_FREE/1e9:.0f} GB)')
    if traced(name): cmd = [cmd[0], TOOLS/'stamps.py', DATA/f'.note_{name}.json', *cmd[1:]]
    r = subprocess.run([str(c) for c in cmd], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace')
    (DATA/f'.log_{name}.txt').write_text(r.stdout)
    stale = [p.name for p in outs if not p.exists() or p.stat().st_mtime < t0-1]; bad = 'SCRIPT ERROR' in r.stdout or 'Parse Error' in r.stdout
    if r.returncode or bad or stale or word not in r.stdout:      # Godot can fail and still return 0
        print(r.stdout[-3000:]); sys.exit(f'{name} FAILED (code {r.returncode}{", script error" if bad else ""}{", not written: "+", ".join(stale) if stale else ""})')
    print(f'{name}: {time.time()-t0:.0f} s', flush=True)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--list', action='store_true'); ap.add_argument('--mark', action='store_true'); ap.add_argument('--from', dest='first', choices=STEPS); ap.add_argument('--to', choices=STEPS); a = ap.parse_args()
    DATA.mkdir(exist_ok=True); CITY.mkdir(exist_ok=True); st = json.loads(STATE.read_text()) if STATE.exists() else {}
    if a.mark: save({n: signature(n) for n in STEPS}); sys.exit('marked as up to date')
    rerun, due, now = set(), set(), {}
    for n in STEPS:      # monuments.py adds to the files of build_data.py and traffic.py: run again without them it would add everything twice
        if n == a.first or why(n, st, due): due.add(n)
        if n == a.to: break
    fresh = 'monuments' in due; todo = list(STEPS)[:list(STEPS).index(a.to)+1] if a.to else list(STEPS); running, failed = {}, None
    def reason(n): return 'asked for' if n == a.first else why(n, st, rerun) or ('monuments needs it fresh' if n == 'data' and fresh else '')
    with ThreadPoolExecutor(4) as ex:      # steps that do not need each other run side by side
        while todo and not failed or running:
            for n in [] if failed else list(todo):
                if any(d in todo or d in running.values() for d in (*STEPS[n][2], *AFTER.get(n, ()))): continue
                todo.remove(n); w = reason(n)
                if not w: continue
                rerun.add(n); print(f'{n}: {w}', flush=True)
                if a.list: continue
                st.pop(n, None)      # a step that fails stays out of date
                for d in STEPS:
                    if n in STEPS[d][2] and d not in VIA: st.pop(d, None)      # and so do the steps that use it, also when --to or a fault stops before them
                save(st); now[n] = signature(n); running[ex.submit(run, n)] = n
            for f in wait(running, return_when=FIRST_COMPLETED)[0] if running else ():
                n = running.pop(f)
                if f.exception(): failed = failed or f.exception()
                else: t = noted(n) if traced(n) else None; st[n] = dict(now[n], **({'ran': t} if t else {}), **({'via': via(n)} if n in VIA else {})); save(st)
    if failed: raise failed
    print('up to date' if not rerun else f'{len(rerun)} steps {"to run" if a.list else "done"}')

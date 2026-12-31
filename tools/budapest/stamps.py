"""What was a block made from? blocks.py runs every step through this file, which notes the functions that ran and the files that were read. With that note a later run
knows which blocks a change can touch, and leaves the others alone. In data/blocks/<name>/: made.json (code, files, piece of the map), baked.json (data, scripts, Godot).
  python tools/budapest/stamps.py               which blocks are out of date, and why
A function counts as changed when what it does changes, not when a comment does. A change in a table at the top of a module touches every block that loads the module.
Not noticed: a file that did not exist before and is only asked for with exists(). blocks.py --all builds everything regardless."""
import hashlib, json, os, re, sys, time, types
from functools import lru_cache
from pathlib import Path
TOOLS = Path(__file__).resolve().parent; ROOT = TOOLS.parent.parent; HOME = ROOT.parent; BLOCKS = ROOT/'data'/'blocks'; NOTES = ('log.txt', 'bake.txt', 'made.json', 'baked.json')
md5 = lambda b: hashlib.md5(b).hexdigest()
FORKS = {'streets.py': ('streets.py', 'meshio.py')}      # modules that hand work to other processes, which cannot be watched -> the modules that work there; these count as a whole


# ---------------------------------------------------------------- code
def canon(c):
    if isinstance(c, types.CodeType): return f'<{c.co_name}>'
    if isinstance(c, tuple): return '('+','.join(map(canon, c))+')'
    if isinstance(c, frozenset): return '{'+','.join(sorted(map(canon, c)))+'}'      # sets of words have another order in every run
    return f'{type(c).__name__}:{c!r}'
def mark(c): return md5(repr((c.co_name, c.co_code, canon(c.co_consts), c.co_names, c.co_varnames, c.co_freevars, c.co_cellvars, c.co_argcount, c.co_kwonlyargcount, c.co_posonlyargcount, c.co_flags, c.co_exceptiontable)).encode())[:12]
def deep(c): return mark(c)+''.join(deep(k) for k in c.co_consts if isinstance(k, types.CodeType))      # with the functions inside it
@lru_cache(None)
def functions(f):
    """{(name, line): marks} of all functions of a file as it is now; those on one line with one name count together"""
    out = {}; todo = [compile(Path(f).read_bytes(), str(f), 'exec', dont_inherit=True)]
    while todo: c = todo.pop(); out.setdefault((c.co_qualname, c.co_firstlineno), []).append(mark(c)); todo += [k for k in c.co_consts if isinstance(k, types.CodeType)]
    return out
@lru_cache(None)
def marks(f): return {m for v in functions(f).values() for m in v} if Path(f).exists() else set()


# ---------------------------------------------------------------- in the process of a step
class Clock:
    """Where does a step spend its time? Looks twenty times a second at what runs; data/.time_<step>.txt: seconds by line of the step's own file, and by function."""
    def __init__(s, note):
        import threading; s.out = Path(note).with_name(Path(note).name.replace('.note_', '.time_').replace('.json', '.txt')); s.main = threading.main_thread().ident; s.top, s.fn, s.line, s.on, s.last = {}, {}, {}, True, time.time(); threading.Thread(target=s.look, daemon=True).start()
    def slow(s, k):
        """a function that takes three times as long as last time (and over a minute): noted at once in data/round/slow.txt, while it still runs"""
        if s.old is None:
            f = s.out.with_suffix('.json')
            try: s.old = json.loads(f.read_text())
            except (OSError, ValueError): s.old = {}
        n = f'{k[0]}:{k[1]}'
        if n in s.said or s.fn[k] < max(60., 3*s.old.get(n, 20.)): return
        s.said.add(n); f = s.out.parent/'round'/'slow.txt'
        if f.parent.is_dir():
            with open(f, 'a') as o: o.write(f"{time.strftime('%d %H:%M')} {s.out.stem[6:]}: {n} runs for {s.fn[k]:.0f} s, last time {s.old.get(n, 0.):.0f} s\n")
    old = None; said = set()
    def look(s):
        while s.on:
            time.sleep(.05); f = sys._current_frames().get(s.main); now = time.time(); d = now-s.last; s.last = now; inner = outer = spot = None
            while f is not None:
                c = f.f_code
                if c.co_filename.startswith(str(TOOLS)) and not c.co_filename.endswith('/stamps.py'): inner = inner or (Path(c.co_filename).name, c.co_name); spot = spot or (Path(c.co_filename).name, f.f_lineno); outer = (Path(c.co_filename).name, f.f_lineno)
                f = f.f_back
            for t, k in ((s.fn, inner), (s.top, outer), (s.line, spot)): t[k] = t.get(k, 0.)+d
            if inner: s.slow(inner)
    def stop(s):
        s.on = False; s.out.with_suffix('.json').write_text(json.dumps({f'{k[0]}:{k[1]}': round(v, 1) for k, v in s.fn.items() if k and v > 1})); row = lambda t, n: '\n'.join(f'{v:7.1f}  {k[0]}:{k[1]}' if k else f'{v:7.1f}  -' for k, v in sorted(t.items(), key=lambda q: -q[1])[:n]); s.out.write_text('seconds by line of the step\n'+row(s.top, 60)+'\n\nseconds by function (its own and what it calls outside this folder)\n'+row(s.fn, 60)+'\n\nseconds by line in any file of this folder\n'+row(s.line, 60)+'\n')
def run(note, step, *args):
    import runpy
    t0 = time.time(); ran, read, odd, forks = set(), set(), [], []; me = str(TOOLS); up = str(HOME)
    def start(c, _):
        if c.co_filename.startswith(me): ran.add((c.co_filename, c.co_qualname, c.co_firstlineno))
        return sys.monitoring.DISABLE
    def heard(event, a):
        if event == 'open' and isinstance(a[0], (str, bytes, os.PathLike)) and not (isinstance(a[1], str) and set(a[1]) & set('wax+')):
            p = os.path.abspath(os.fsdecode(a[0]))
            if p.startswith(up): read.add(p)
        elif event in ('os.fork', 'os.forkpty'): forks.append(1)
        elif event in ('subprocess.Popen', 'os.posix_spawn', 'os.exec', 'os.system'): odd.append(event)
    M = sys.monitoring; M.use_tool_id(M.COVERAGE_ID, 'stamps'); M.register_callback(M.COVERAGE_ID, M.events.PY_START, start); M.set_events(M.COVERAGE_ID, M.events.PY_START); sys.addaudithook(heard)
    sys.argv = [step, *args]; clock = Clock(note) if Path(note).name.startswith('.note_') else None      # steps of the core
    try: runpy.run_path(step, run_name='__main__')
    finally:
        if clock: clock.stop()
        M.set_events(M.COVERAGE_ID, 0); code = {}
        for f, n, l in ran:
            if f.endswith(('/stamps.py', '/memo.py')) or f.endswith('/blocks.py') and n == '<module>': continue      # they keep books, they do not shape anything; of blocks.py its functions count, not its command line
            code.setdefault(f, set()).update(['changed meanwhile'] if os.stat(f).st_mtime > t0-1 else functions(f).get((n, l)) or ['not found'])
        whole = set(getattr(sys.modules.get('memo'), 'USED', ()))
        if forks: known = {k for k in FORKS if str(TOOLS/k) in code}; whole |= {str(TOOLS/f) for k in known for f in FORKS[k]}; odd += [] if known else ['fork']
        for f in whole: code.setdefault(f, set()).update(marks(f) if os.stat(f).st_mtime < t0-1 else ['changed meanwhile'])      # all of it: results from the cache
        Path(note).write_text(json.dumps(dict(code={os.path.relpath(f, HOME): sorted(m) for f, m in code.items()}, read=sorted(read), odd=odd)))


# ---------------------------------------------------------------- files
class Files:
    """md5 of files, remembered by size and date"""
    def __init__(s): s.f = ROOT/'data'/'pieces'/'digests.json'; s.d = json.loads(s.f.read_text()) if s.f.exists() else {}; s.n = len(s.d); s.new = False
    def __call__(s, p):
        try: q = os.stat(p)
        except OSError: return 'gone'
        k = os.path.relpath(p, HOME); o = s.d.get(k)
        if not o or o[:2] != [q.st_size, q.st_mtime_ns]: h = hashlib.file_digest(open(p, 'rb'), 'md5').hexdigest(); o = s.d[k] = [q.st_size, q.st_mtime_ns, h]; s.new = True
        return o[2]
    def save(s):
        if s.new: s.f.parent.mkdir(exist_ok=True); t = s.f.with_suffix(f'.{os.getpid()}.tmp'); t.write_text(json.dumps(s.d)); t.replace(s.f); s.new = False
def numbers(p, ids=None):
    """of a module that is read as text only the numbers count (houses drawn by hand), and only those of houses in this block"""
    k = {int(k) for k in re.findall(r'\b\d{5,}\b', Path(p).read_text())}; return md5(repr(sorted(k if ids is None else k & ids)).encode())
@lru_cache(None)
def versions(): import numpy, scipy, shapely, PIL; return [sys.version.split()[0], numpy.__version__, scipy.__version__, shapely.__version__, shapely.geos_version_string, PIL.__version__]
@lru_cache(None)
def cutting():      # the part of blocks.py that shapes the result
    import blocks; f = functions(str(TOOLS/'blocks.py')); own = ('clip', 'cut_line', 'shrink', 'trim', 'build')
    return md5(repr([sorted(m for (n, _), v in f.items() if n.split('.')[0] in own for m in v), blocks.SIZE, blocks.PAD, blocks.CELL, blocks.SNAP, blocks.STEPS, sorted(marks(str(TOOLS/'meshio.py')))]).encode())


_ground = {}
def ground(name):
    """the part of data/city_height.npz that a block sees: its surroundings and 600 m more, for the far ends of bridges"""
    import blocks, numpy as np; p = ROOT/'data'/'city_height.npz'; P = _ground.setdefault('plan', blocks.plan())
    if name not in P or not p.exists(): return None
    if _ground.get('at') != p.stat().st_mtime_ns: q = np.load(p); _ground.update(at=p.stat().st_mtime_ns, h=q['h'], x0=float(q['x0']), z0=float(q['z0']))
    x0, z0, x1, z1 = P[name]; m = blocks.PAD+600; a, b, c, d = (int(v//12.5) for v in (x0-m-_ground['x0'], z0-m-_ground['z0'], x1+m-_ground['x0'], z1+m-_ground['z0'])); return md5(_ground['h'][max(b, 0):d+1, max(a, 0):c+1].tobytes())
def write(name, out, notes, piece, ids, t0, work):
    """after the build of a block: its made.json"""
    F = Files(); code, read, odd = {}, set(), []
    for n in notes: q = json.loads(Path(n).read_text()); odd += q['odd']; read |= set(q['read']); [code.setdefault(f, set()).update(m) for f, m in q['code'].items()]
    skip = (str(work), str(ROOT/'data'/'.memo'), str(ROOT/'data'/'pieces')); files = {}
    for p in sorted(read):
        if p.startswith(skip) or '__pycache__' in p or '/venv/' in p or not os.path.isfile(p): continue
        r = os.path.relpath(p, HOME)
        if p.endswith('.py'):
            if p in {str(HOME/f) for f in code} or p.startswith(str(TOOLS)): files[r] = numbers(p, ids)
        elif p.endswith('/city_height.npz') and ground(name): files[r] = ground(name)
        else: files[r] = F(p) if os.stat(p).st_mtime < t0 else 'changed meanwhile'
    (Path(out)/'made.json').write_text(json.dumps(dict(versions=versions(), cutting=cutting(), piece=piece, code={f: sorted(m) for f, m in sorted(code.items())}, files=files, odd=odd), separators=(',', ':')))


def why(name, F, piece, ids, out=BLOCKS):
    """None if the block is as it would be built now, or the reason"""
    try: q = json.loads((Path(out)/name/'made.json').read_text())
    except (OSError, ValueError): return 'no note of its last build'
    if q['odd']: return 'started other programs'
    if q['versions'] != versions(): return 'other versions of Python or its packages'
    if q['cutting'] != cutting(): return 'blocks.py or meshio.py'
    if q['piece'] != piece: return 'map'
    bad = [Path(f).name for f, m in q['code'].items() if not f.endswith(('/stamps.py', '/memo.py')) and not set(m) <= marks(str(HOME/f))]
    bad += [Path(f).name for f, h in q['files'].items() if (numbers(HOME/f, ids) if f.endswith('.py') and (HOME/f).exists() else f.endswith('/city_height.npz') and ground(name) or F(HOME/f)) != h]
    return ', '.join(sorted(set(bad))) or None


def accept(names, F, src, how, out=BLOCKS, only=None):
    """for changes proven to have no effect (the same files, byte for byte, in some blocks): blocks that are out of date only because of these modules or scripts count as up to date"""
    n = 0
    if any(f.endswith('.gd') for f in names):
        for b in src.i['md5']:
            if unbaked(b, F, how, out) == 'scripts or Godot' and data(b, F, out) == json.loads((Path(out)/b/'baked.json').read_text())['data']: baked(b, F, how, out); n += 1
    for b in only or src.i['md5']:
        w = why(b, F, src.i['md5'][b], src.ids(b), out)
        if not w or not set(w.split(', ')) <= set(names): continue
        p = Path(out)/b/'made.json'; q = json.loads(p.read_text())
        for f in q['code']:
            if Path(f).name in names and not set(q['code'][f]) <= marks(str(HOME/f)): q['code'][f] = sorted(set(q['code'][f]) & marks(str(HOME/f)) if f.endswith('/blocks.py') else marks(str(HOME/f)))      # which of its functions run now is not known: all of them count
        for f in q['files']:      # city_height.npz: the ground of these blocks was compared and is the same
            if f.endswith('/city_height.npz') and 'city_height.npz' in names: q['files'][f] = ground(b)
        p.write_text(json.dumps(q, separators=(',', ':'))); n += 1
    return n


def adopt(F, src, how, notes=ROOT/'data'/'.notes', out=BLOCKS):
    """on the other Mac: the notes of the first one count for every block whose data is the same there"""
    n = 0
    for b in src.i['md5']:
        if not (why(b, F, src.i['md5'][b], src.ids(b), out) or unbaked(b, F, how, out)): continue
        try: q = json.loads((notes/b/'baked.json').read_text()); made = (notes/b/'made.json').read_bytes()
        except (OSError, ValueError): continue
        if (Path(out)/b).is_dir() and data(b, F, out) == q['data'] and (ROOT/'city'/b/'region.res').exists(): (Path(out)/b/'made.json').write_bytes(made); (Path(out)/b/'baked.json').write_text(json.dumps(q)); n += 1
    F.save(); return n


# ---------------------------------------------------------------- scenes
@lru_cache(None)
def scripts():
    """the scripts that bake_city.gd uses, directly or through others, and the tables they load"""
    G = {p.stem: p for p in (ROOT/'scripts').rglob('*.gd')}; T = {p: p.read_text() for p in G.values()}; named = {m[1]: p for p, t in T.items() if (m := re.search(r'^class_name (\w+)', t, re.M))}; todo, seen = [ROOT/'scripts/budapest/bake_city.gd'], set()
    while todo:
        p = todo.pop()
        if p in seen or not p.is_file(): continue
        seen.add(p)
        if p.suffix != '.gd': continue
        t = re.sub(r'(?m)(^|\s)#.*$', '', T.get(p) or p.read_text())
        todo += [named[w] for w in set(re.findall(r'\b[A-Z]\w+', t)) & named.keys()]+[ROOT/w for w in re.findall(r'res://((?:assets|scripts|tools)/[\w./-]+\.(?:gd|json|bin|txt))', t)]
    return sorted(seen)
def baking(godot): return md5(repr([godot, [(str(p.relative_to(ROOT)), md5(p.read_bytes())) for p in scripts()]]).encode())
def data(name, F, out=BLOCKS): return md5(repr([(p.name, F(p)) for p in sorted((Path(out)/name).iterdir()) if p.is_file() and p.name not in NOTES]).encode())
def baked(name, F, how, out=BLOCKS): (Path(out)/name/'baked.json').write_text(json.dumps(dict(how=how, data=data(name, F, out))))
def unbaked(name, F, how, out=BLOCKS):
    try: q = json.loads((Path(out)/name/'baked.json').read_text())
    except (OSError, ValueError): return 'no note of its last scene'
    if not all((ROOT/'city'/name/f).exists() for f in ('base.scn', 'region.res')): return 'no scene'
    return 'scripts or Godot' if q['how'] != how else 'data' if q['data'] != data(name, F, out) else None


if __name__ == '__main__':
    if len(sys.argv) > 2: run(*sys.argv[1:])
    else: import blocks; blocks.report()

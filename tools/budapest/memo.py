"""Remembers the results of slow geometry between builds, for the core and for each block. A result is used again only if all its inputs and the code that made it are the same, byte for byte.
data/.memo can be deleted at any time; the next build is then slower, not different."""
import hashlib, os, pickle
from pathlib import Path
import shapely
from region import BLOCK
from stamps import deep

ALL = Path(__file__).resolve().parents[2]/'data'/'.memo'; DIR = ALL/BLOCK['name'] if BLOCK else ALL      # ALL: what every block and the core share
USED = set()
def source(f): f = str(Path(f).resolve()); USED.add(f); return Path(f).read_bytes()      # the code behind a remembered result: when that is used again the code does not run, but stamps.py must know that the block hangs on it
def code(*fs): USED.update(str(Path(f.__code__.co_filename).resolve()) for f in fs); return ''.join(deep(f.__code__) for f in fs)      # the same for single functions
def key(*parts):
    h = hashlib.md5(shapely.__version__.encode())
    for p in parts:
        b = p if isinstance(p, bytes) else Path(p).read_bytes() if isinstance(p, Path) else b'|'.join(shapely.to_wkb(q) for q in p) if isinstance(p, (list, tuple)) else shapely.to_wkb(p) if isinstance(p, shapely.Geometry) else repr(p).encode()
        h.update(b'%d:' % len(b)); h.update(b)
    return h.hexdigest()
def _load(name, d=None):
    try: return pickle.loads(((d or DIR)/f'{name}.pkl').read_bytes())
    except Exception: return None      # none yet, or cut off half way: made again
def _save(name, v, d=None): d = d or DIR; d.mkdir(parents=True, exist_ok=True); t = d/f'{name}.{os.getpid()}.tmp'; t.write_bytes(pickle.dumps(v, protocol=5)); t.replace(d/f'{name}.pkl')      # blocks are built side by side
def once(on, name, parts, make):
    """make() or its result from the last build; only the newest result of each name is kept. parts: all it depends on, also code(...) of the functions that make calls"""
    if not on: return make()
    k = key(code(make), *parts); old = _load(name)
    if old and old[0] == k: return old[1]
    v = make(); _save(name, (k, v)); return v
def shared(name, files, code, make):
    """something read from whole files of the map, the same for all blocks: read again only when the files or the code change"""
    k = key(code, *(f'{f} {(q := Path(f).stat()).st_size} {q.st_mtime_ns}' for f in files)); old = _load(name, ALL)
    if old and old[0] == k: return old[1]
    v = make(); _save(name, (k, v), ALL); return v
class Many:
    """the same for thousands of small results, saved together; what a build does not ask for is forgotten"""
    def __init__(s, on, name): s.on, s.name, s.old, s.new = on, name, (_load(name) or {}) if on else {}, {}
    def get(s, parts, make):
        if not s.on: return make()
        k = key(*parts)
        if k not in s.new: s.new[k] = s.old[k] if k in s.old else make()
        return s.new[k]
    def save(s):
        if s.on and s.new.keys() != s.old.keys(): _save(s.name, s.new)

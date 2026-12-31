"""Fetches everything the build reads, into ../budapest_source beside this folder. Only needs Python 3.12 and the network:
  python3 tools/budapest/setup.py                 all of it (about 500 MB); finished files are kept, so it can simply be run again
  python3 tools/budapest/setup.py --no-timetable  without the timetable of BKK: then only trains run on a schedule
  python3 tools/budapest/setup.py --list          what it would fetch, from where, under which licence
BUDAPEST_RELEASE=<folder or address> takes the three release files from somewhere else."""
import hashlib, json, os, shutil, subprocess, sys, tarfile, tempfile, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; SRC = ROOT.parent/'budapest_source'
RELEASE = os.environ.get('BUDAPEST_RELEASE', 'https://github.com/kukasaut0/budapest-godot/releases/download/data-v1'); SUMS = json.loads((HERE/'release.json').read_text())
TILES = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium'; DEM = 'https://copernicus-dem-30m.s3.amazonaws.com'; COP = 'Copernicus_DSM_COG_10_N47_00_E0{}_00_DEM'
FILES = [      # address, place under budapest_source, sha256 (None: changes at the source), licence
    *((f'{DEM}/{COP.format(e)}/{COP.format(e)}.tif', f'city/dem/{COP.format(e)}.tif', s, 'Copernicus GLO-30, free with notice') for e, s in ((18, '@18'), (19, '@19'))),
    ('https://raw.githubusercontent.com/google/fonts/main/ofl/barlowcondensed/BarlowCondensed-SemiBold.ttf', 'fonts/BarlowCondensed-SemiBold.ttf', '7b619d14bc2327509a9ef32b0890f709626f7ecc9ff61191c2a4314c5499d2d9', 'SIL Open Font License'),
    ('https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/8k/kloofendal_48d_partly_cloudy_puresky_8k.hdr', 'hdri/kloofendal_48d_partly_cloudy_puresky.hdr', '@hdr', 'CC0'),
    *((f'{TILES}/14/{x}/{y}.png', f'osm/dem/{x}_{y}.png', None, 'Terrain Tiles, see DATA_LICENSES.md') for x in range(9052, 9061) for y in range(5726, 5732)),
    *((f'{TILES}/11/{x}/{y}.png', f'osm/dem11/{x}_{y}.png', None, 'Terrain Tiles, see DATA_LICENSES.md') for x in range(1130, 1135) for y in range(713, 719))]
BKK = ('https://bkk.hu/gtfs/budapest_gtfs.zip', 'gtfs/bkk.zip', None, "BKK's own terms: read them at bkk.hu before sharing anything made from it")


def digest(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        while b := f.read(1 << 20): h.update(b)
    return h.hexdigest()


def fetch(u, to, want=None):
    """one file, kept only when it is whole"""
    if to.exists() and (want is None or digest(to) == want): return 'there'
    to.parent.mkdir(parents=True, exist_ok=True); part = to.with_name(to.name+'.part')
    for t in range(5):
        try:
            if '://' in u:
                with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'generic-client/1.0'}), timeout=90) as r, open(part, 'wb') as f:
                    shutil.copyfileobj(r, f, 1 << 20); size = r.headers.get('Content-Length')
                if size and int(size) != part.stat().st_size: raise OSError('cut short')
            else: shutil.copy(u, part)
            break
        except Exception as e:
            if t == 4 or getattr(e, 'code', 0) in (401, 403, 404): part.unlink(missing_ok=True); sys.exit(f'could not fetch {u}: {e}')
            time.sleep(3*(t+1))
    if want and digest(part) != want: part.unlink(); sys.exit(f'{u}: not the expected file (checksum)')
    part.replace(to); return 'fetched'


def python():
    P = SRC/'venv/bin/python'
    if not P.exists():
        if sys.version_info[:2] < (3, 12): sys.exit('Python 3.12 or newer is needed')
        SRC.mkdir(parents=True, exist_ok=True); subprocess.run([sys.executable, '-m', 'venv', SRC/'venv'], check=True)
    subprocess.run([P, '-m', 'pip', 'install', '-q', '--disable-pip-version-check', '-r', ROOT/'requirements.txt'], check=True); return P


def main():
    known = SUMS['known']; files = [(u, p, known.get(s[1:]) if s and s[0] == '@' else s, l) for u, p, s, l in FILES]+([] if '--no-timetable' in sys.argv else [BKK])
    if '--list' in sys.argv:
        for n, q in SUMS['files'].items(): print(f'{RELEASE}/{n}  ->  {q["to"]}   [{q["licence"]}]')
        for u, p, _, l in files: print(f'{u}  ->  {p}   [{l}]')
        print('ambientcg.com: 33 textures (fetch_textures.py)   [CC0]'); return
    if shutil.disk_usage(ROOT).free < 15e9: print('Less than 15 GB free: the whole city needs about that, the core alone about 6 GB')
    for n, q in SUMS['files'].items():
        to = SRC/q['to']; mark = SRC/'.release'/n
        if mark.exists() and mark.read_text() == q['sha256']: print(n, 'there'); continue
        with tempfile.TemporaryDirectory(dir=SRC.parent) as T:
            fetch(f'{RELEASE}/{n}', Path(T)/n, q['sha256']); to.mkdir(parents=True, exist_ok=True)
            with tarfile.open(Path(T)/n) as t: t.extractall(to, filter='data')
        mark.parent.mkdir(parents=True, exist_ok=True); mark.write_text(q['sha256']); print(n, 'fetched', flush=True)
    if '--no-timetable' not in sys.argv: print("BKK's timetable is fetched for your own use; its terms are BKK's, and they are not part of this project's licence.")
    with ThreadPoolExecutor(8) as ex:
        n = list(ex.map(lambda f: fetch(f'{f[0]}', SRC/f[1], f[2]), files)); print(f'{len(files)} files, {n.count("fetched")} new', flush=True)
    P = python(); print('Python packages ready', flush=True); T = HERE; tex = SRC/'textures'
    r = subprocess.run([P, T/'fetch_textures.py', tex], capture_output=True, text=True); bad = [l for l in r.stdout.splitlines() if 'FAILED' in l]
    if r.returncode or bad: sys.exit('textures: '+'; '.join(bad or [r.stderr[-300:]])+' (run setup.py again)')
    cop = SRC/'osm/cop30.npz'
    if not cop.exists(): subprocess.run([P, T/'dem_crop.py', SRC/f'city/dem/{COP.format(19)}.tif', cop, SRC/f'city/dem/{COP.format(18)}.tif'], check=True, stdout=subprocess.DEVNULL)
    print('ready. Next: ../budapest_source/venv/bin/python tools/budapest/rebuild.py')


if __name__ == '__main__': main()

"""Quick look at the famous places while they are being written: about a minute instead of a whole build.
  python tools/budapest/preview.py <label> <view name filter>     build them, bake the core, take the pictures into shots/<label>
  python tools/budapest/preview.py --stop                         end the waiting program
The first call starts a program that reads the map once (some minutes) and then waits. Each request runs the present code of the builders named in build_data.py in a copy of it.
Shown: shapes from build(). Not shown: changes in prepare(), to the ground or to where trees stand; for those and for the final result run build.py, which sees by itself that it is needed."""
import importlib, json, os, re, signal, subprocess, sys, time, traceback
from pathlib import Path
TOOLS = Path(__file__).resolve().parent; ROOT = TOOLS.parent.parent; DATA = ROOT/'data'; WARM = DATA/'.preview'; ASK, DONE, PID = WARM/'ask', WARM/'done', WARM/'pid'
GODOT = os.environ.get('GODOT', '/Applications/Godot_4.8.app/Contents/MacOS/Godot')

def builders(): return re.findall(r'(\w+)\.build\(globals\(\)\)', next(l for l in (TOOLS/'build_data.py').read_text().split('\n') if l.startswith('(landmarks.build(')))
def serve(g):      # called by build_data.py just before the famous places are built
    (WARM/'ready').write_text(str(time.time())); before = [json.dumps(r, default=str) for r in g['rec']]
    while True:
        if not ASK.exists(): time.sleep(.2); continue
        ASK.unlink(); pid = os.fork()
        if pid == 0:
            try:
                import meshio
                for n in builders(): m = importlib.reload(sys.modules[n]) if n in sys.modules else importlib.import_module(n); g[n] = m; m.build(g)
                meshio.save_mesh(DATA, 'props', g['props'].v, g['props'].c)
                f = DATA/'buildings.json'; rec = json.loads(f.read_text()); k = 0      # new wall colours and the like
                for a, b, was in zip(rec, g['rec'], before):
                    if json.dumps(b, default=str) != was and a['id'] == b['id']: a.update({q: b[q] for q, v in json.loads(was).items() if q in ('c', 'rc', 'h', 'e', 's', 'mat') and b[q] != v}); k += 1
                f.write_text(json.dumps(rec)); DONE.write_text(f'ok {k} houses changed')
            except BaseException: DONE.write_text(traceback.format_exc())
            os._exit(0)
        os.waitpid(pid, 0)
def alive():
    try: os.kill(int(PID.read_text()), 0); return True
    except Exception: return False
def wait(f, t):
    end = time.time()+t
    while not f.exists():
        if time.time() > end or not alive(): sys.exit(f'the waiting program stopped or took too long, see {WARM}/log.txt')
        time.sleep(.2)
def main():
    if '--stop' in sys.argv:
        if alive(): os.kill(int(PID.read_text()), signal.SIGTERM)
        return
    t0 = time.time(); WARM.mkdir(parents=True, exist_ok=True)
    if not alive():
        for f in (ASK, DONE, WARM/'ready'): f.unlink(missing_ok=True)
        import build; p = subprocess.Popen([sys.executable, TOOLS/'build_data.py', build.OSM, WARM/'data'], cwd=ROOT, env=dict(os.environ, BUDAPEST_PREVIEW='1'), stdout=open(WARM/'log.txt', 'w'), stderr=subprocess.STDOUT, start_new_session=True); PID.write_text(str(p.pid))
    wait(WARM/'ready', 900); st = DATA/'.build.json'; s = json.loads(st.read_text()); s.pop('data', None); st.write_text(json.dumps(s, indent=0))      # the next build.py makes everything properly again
    DONE.unlink(missing_ok=True); ASK.write_text('go'); wait(DONE, 200); r = DONE.read_text(); print(r)
    if not r.startswith('ok'): sys.exit(1)
    t1 = time.time(); b = subprocess.run([GODOT, '--headless', '--path', ROOT, '-s', 'scripts/budapest/bake_city.gd'], capture_output=True, text=True, errors='replace').stdout
    if 'saved err=0' not in b or 'SCRIPT ERROR' in b: sys.exit(b[-2500:])
    t2 = time.time(); c = subprocess.run([GODOT, '--path', ROOT, '-s', 'scripts/budapest/shots.gd', '--', *sys.argv[1:3]], capture_output=True, text=True, errors='replace').stdout
    print('\n'.join(l for l in c.split('\n') if ' ms' in l or 'ERROR' in l)); print(f'places {t1-t0:.0f} s, bake {t2-t1:.0f} s, pictures {time.time()-t2:.0f} s')
if __name__ == '__main__': main()

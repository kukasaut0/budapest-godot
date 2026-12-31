"""The photographs that some sights wear, from Wikimedia Commons, as listed with author and licence in photos.json -> ../budapest_source/photos/<sight>/
One at a time, slowly; what is there already stays. python tools/hybrid/fetch_photos.py [sight ...]"""
import hashlib, json, sys, time
from pathlib import Path
import atlas, commons
Q = json.loads(Path(__file__).with_name('photos.json').read_text()); bad = []
for sight in sys.argv[1:] or Q:
    D = atlas.photos(sight); D.mkdir(parents=True, exist_ok=True)
    for name, q in Q[sight].items():
        if (D/name).exists(): continue
        b = commons.get(q['url'])
        if not b: bad.append(f'{sight}/{name}'); print('failed', bad[-1]); continue
        if hashlib.sha256(b).hexdigest() != q['sha256']: print('changed at the source since the model was made:', f'{sight}/{name}')
        (D/name).write_bytes(b); print(sight, name, q['licence'], q['author'], flush=True); time.sleep(2)
sys.exit(len(bad) > 0)

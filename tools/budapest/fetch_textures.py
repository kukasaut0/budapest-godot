"""Download CC0 texture sets from ambientCG. usage: fetch_textures.py <cache_dir> [ID=RES ...]
Only expected image names are extracted from each zip; finished sets are skipped."""
import io, re, sys, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
SETS = dict(Plaster001='1K', PaintedPlaster017='1K', Bricks106A='1K', Bricks105='1K', Concrete034='1K', CorrugatedSteel005='1K', CorrugatedSteel007A='1K', Concrete048='1K', Plaster003='1K',
    Metal032='1K', Travertine009='1K', Tiles040='1K', Terrazzo005='1K', RoofingTiles013A='1K', RoofingTiles014A='1K', RoofingTiles012A='1K', RoofingTiles006='1K',
    Asphalt033='2K', Asphalt025C='2K', PavingStones070='2K', PavingStones128='2K', PavingStones138='2K', PavingStones150='2K', Grass004='2K', Grass001='2K', Ground037='2K', ScatteredLeaves008='2K',
    Bark012='1K', LeafSet019='1K', LeafSet022='1K', LeafSet024='1K', LeafSet030='1K', LeafSet023='1K')
def get(item):
    n, res = item; d = CACHE/n
    if list(d.glob('*_Color.jpg')): return n, 'cached'
    try:
        req = urllib.request.Request(f'https://ambientcg.com/get?file={n}_{res}-JPG.zip', headers={'User-Agent': 'texture-fetch/1.0'})
        z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(req, timeout=90).read())); d.mkdir(parents=True, exist_ok=True); k = 0
        for m in z.namelist():
            q = re.fullmatch(r'[\w-]+_(Color|NormalGL|Roughness|AmbientOcclusion|Opacity|Metalness)\.jpg', m)
            if q: (d/f'{n}_{q[1]}.jpg').write_bytes(z.read(m)); k += 1
        return n, f'{k} maps'
    except Exception as e: return n, 'FAILED '+repr(e)[:80]
if __name__ == '__main__':
    CACHE = Path(sys.argv[1]); want = dict(a.split('=') for a in sys.argv[2:]) or SETS
    with ThreadPoolExecutor(6) as ex:
        for r in ex.map(get, want.items()): print(*r)

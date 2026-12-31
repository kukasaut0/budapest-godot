"""usage: dem_crop.py <Copernicus_DSM_COG_10_N47_00_E019_00_DEM.tif> <osm_dir>/cop30.npz [<..._E018_00_DEM.tif>]
Cuts Budapest out of a Copernicus GLO-30 tile (https://copernicus-dem-30m.s3.amazonaws.com) for the `patches` in altitude.json; the second tile adds the hills west of 19 degrees.
With only <..._E018_00_DEM.tif> <cop30.npz> --west it is added to a grid made before."""
import sys
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
def west(path, h, lon0, lat0, step):      # the last 0.1 degree of the tile west of it, same rows
    im = Image.open(path); lon, lat = im.tag_v2[33922][3:5]; n = 360; top = round((lat-step/2-lat0)/step); a = np.asarray(im.crop((im.width-n, top, im.width, top+h.shape[0]))).astype(np.float32)
    assert abs(im.tag_v2[33550][0]-step) < 1e-12 and abs(lon+step/2+im.width*step-lon0) < step*.01, 'tiles do not join'; return np.hstack([a, h]), lon0-n*step
if sys.argv[3:] == ['--west']:
    g = np.load(sys.argv[2]); h, lon0 = west(sys.argv[1], g['h'], float(g['lon0']), float(g['lat0']), float(g['step'])); np.savez_compressed(sys.argv[2], h=h, lon0=lon0, lat0=g['lat0'], step=g['step']); print(h.shape); sys.exit()
im = Image.open(sys.argv[1]); step = im.tag_v2[33550][0]; lon, lat = im.tag_v2[33922][3:5]
top = int((lat-47.56)/step); h = np.asarray(im.crop((0, top, int((19.12-lon)/step)+2, int((lat-47.44)/step)+2))).astype(np.float32)
lon0 = lon+step/2
if len(sys.argv) > 3: h, lon0 = west(sys.argv[3], h, lon0, lat-top*step-step/2, step)
np.savez_compressed(sys.argv[2], h=h, lon0=lon0, lat0=lat-top*step-step/2, step=step); print(h.shape, 'heights', h.min(), h.max())

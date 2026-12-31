"""What kind of place a parked car stands in, so that kerbs and car parks fill and empty with the hour and the weekday (vehicle_kit.gd, `filled`).
0 homes: full at night, a third gone at noon; 1 work, schools and large shops: full on weekdays, nearly empty at night and on Sundays; 2 the dense inner city, homes over shops: always nearly full.
From the floor area of the buildings within 60 m by their use; the shares themselves are guesses."""
import numpy as np
from scipy.spatial import cKDTree
WORK = set('office industrial warehouse commercial retail supermarket school university college hospital public civic government kindergarten hangar manufacture sports_centre sports_hall train_station service'.split())


class Zones:
    def __init__(s, rec, work_area=None):
        B = [b for b in rec if len(b['r'][0]) > 2]; s.t = cKDTree(np.array([np.mean(np.array(b['r'][0], float).reshape(-1, 2), 0) for b in B])) if B else None; s.area = work_area
        s.f = np.array([b['a']*max(1., b['h']/3.3) for b in B], float); s.w = np.array([b['t'] in WORK or b['s'] in (2, 3, 5, 6) for b in B], bool); s.old = np.array([b['s'] == 1 and b['h'] > 11 for b in B], bool)
    def at(s, x, z):
        k = s.t.query_ball_point((x, z), 60.) if s.t is not None else []
        if not k: return 0
        f = s.f[k]; a = f.sum()
        if f[s.old[k]].sum() > .4*a and a > 1.3*np.pi*60**2: return 2
        return 1 if f[s.w[k]].sum() > .6*a else 0

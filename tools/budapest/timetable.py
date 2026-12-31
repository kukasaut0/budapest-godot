"""usage: timetable.py [--date YYYYMMDD]   one weekday of the open timetable of BKK (GTFS, ../budapest_source/gtfs/bkk.zip) -> ../budapest_source/gtfs/day.pkl
Lines with their variants: colour, kind, stops (name, place, metres along the way), the usual seconds from stop to stop, the exact way and every departure of the day.
Kinds are the route types of the file: 0 tram, 1 metro, 3 bus, 4 boat, 11 trolleybus, 109 suburban railway (HÉV)."""
import csv, io, pickle, sys, time, zipfile
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
SRC = Path(__file__).resolve().parents[3]/'budapest_source'/'gtfs'
DATE = '20270112'      # a Tuesday in term, no holiday near


def sec(t): h, m, s = t.split(':'); return int(h)*3600+int(m)*60+int(s)
def main(date=DATE):
    t0 = time.time(); z = zipfile.ZipFile(SRC/'bkk.zip')
    def rows(n):      # only the wanted columns, as tuples
        name, *cols = n; r = csv.reader(io.TextIOWrapper(z.open(name+'.txt'), 'utf-8-sig')); h = next(r); ix = [h.index(c) for c in cols]
        for q in r: yield [q[i] for i in ix]
    on = {s for s, d, e in rows(('calendar_dates', 'service_id', 'date', 'exception_type')) if d == date and e == '1'}
    route = {i: (n, int(t), c, a) for i, n, t, c, a in rows(('routes', 'route_id', 'route_short_name', 'route_type', 'route_color', 'agency_id'))}
    trip = {t: (r, s, b, d, h) for t, r, v, s, b, d, h in rows(('trips', 'trip_id', 'route_id', 'service_id', 'shape_id', 'block_id', 'direction_id', 'trip_headsign')) if v in on}
    stop = {i: (n, float(la), float(lo)) for i, n, la, lo in rows(('stops', 'stop_id', 'stop_name', 'stop_lat', 'stop_lon'))}
    calls = defaultdict(list)
    for t, s, a, d, k, m in rows(('stop_times', 'trip_id', 'stop_id', 'arrival_time', 'departure_time', 'stop_sequence', 'shape_dist_traveled')):
        if t in trip: calls[t].append((int(k), s, sec(a), sec(d), float(m or 0)))
    need = {v[1] for v in trip.values()}; shape = defaultdict(list)
    for i, k, la, lo in rows(('shapes', 'shape_id', 'shape_pt_sequence', 'shape_pt_lat', 'shape_pt_lon')):
        if i in need: shape[i].append((int(k), float(la), float(lo)))
    shape = {i: [p[1:] for p in sorted(v)] for i, v in shape.items()}; hop = defaultdict(list); var = defaultdict(list)
    for t, c in calls.items():
        c.sort(); r, s, b, d, h = trip[t]; var[r, s, tuple(q[1] for q in c)].append((c[0][3], t))
        for p, q in zip(c, c[1:]): hop[route[r][1], p[1], q[1]].append(q[2]-p[3])
    hop = {k: float(np.mean(v)) for k, v in hop.items()}; out = []      # the same time for all lines of a kind between two stops, so that nothing overtakes on one track
    for (r, s, st), dep in var.items():
        n, k, c, a = route[r]; c0 = calls[dep[0][1]]
        out.append(dict(line=n, kind=k, color=c, agency=a, route=r, shape=s, way=shape[s], head=trip[dep[0][1]][4], stops=[(i, *stop[i], q[4]) for i, q in zip(st, c0)], hop=[hop[k, a_, b_] for a_, b_ in zip(st, st[1:])], dep=sorted(d for d, _ in dep), blocks=[trip[t][2] for _, t in sorted(dep)]))
    out.sort(key=lambda v: (v['kind'], v['line'], -len(v['dep']))); pickle.dump(dict(date=date, lines=out), open(SRC/'day.pkl', 'wb'))
    print(date, 'trips', len(trip), 'variants', len(out), {k: (sum(v['kind'] == k for v in out), sum(len(v['dep']) for v in out if v['kind'] == k), len({v['line'] for v in out if v['kind'] == k})) for k in sorted({v['kind'] for v in out})}, f'{time.time()-t0:.0f} s')


if __name__ == '__main__': main(sys.argv[sys.argv.index('--date')+1] if '--date' in sys.argv else DATE)

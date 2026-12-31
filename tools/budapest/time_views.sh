#!/bin/zsh
# Times of some views against earlier rounds:  time_views.sh <label> <views,with,commas> <old label> [<old label> ...]
cd ${0:a:h}/../..; L=$1; V=$2; shift 2; rm -f shots/$L/stats.json
perl -e 'alarm 250; exec @ARGV' ${GODOT:-/Applications/Godot_4.8.app/Contents/MacOS/Godot} --audio-driver Dummy --path . -s scripts/budapest/shots.gd -- $L $V 2>&1 | grep "ERROR" | head -3
../budapest_source/venv/bin/python - $L $@ <<'P'
import json, statistics as st, sys
L, *O = sys.argv[1:]; d = json.load(open(f'shots/{L}/stats.json')); o = [json.load(open(f'shots/{k}/stats.json')) for k in O]; K = [k for k in d if k != '_']
print('%-26s'%'view', *('%7s'%k for k in O+[L]))
for k in sorted(K): print('%-26s'%k, *('%7s'%q.get(k, {}).get('ms') for q in o), '%7s'%d[k]['ms'])
for n, q in zip(O, o): g = [d[k]['ms']-q[k]['ms'] for k in K if k in q]; print(f'median {L} - {n}: {st.median(g):+.1f} ms' if g else n)
P

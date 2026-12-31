#!/bin/zsh
# Four pictures on one sheet: next.sh <sheet.jpg> <view> [view] [view] [view]   (names from views.json)
cd ${0:A:h}/../..; out=$1; shift; P=../budapest_source/venv/bin/python
$P - $@ <<'P' || exit 1
import json,sys
v={x['name']:x for x in json.load(open('tools/budapest/views.json'))}; json.dump([v[n] for n in sys.argv[1:]],open('data/next_views.json','w'))
P
/Applications/Godot_4.8.app/Contents/MacOS/Godot --path . -s scripts/budapest/shots.gd -- next quick views=data/next_views.json > data/next.log 2>&1; grep ERROR data/next.log | sort | uniq -c | head -5
$P - $out <<'P'
import json,sys
from PIL import Image
s=Image.new('RGB',(1600,900))
for k,v in enumerate(json.load(open('data/next_views.json'))): i=Image.open('shots/next/'+v['name']+'.jpg').convert('RGB'); i.thumbnail((800,450)); s.paste(i,((k%2)*800,(k//2)*450))
s.save(sys.argv[1])
P

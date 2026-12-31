#!/bin/zsh
# Pictures of some views and one sheet of them, without times:  some.sh <label> <sheet.jpg> [views=<file>] <full view names ...>
cd ${0:a:h}/../..; L=$1; OUT=$2; shift 2; F=(); [[ $1 == views=* ]] && { F=($1); shift }
perl -e 'alarm 280; exec @ARGV' ${GODOT:-/Applications/Godot_4.8.app/Contents/MacOS/Godot} --audio-driver Dummy --path . -s scripts/budapest/shots.gd -- $L ${(j:,:)@} quick $F ${ALIVE:+alive} 2>&1 | grep "ERROR" | sort | uniq -c | head -12
../budapest_source/venv/bin/python tools/budapest/sheet.py $L $OUT $@

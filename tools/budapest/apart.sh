#!/bin/zsh
# A build on this Mac with a frozen copy of the code, so that editing goes on meanwhile:  apart.sh build.py [...]   apart.sh blocks.py --bake [...]
# The copy takes a second and no space (APFS clones); data, city and the map are the real ones, reached by links. What a build makes in assets/ is brought back at the end.
setopt no_unset null_glob; cd ${0:A:h}/../..; HERE=$(pwd -P); P=$HERE/../budapest_source/venv/bin/python; step=${1:-}
[[ $step == (build|blocks).py ]] || { print -u2 "apart.sh: build.py or blocks.py?"; exit 2; }
# the core and blocks may be built side by side, but none of them twice
for p in $(pgrep -f "^[^ ]*[Pp]ython[0-9.]* ([^ ]+ )*[^ ]*tools/budapest/${step%.py}\.py"); do [[ " $(ps -p $p -o command= 2>/dev/null)" == *' --'(why|share|list|accept|adopt)* ]] && continue; [[ $(lsof -a -p $p -d cwd -Fn 2>/dev/null | sed -n 's/^n//p') == $HERE ]] && { print -u2 "apart.sh: this build is already running here"; exit 1; }; done
TOP=$(mktemp -d /private/tmp/budapest-apart.XXXXXX); F=$TOP/budapest; trap 'rm -rf $TOP' EXIT; trap 'exit 1' INT TERM HUP
mkdir $F; for f in tools scripts assets third_party .godot project.godot main.tscn icon.svg icon.svg.import; do [[ ! -e $f ]] || cp -Rpc $f $F/ || exit 1; done
ln -s $HERE/data $F/data; ln -s $HERE/city $F/city; ln -s ${HERE:h}/budapest_source $TOP/budapest_source; touch $TOP/start; sleep 1
$P $F/tools/budapest/$@; rc=$?
for f in $F/assets/**/*(.); do [[ $f -nt $TOP/start ]] || continue; o=assets/${f#$F/assets/}; [[ -e $o && $o -nt $TOP/start ]] && { print "kept, edited meanwhile: $o"; continue; }; cp -pc $f $o; done
exit $rc

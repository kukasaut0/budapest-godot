#!/bin/zsh
# The short film:  trailer.sh <frames folder> <out.mp4> [preview]     (shots in data/trailer.json, or in $SHOTS)
cd ${0:a:h}/../..; D=${1:a}; OUT=$2; P=../budapest_source/venv/bin/python
${GODOT:-/Applications/Godot_4.8.app/Contents/MacOS/Godot} --audio-driver Dummy --fixed-fps 30 --path . -s scripts/budapest/trailer.gd -- $D ${SHOTS:-data/trailer.json} $3 2>&1 | grep -E "^shot|^trailer|^follow|^nothing|ERROR" | head -120
[[ $3 == preview ]] && exit
N=$(ls $D/f*.jpg | wc -l); $P tools/budapest/trailer_music.py $((N / 30.0)) $D/music.wav || exit 1
ffmpeg -y -loglevel error -framerate 30 -i $D/f%05d.jpg -i $D/music.wav -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart $OUT && ls -lh $OUT | cut -c25-

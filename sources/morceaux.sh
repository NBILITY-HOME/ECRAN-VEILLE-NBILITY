#!/bin/bash
# file d'attente : morceaux de 5 s, 2 à la fois, reprise possible
cd "$(dirname "$0")"; mkdir -p mor
un() { IFS=: read n w h a b <<<"$1"; f=mor/${n}_$(printf %02d $a).mp4; [ -s $f ] && exit 0; nice -n 10 node rendu.mjs film $a $b 60 $f.tmp.mp4 --w $w --h $h --crf 14 >mor/${n}_$a.log 2>&1 && mv $f.tmp.mp4 $f; }
export -f un
for f in 169:3840:2160 219:3440:1440 1610:2560:1600; do for a in $(seq 0 5 55); do echo $f:$a:$((a+5)); done; done | xargs -P 2 -I{} bash -c 'un {}'
echo FINI; ls mor/*.mp4 | wc -l

#!/bin/bash
# assemble les morceaux et fabrique les vidéos du paquet ; $1 = 169, 219 ou 1610
set -euo pipefail; cd "$(dirname "$0")"; V=../videos; mkdir -p $V; f=$1
n=$(ls mor/${f}_??.mp4 | wc -l); [ $n = 12 ] || { echo "$f : $n morceaux sur 12"; exit 1; }
for m in mor/${f}_??.mp4; do echo "file '$m'"; done > $f.txt
enc() { nice -n 15 ffmpeg -v error -y -f concat -safe 0 -i $f.txt -vf "$1,setsar=1" -r 60 -an -c:v libx264 -preset medium -crf $2 -g 120 -bf 2 -refs 3 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart $V/$3.mp4; }
ap() { nice -n 15 ffmpeg -v error -y -f concat -safe 0 -i $f.txt -vf "scale=720:$1:flags=lanczos,fps=30,setsar=1" -an -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p -movflags +faststart $V/apercu-$2.mp4; }
case $f in
 169) enc null 22 3840x2160; enc scale=2560:1440:flags=lanczos 21 2560x1440; enc scale=1920:1080:flags=lanczos 20 1920x1080; ap 404 16-9;;
 219) enc null 21 3440x1440; enc "scale=2560:1072:flags=lanczos,pad=2560:1080:0:4" 21 2560x1080; ap 302 21-9;;
 1610) enc null 21 2560x1600 & enc scale=1920:1200:flags=lanczos 21 1920x1200 & ap 450 16-10 & wait;;
esac; ls -lh $V

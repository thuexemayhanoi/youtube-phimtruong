#!/bin/sh
set -eu
source_file=../assets/vn-sttt/previews/SON-TINH-THUY-TINH-TEST-15S.mp4
ffmpeg -v error -y -i "$source_file" -i evidence/STTT-V2.mp4 -filter_complex "[0:v]scale=854:480,setsar=1,drawtext=text='V1   /   2.5D':fontsize=23:fontcolor=white:x=20:y=18:box=1:boxborderw=8:boxcolor=black@0.7[a];[1:v]setsar=1,drawtext=text='V2   /   3D':fontsize=23:fontcolor=white:x=20:y=18:box=1:boxborderw=8:boxcolor=black@0.7[b];[a][b]hstack[v]" -map '[v]' -map 1:a -c:a copy -c:v libx264 -pix_fmt yuv420p -threads 2 -preset veryfast -crf 18 -t 15 -movflags +faststart evidence/compare.mp4

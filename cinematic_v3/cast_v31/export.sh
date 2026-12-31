#!/bin/bash
set -eu
src=${1:-assets/vn-sttt/alpha}
out=${2:-cast}
mkdir -p "$out"
for id in 1 2; do
  sheet="$src/VN-STTT-CH-00$id-alpha.png"
  test "$(identify -format %wx%h "$sheet")" = 2048x1152
  if [ "$id" = 1 ]; then name=son-tinh; cut=1200; else name=thuy-tinh; cut=1350; fi
  convert "$sheet" -crop 710x1152+0+0 +repage "$out/$name-front.png"
  convert "$sheet" -crop "$((cut-710))x1152+710+0" +repage "$out/$name-three-quarter.png"
  convert "$sheet" -crop "$((2048-cut))x1152+$cut+0" +repage "$out/$name-close.png"
  convert "$out/$name-front.png" "$out/$name-three-quarter.png" "$out/$name-close.png" +append miff:- | compare -metric AE "$sheet" miff:- null:
done

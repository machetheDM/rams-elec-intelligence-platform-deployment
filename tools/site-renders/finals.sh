#!/bin/sh
# Full-quality pictures for the website, one after another.
#   BLENDER=... sh finals.sh OUT_FOLDER NAME:GROUND:LAYERS ...     e.g. generator:yard:1
# LAYERS: 0 the finished picture, 1 its parts as well, "only" the parts of a picture already in OUT_FOLDER,
# "drive" the layers of a vehicle already in OUT_FOLDER, which drives in
out=$1; shift
for job in "$@"; do
  name=${job%%:*}; rest=${job#*:}; ground=${rest%%:*}; layers=${rest#*:}
  set -- "$name" "$out/$name.png" "${WIDTH:-900}" "${SAMPLES:-36}"
  [ "$ground" != none ] && set -- "$@" "ground=$ground"
  [ "$layers" != 0 ] && set -- "$@" "layers=$layers"
  py -3.14 shoot.py "$@" | tail -5 && py -3.14 publish.py "$out/$name.png" "$name" 78
done

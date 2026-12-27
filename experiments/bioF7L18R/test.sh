#!/bin/bash
set -eu
ulimit -s 65536
d=$1
s=$2
m=$3
shift 3
if [[ $d == noteacher ]]; then set -- RD 32 "$@"; fi
time ./$d/run "$s" DIR 1 WIDE 1 LO 0 HI 4 KEEP 0 RACE 1 RF .1 FAST 1 KT 8 TL 128 DEP 4 MD 5 NB 16 CAP 4096 GP 24 END 46 "$@" > "$d/$m-$s.txt"

#!/bin/bash
set -euo pipefail
ulimit -s 65536
d=$1
mkdir -p "$d"
src=$PWD/../bioF7K2
build(){
 local id=$1; shift
 g++ -std=c++17 -w "$@" -I"$src" "${SOURCE:-$src/run.cpp}" -o "$d/$id"
 local args=(DIR 1 WIDE 1 LO 0 HI 4 KEEP 0 RACE 1 RF .1 FAST 1 KT 8 CAP 4096 TL 128 DEP 4 MD 5 NB 16 PG .001 RD 32 GP 24 END 46)
 "$d/$id" 89030 "${args[@]}" >"$d/$id.B" 2>"$d/$id.B.log" &
 local p=$!
 "$d/$id" 89032 "${args[@]}" PRT 1 CH 2 >"$d/$id.K" 2>"$d/$id.K.log"
 wait "$p"
}
build S -O2 -mavx2 -mno-fma -ffp-contract=off -fno-tree-vectorize &
s=$!
build N -O3 -march=native &
n=$!
if [[ -z ${SOURCE:-} ]]; then build O -O3 -march=native -ffp-contract=off; fi
wait "$s"
wait "$n"

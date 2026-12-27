#!/bin/bash
set -euo pipefail
ulimit -s 65536
d=$1; mode=$2; at=$3
opts=(89030 DIR 1 WIDE 1 LO 0 HI 4 KEEP 0 RACE 1 RF .1 FAST 1 KT 8 CAP 4096 TL 128 DEP 4 MD 5 NB 16 PG .001 RD 32 GP 24 END 46)
if [[ $mode == K ]]; then opts[0]=89032; opts+=(PRT 1 CH 2); fi
for id in S N; do
 AT=$at "$d/$id" "${opts[@]}" >/dev/null 2>"$d/$id.$mode.$at"
done

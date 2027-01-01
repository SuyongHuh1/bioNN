#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ "${1:-}" = unpack ];then
 python3 pack.py unpack
else
 (cd .. && sh build.sh)
 sh run.sh
 sh extra.sh
fi
python3 stats.py
python3 details.py
python3 age.py
sha256sum -c hashes.txt

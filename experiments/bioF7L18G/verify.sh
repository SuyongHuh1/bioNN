#!/bin/bash
set -euo pipefail
(cd .. && sha256sum -c bioF7L18R/sources.sha256)
d=$(mktemp -d)
bash run.sh >"$d/new.csv"
python3 -c 'import zlib,base64,sys;sys.stdout.buffer.write(zlib.decompress(base64.b64decode(open("raw.zlib.b64").read())))' |cmp - "$d/new.csv"
python3 summary.py |diff - summary.txt

#!/bin/bash
cd "$(dirname "$0")"; P=${PY:-python3}; B='{"fair":1,"rest":20}'
(for w in '{"A":384}' '{"A":1536}' '{"A":1536,"K":48}'; do echo "== $w"; $P why.py "$B" 1260000 24 24 "$w"; done) > swap.txt
(for w in '{"A":384}' '{"A":768,"K":24}' '{"A":1536,"K":48}' '{"A":1536}'; do echo "== $w"; $P mix.py "$B" 1260000 16 "$w"; done) > mixing.txt
$P tight.py 1260000 32 32 > tight.txt

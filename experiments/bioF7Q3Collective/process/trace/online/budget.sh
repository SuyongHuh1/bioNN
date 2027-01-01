#!/usr/bin/env bash
set -euo pipefail
python3 budget.py
g++ -O3 -std=c++17 -DDIM=48 budget.cpp -o budget
head -1 s1.csv >budget.csv
for k in {0..7};do
 ./budget 1 $((43101+8*k)) $((43108+8*k)) <../forget/cuts.txt >tmp/budget.$k &
 pids[$k]=$!
done
for p in "${pids[@]}";do wait "$p";done
cat tmp/budget.[0-7] >>budget.csv
python3 - <<'PY' >budget.txt
import pandas as pd
x=pd.read_csv('budget.csv')
y=pd.read_csv('s1.csv').query("hard==1 and profile=='M' and arm=='A' and th==3")
assert x.query('cap==4').reset_index(drop=True).equals(y.reset_index(drop=True))
assert len(x)==512
x['route25']=(x.b==x.id)&(x.c==x.id)&(x.unique==1)
x['joint']=x.walk*x.unique
g=x.groupby(['cap','seed'])
t=g[['active','miss','used','top','route25','rel','walk']].mean()
t['joint']=g.joint.min()
print(t.groupby(level=0).mean().to_string())
PY
cat budget.txt

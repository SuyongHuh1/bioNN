#!/bin/bash
# about an hour and a half on four cores
cd "$(dirname "$0")"; P=${PY:-python3}
$P oldworlds.py 1270000 1900 '{"slow": 12, "base": 5, "g_": 0.67, "rate": 0.03}' > oldworlds.txt
$P oldworlds.py 1270000 1900 '{"slow": 12, "base": 5, "g_": 0.67, "rate": 0.1}' > oldworlds_fast.txt
FROM=1270000 $P one_broken.py "$(cat ideal.json)" 12 16 3 > broken.txt
$P old.py 'now={"fair":1}' 'slow={"fair": 1, "slow": 12, "base": 5, "g_": 0.67, "rate": 0.03}' -- 1270000 3 3,5,6,7,8,9; $P ../bioF7Q3Odds/sum.py /tmp/old_now.json /tmp/old_slow.json > old.txt
$P try.py "$(cat ideal.json)" 1270000 32 32 > ideal.txt
$P try.py "$(cat alox.json)" 1270000 32 32 > alox.txt

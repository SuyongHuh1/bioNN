#!/bin/bash
# about an hour and a quarter on four cores
cd "$(dirname "$0")"; P=${PY:-python3}; N='now={"fair":1}'; K='self={"fair": 1, "slow": 42, "base": 2, "g_": 0.3, "rate": 0.03}'
$P oldworlds.py 1280000 1940 '{"slow": 42, "base": 2, "g_": 0.3, "rate": 0.03}' > oldworlds.txt
FROM=1280000 $P one_broken.py "$(cat ideal.json)" 12 16 3 > broken.txt
$P old.py "$N" "$K" -- 1280000 4 3,5,6,7,8,9; $P ../bioF7Q3Odds/sum.py /tmp/old_now.json /tmp/old_self.json > old.txt
DEV=real $P old.py "$N" "$K" -- 1280000 4 7; $P ../bioF7Q3Odds/sum.py /tmp/old_now.json /tmp/old_self.json > old_alox.txt
$P try.py "$(cat alox.json)" 1280000 32 32 > alox.txt
$P try.py "$(cat ideal.json)" 1280000 32 32 > ideal.txt

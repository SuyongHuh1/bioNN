#!/bin/bash
cd "$(dirname "$0")"
ODDS=0 PART=0 LEAN=1 python3 run.py 1210000 5 1,2,3,4,5,6,7,8,9 before.json > /dev/null
ODDS=.02 PART=3 python3 run.py 1210000 5 1,2,3,4,5,6,7,8,9 after.json > /dev/null
python3 sum.py before.json after.json > results.txt
python3 weigh.py 1210000 > weigh.txt
python3 confirm.py 1210000 1720 > worlds.txt
DEV=real ODDS=0 PART=0 LEAN=1 python3 run.py 1210000 3 3,5,6,7,9 before_real.json > /dev/null
DEV=real ODDS=.02 PART=3 LEAN=1 python3 run.py 1210000 3 3,5,6,7,9 after_real.json > /dev/null
python3 sum.py before_real.json after_real.json > real.txt
echo done > /tmp/odds_done

#!/bin/bash
# All the numbers of README.md. About forty minutes on two cores.
cd "$(dirname "$0")"
python3 run.py 1200000 5 1,2,3,4,5,6,7,8,9 main.json > results.txt
DEV=real python3 run.py 1200000 3 1,3,5,6,7,8,9 real.json > real.txt
LINE=0.5 python3 run.py 1200000 3 5,6,7,8,9 line67.json > line67.txt
LINE=0.15 python3 run.py 1200000 3 5,6,7,8,9 line87.json > line87.txt

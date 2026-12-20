set -eu
bash launch.sh dev
python calibrate.py > calibration.txt
bash run.sh dev
python analysis.py > results.txt
bash launch.sh probe
python probe.py > causal.txt
bash launch.sh check
python check.py >check.txt

set -eu
bash launch.sh check
bash launch.sh main
bash launch.sh probe
python analysis.py >results.txt

set -eu
bash launch.sh main
python analysis.py >results.txt
bash launch.sh check
python check.py >verified.txt

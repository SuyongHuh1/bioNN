set -eu
bash launch.sh main
bash launch.sh extra
python analysis.py >results.txt

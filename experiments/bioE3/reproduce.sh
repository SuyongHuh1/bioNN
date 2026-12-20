set -eu
bash launch.sh check
bash launch.sh main
python analysis.py >results.txt
bash launch.sh aux
python extra.py >extra.txt

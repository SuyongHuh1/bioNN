set -eu
bash go.sh verify 18700 4 1,1,1
python verify.py >verified.txt
bash go.sh dev 18800 16 1,1,1
python choose.py >dev.txt
bash go.sh main 18900 64 "$(cat rates.txt)"
python analysis.py >results.txt
python extra.py
bash launch.sh aux
python control.py >control.txt

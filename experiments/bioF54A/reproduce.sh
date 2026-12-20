set -eu
python build.py
bash go.sh verify 18400 64 1
python verify.py > verified.txt
bash go.sh dev 18600 16 1
python choose.py > development.txt
bash go.sh main 18700 64 "$(cat rate.txt)"
python analysis.py > results.txt
bash launch.sh control
python ctrl.py >ctrl.txt

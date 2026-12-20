set -eu
cd "$(dirname "$0")"
bash ar.sh
bash ar2.sh
python report.py > report.txt
bash follow.sh
python more.py > more.txt
bash control.sh
python matched.py

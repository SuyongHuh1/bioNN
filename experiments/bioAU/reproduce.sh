set -eu
cd "$(dirname "$0")"
bash run.sh
python stats.py raw
bash follow.sh
bash check.sh
bash control.sh
python count.py
python verify.py

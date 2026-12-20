set -eu
cd "$(dirname "$0")"
bash run.sh study 1600 60
python gen.py
bash run.sh follow 1700 120
python ci.py
bash extend.sh
python costs.py

set -euo pipefail
ulimit -s 32768
sha256sum -c --quiet hashes.txt
g++ -O3 -std=c++17 metrics.cpp -o metrics
./metrics >metrics.csv
python3 analysis.py >summary.txt
cat summary.txt

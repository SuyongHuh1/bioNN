set -eu
cd "$(dirname "$0")"
if [ "${1:-}" = unpack ];then
 python3 pack.py unpack
else
 (cd .. && sh build.sh)
 (cd ../longterm && python3 code.py && g++ -O3 -std=c++17 code.cpp -o code)
 sh run.sh
 sh follow.sh
 sh spacing.sh
 python3 verify.py
fi
python3 stats.py
python3 followstats.py
python3 spacingstats.py
sha256sum -c hashes.txt

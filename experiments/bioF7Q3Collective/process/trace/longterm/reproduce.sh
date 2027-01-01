set -eu
cd "$(dirname "$0")"
if [ "${1:-}" = unpack ];then
 python3 pack.py unpack
else
 (cd .. && sh build.sh)
 (cd ../continual && python3 extra.py && g++ -O3 -std=c++17 extra.cpp -o extra)
 sh run.sh
 sh follow.sh
 sh code.sh
 python3 verify.py
fi
python3 stats.py
python3 stats.py f
python3 stats.py c
python3 diagnosis.py
sha256sum -c hashes.txt

set -eu
cd "$(dirname "$0")"
if [ "${1:-}" = unpack ];then
 python3 pack.py unpack
 python3 follow.py
else
 (cd .. && sh build.sh)
 sh run.sh
 sh follow.sh
 sh fast.sh
 if [ ! -f ../priority/raw.csv ];then (cd ../priority && python3 pack.py unpack);fi
 python3 verify.py
fi
python3 stats.py >results.txt
python3 more.py follow.csv >additional.txt
sha256sum -c hashes.txt

set -eu
cd "$(dirname "$0")"
if [ "${1:-}" = unpack ];then
 python3 pack.py unpack
else
 (cd .. && sh build.sh)
 sh run.sh
 sh follow.sh
 if [ ! -f ../split/follow.csv ];then (cd ../split && python3 pack.py unpack);fi
 python3 verify.py
fi
python3 stats.py >results.txt
python3 match.py >matched.txt
sha256sum -c hashes.txt

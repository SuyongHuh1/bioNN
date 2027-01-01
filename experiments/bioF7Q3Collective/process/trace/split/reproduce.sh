set -eu
cd "$(dirname "$0")"
if [ "${1:-}" = unpack ];then
 python3 pack.py unpack
else
 (cd .. && sh build.sh)
 sh run.sh
 sh follow.sh
 sh ratio.sh
 if [ ! -f ../abstractA/check.csv ];then (cd ../abstractA && python3 pack.py unpack);fi
 if [ ! -f ../replay/2.csv ];then (cd ../replay && python3 pack.py unpack);fi
 python3 verify.py
fi
python3 stats.py >results.txt
python3 extra.py >contrast.txt
python3 ratio.py >ratio.txt
sha256sum -c hashes.txt

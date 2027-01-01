set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
if [ "${1:-}" = unpack ];then
 python3 pack.py unpack
else
 (cd .. && sh build.sh)
 if [ ! -f ../abstractA/check.csv ];then (cd ../abstractA && python3 pack.py unpack);fi
 sh capture.sh
 python3 probe.py
 python3 all.py
fi
python3 stats.py >results.txt
python3 proof.py
sha256sum -c hashes.txt

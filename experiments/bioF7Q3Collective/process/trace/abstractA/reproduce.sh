set -eu
cd "$(dirname "$0")"
if [ "${1:-}" = unpack ];then
 python3 pack.py unpack
else
 (cd .. && sh build.sh)
 sh run.sh
 sh check.sh
fi
python3 stats.py >results.txt
python3 checks.py >checks.txt
sha256sum -c hashes.txt

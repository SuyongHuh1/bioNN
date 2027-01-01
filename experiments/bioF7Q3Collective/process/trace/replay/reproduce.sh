set -eu
cd "$(dirname "$0")"
if [ "${1:-}" = unpack ];then
 python3 pack.py unpack
else
 (cd .. && sh build.sh)
 sh build.sh
 sh batch.sh 1 23001
 sh batch.sh 2 23501
 sh batch.sh M 23501
 sh batch.sh 3 24001
 sh batch.sh 4 24501
fi
if [ ! -f ../allocation/spacing.csv ];then (cd ../allocation && python3 pack.py unpack);fi
python3 one.py >one.txt
python3 stats.py >results.txt
python3 compare.py >contrast.txt
sha256sum -c hashes.txt

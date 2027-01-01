set -eu
cd "$(dirname "$0")"
if [ "${1:-}" = unpack ];then
 python3 pack.py unpack
else
 (cd .. && sh build.sh)
 sh run.sh
 if [ ! -f ../split/follow.csv ];then (cd ../split && python3 pack.py unpack);fi
 python3 verify.py
 sh switch.sh
 sh ablate.sh
 bash window.sh
 bash g.sh
fi
python3 stats.py >results.txt
python3 switchstats.py >transfer.txt
python3 extra.py >additional.txt
python3 gstats.py >g.txt
sha256sum -c hashes.txt

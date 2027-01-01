set -eu
cd "$(dirname "$0")"
if [ "${1:-}" = unpack ];then
 python3 archive.py unpack
 python3 check.py held >results.txt
else
 (cd .. && sh build.sh)
 if [ ! -f ../reinstate/follow.csv ];then (cd ../reinstate && python3 pack.py unpack);fi
 python3 bound.py >bound.txt
 sh run.sh dev
 python3 verify.py
 python3 stats.py dev >dev.txt
 sh run.sh held
 python3 stats.py held >results.txt
 sh direct.sh
 python3 archive.py
fi
python3 more.py >extra.txt
sha256sum -c hashes.txt

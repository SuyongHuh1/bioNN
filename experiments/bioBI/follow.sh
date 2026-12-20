set -eu
cd "$(dirname "$0")"
g++ -O3 -std=c++17 follow.cpp -o follow
for m in missing traceHold traceLeak traceRandom;do ./follow "$m" <tasks.in > "$m.ext" & done
wait
python ext.py

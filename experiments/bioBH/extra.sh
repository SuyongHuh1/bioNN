set -eu
cd "$(dirname "$0")"
g++ -O3 -std=c++17 extra.cpp -o extra
i=20
for m in all only allind onlyind noise; do
 i=$((i+1)); ./extra "$m" "$i" <tasks.in > "$m.ext" &
done
wait
python extra.py

set -eu
cd "$(dirname "$0")"
g++ -O3 -std=c++17 bh.cpp -o bh
i=0
for m in four one two eight infinite sync none independent iid coin clean;do
 i=$((i+1)); ./bh "$m" "$i" <tasks.in > "$m.raw" &
 if [ $((i%5)) = 0 ]; then wait;fi
done
wait
python report.py

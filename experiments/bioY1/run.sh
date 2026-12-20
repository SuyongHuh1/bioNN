set -eu
cd "$(dirname "$0")"
python online.py
python local.py
for name in y online local;do
g++ -std=c++17 -O3 $name.cpp -o $name
pids=()
for i in {0..7};do ./$name $i & pids+=($!);done
for pid in "${pids[@]}";do wait "$pid";done
done
python report.py

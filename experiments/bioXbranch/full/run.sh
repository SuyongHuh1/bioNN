set -eu
cd "$(dirname "$0")"
python diagnose.py
for name in x diag;do
g++ -O3 -std=c++17 $name.cpp -o $name
pids=();for i in {0..7};do ./$name $i & pids+=($!);done
for pid in "${pids[@]}";do wait "$pid";done
done
python report.py

set -eu
cd "$(dirname "$0")"
python graph.py
python replay.py
python doubles.py
python mixed.py
for app in enumer exact small learn graph replay double mix; do
 g++ -std=c++17 -O3 "$app.cpp" -o "$app"
 if [[ "$app" = learn ]];then
   pids=()
   for i in {0..7}; do ./learn $i & pids+=($!); done
   for pid in "${pids[@]}"; do wait "$pid"; done
 elif [[ "$app" = exact ]];then ./exact >exact.txt
 else ./"$app";fi
done
python report.py >results.txt

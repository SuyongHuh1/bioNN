set -eu
cd "$(dirname "$0")"
python make_follow.py
python timing.py
for name in z frozen follow timing path example;do
 g++ -std=c++17 -O3 "$name.cpp" -o "$name"
 if [[ "$name" == "path" || "$name" == "example" ]];then
   ./"$name" > "$name.txt"
 else
   pids=()
   for i in {0..7};do ./"$name" "$i" & pids+=($!);done
   for pid in "${pids[@]}";do wait "$pid";done
 fi
done
python report.py > results.txt

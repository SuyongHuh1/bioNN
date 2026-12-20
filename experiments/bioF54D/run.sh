set -eu
g++ -O3 -march=native -std=c++17 "$1.cpp" -o "$1"
ids=()
for i in {0..7};do ./"$1" "$i" main & ids+=($!);done
for i in "${ids[@]}";do wait "$i";done

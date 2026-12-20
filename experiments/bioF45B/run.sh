set -eu
g++ -O3 -std=c++17 -march=native main.cpp -o run
ids=()
for i in {0..7};do ./run "$i" & ids+=($!); done
for i in "${ids[@]}";do wait "$i";done
python analysis.py > results.txt

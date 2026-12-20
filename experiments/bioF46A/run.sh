set -eu
g++ -std=c++17 -O3 -march=native -ffp-contract=off experiment.cpp -o run
ids=()
for i in {0..7};do ./run "$i" & ids+=($!);done
for i in "${ids[@]}";do wait "$i";done
python analysis.py > results.txt

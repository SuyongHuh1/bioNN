set -eu
g++ -std=c++17 -O3 general.cpp -o general
for m in 0 1 2 3 4 5;do ./general "$m" >"g$m.dat" & done
wait

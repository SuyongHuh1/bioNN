set -Ceu
mkdir mdev paired
g++ -std=c++17 -O3 -march=native -I../bioE3 matched.cpp -o matched
for s in 36000 36001;do
 ./matched "$s" >mdev/$s.csv
 diff <(grep '^[0-9].*,P,' mdev/$s.csv) <(grep ',P,' "${1:-.}/raw/$s.csv")
done
echo '8 P trajectories matched'
seq 38000 38127 |xargs -P8 -n1 bash -Cec 'timeout 900 ./matched "$1" >paired/"$1.csv" 2>paired/"$1.err"' _

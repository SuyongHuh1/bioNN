set -eu
cd "$(dirname "$0")"
bash run.sh 2 2000 60
bash run.sh 4 2100 24
bash stress.sh
python ambiguity.py
mkdir -p limited
sed 's/max(3,atoi(argv\[4\]))/atoi(argv[4])==4?4:3/' replay.cpp > limited/version.cpp
g++ -I. -O3 -std=c++17 -march=native limited/version.cpp -o limited/replay
(cd limited; for f in 8 16 32; do for d in 4 8 12 20; do ./replay 2100 24 $d $f > "r${f}_$d.csv"; done; python ../report.py $f; done)

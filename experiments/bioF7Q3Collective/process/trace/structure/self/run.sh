# sh run.sh BUILD_DIR FIRST LAST   (두 코어로 나눠 돌린다. 예: sh run.sh $(mktemp -d) 96001 96257)
set -eu
b=$(realpath "$1"); here=$PWD; export OPENBLAS_NUM_THREADS=1
(cd ../window && sed -n '/^set -eu/,/^header/p' run.sh | grep -v '^header' > "$b/prep.sh" && sh "$b/prep.sh" "$b")
(cd ../../redirect && CPLUS_INCLUDE_PATH="$PWD/../irregular" g++ -std=c++17 -O3 -DDIM=48 -w -I../formation -I../ensemble -I../cochange -I"$b/ratebuild" -I"$b/gated" -I"$b" -I../alignment "$here/self.cpp" -o "$b/q3self")
c=../../forget/cuts.txt; m=$((($2+$3)/2))
"$b/q3self" "$2" "$m" < $c > "$b/c1.csv" & "$b/q3self" "$m" "$3" < $c > "$b/c2.csv" & wait
python3 analyze.py "$b/c1.csv" "$b/c2.csv"

set -euo pipefail
w=$(mktemp -d)
sed 's/if(it!=cache.end()\&\&argc==2)return it->second;/\/\/ recompute every pair/' run.cpp >"$w/direct.cpp"
! grep -q 'return it->second' "$w/direct.cpp" || exit 1
g++ -std=c++17 -O3 -march=native -I../bioE3 "$w/direct.cpp" -o "$w/run"
cp observations.sha256 "$w/"
mkdir "$w/raw" "$w/dev"
root="$PWD"
cd "$w"
for s in 31000 31001 31002;do ./run "$s" "$root/../bioF72C/raw" >dev/"$s.csv";done
seq 32000 32255|xargs -P8 -n1 bash -Cec 'timeout 900 ./run "$1" >raw/"$1.csv" 2>raw/"$1.err"' _
sha256sum -c observations.sha256 >checked
wc -l checked

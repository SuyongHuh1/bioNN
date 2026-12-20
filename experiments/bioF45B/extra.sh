set -eu
g++ -O2 -ffp-contract=off check.cpp -o check
./check >check.txt
for f in long late; do
g++ -O3 -march=native "$f.cpp" -o "$f"
./"$f"
done
python extra.py > extra.txt

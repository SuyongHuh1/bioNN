set -eu
(cd ../split && python3 build.py && python3 follow.py)
python3 build.py
g++ -std=c++17 -O3 test.cpp -o test
pids=""
for v in A24 B24 C24 D24 E24 F24 B0 C0 D0 E0 F0 B48 C48 D48 E48 F48;do
 ./test "${v%[0-9]*}" "${v#?}" 30601 30850 M <../forget/cuts.txt >"m.$v" &
 pids="$pids $!"
done
for p in $pids;do wait "$p";done
cat m.[A-F][0-9]* >main.csv

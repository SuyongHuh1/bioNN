set -eu
for m in 0 1 2 3 4 5;do ./test "$m" 6 10001 1000 >"check$m.dat" & done
wait
python3 summarize.py check*.dat >results.txt

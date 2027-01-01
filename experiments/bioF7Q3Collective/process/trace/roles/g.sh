set -eu
sed "s/policy=='G'\&\&!rounds/(policy=='G'||policy=='L')\&\&!rounds/;s/if(!rounds\&\&policy=='J')/if(!rounds\&\&policy=='L')/" early.hpp >g.hpp
sed 's/early.hpp/g.hpp/' early.cpp >g.cpp
g++ -O3 -std=c++17 g.cpp -o g
pids=""
for v in A24 G0 G24 G48 L24;do
 ./g "${v:0:1}" "${v:1}" 31251 31500 M <../forget/cuts.txt >"g.$v" &
 pids="$pids $!"
done
for p in $pids;do wait "$p";done
cat g.[A-Z][0-9]* >g.csv

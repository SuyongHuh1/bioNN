set -eu
cd "$(dirname "$0")"
# Only the fixed-point variant changes. Release incoming locks to the old
# output as soon as that cell writes a transition away from that output.
sed 's/pairs\[g\]\[y\]\[old\].spent\[d\]=false;/for(int v=0;v<4;v++)pairs[g][v][old].spent[d]=false;/' variants.hpp > depart.hpp
sed 's/variants.hpp/depart.hpp/' test.cpp > depart.cpp
g++ -std=c++17 -O3 depart.cpp -o depart
./depart 2 > depart.dat
sed -e 's/8001/9001/g;s/9000/10000/g' depart.cpp > fresh.cpp
g++ -std=c++17 -O3 fresh.cpp -o fresh
./fresh 2 >fresh.dat
python3 follow.py

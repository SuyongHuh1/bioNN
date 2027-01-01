#!/bin/bash
set -eu
sed -e 's/struct Pair {/struct Pair { bitset<48> spent;/' -e 's/if(h<2.6)continue;/if(h<2.6 || p.spent[d])continue;\n            p.spent[d]=true; pairs[g][y][old].spent[d]=false;/' cell.cpp >latch.cpp
sed -e 's/cell.cpp/latch.cpp/g' -e 's/stress/lstress/g' stress.sh > lt.sh
bash lt.sh
cat lstress.txt

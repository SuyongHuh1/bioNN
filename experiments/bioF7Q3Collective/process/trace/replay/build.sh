set -eu
sed '/^void paths/,$d' ../allocation/test.cpp > core.hpp
sed -n '/^void paths/,/^    vector<int> index/{ /^void paths/d; /^    vector<int> index/d; p; }' ../allocation/test.cpp > paths.inc
g++ -std=c++17 -O3 run.cpp -o run

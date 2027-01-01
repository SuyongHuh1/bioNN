set -eu
(cd ../.. && python3 build.py)
(cd ../cycles && (cd .. && grep '^sed ' latch.sh | head -1 | bash) && python3 generate.py && grep '^sed .*variants.hpp > depart.hpp' follow.sh | bash)
python3 prepare.py
g++ -O3 -std=c++17 test.cpp -o test

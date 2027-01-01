set -eu
(cd ../.. && python3 build.py)
sed '/^int main/,$d' ../test.cpp | sed 's#"../cells/#"../../cells/#' > world.hpp
g++ -O3 -std=c++17 trace.cpp -o trace

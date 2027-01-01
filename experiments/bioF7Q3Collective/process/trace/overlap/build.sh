set -eu
b=$(realpath "$1")
name=$2
(
 cd ../cochange
 python3 rate-build.py "$b"
 sed '/^void evaluate(/,$d' rate.cpp > "$b/ratebuild/learning.hpp"
)
g++ -std=c++17 -O3 -DDIM=48 -Wall -Wextra -Wno-unused-parameter -I../cochange -I"$b/ratebuild" -I"$b/gated" -I"$b" "$name.cpp" -o "$b/$name"

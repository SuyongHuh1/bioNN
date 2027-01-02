set -eu
b=$(realpath "$1")
here=$PWD
mkdir -p "$b/ratebuild"
(
 cd ../formation
 o="$b/ratebuild"
 sed '/^int main(/,$d' form.cpp > "$o/testtools.hpp"
 sed '/^int main(/,$d' audit.cpp > "$o/context.hpp"
 # Compile this study with precisely the previous learner/header extraction.
 export CPLUS_INCLUDE_PATH="$PWD:$here${CPLUS_INCLUDE_PATH:+:$CPLUS_INCLUDE_PATH}"
 sed '/^g++ /,$d' build.sh > "$o/setup.sh"
 sh "$o/setup.sh" "$b"
)
g++ -std=c++17 -O3 -DDIM=48 -Wall -Wextra -Wno-unused-parameter -I../formation -I../ensemble -I../cochange -I"$b/ratebuild" -I"$b/gated" -I"$b" "$2.cpp" -o "$b/q3$2"

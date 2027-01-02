set -eu
b=$(realpath "$1")
export OPENBLAS_NUM_THREADS=1
export CPLUS_INCLUDE_PATH="$PWD/../irregular${CPLUS_INCLUDE_PATH:+:$CPLUS_INCLUDE_PATH}"
mkdir -p "$b/ratebuild" "$b/coupled"
sed '/^int main(/,$d' ../irregular/clock.cpp > "$b/ratebuild/schedule.hpp"
python3 direction.py "$b"
# Independent build from the same headers, preserving their include order.
sed '/^g++ /,$d' ../irregular/build.sh > "$b/prepare.sh"
sh "$b/prepare.sh" "$b"
g++ -std=c++17 -O3 -DDIM=48 -Wall -Wextra -Wno-unused-parameter -I../formation -I../ensemble -I../cochange -I"$b/ratebuild" -I"$b/gated" -I"$b" "$b/direction.cpp" -o "$b/q3direction"
fields=$(sed -n 's/^fields=//p' run.sh | sed 's/absWrite/n00,n01,n10,n11,p00,p01,p10,p11,raw,filtered,absWrite/')
run_set(){
 python3 ../cochange/run.py "$b" q3direction "$1" "$2" 72 "$fields" "$b/coupled/dir-$3.csv"
}
run_set 90001 4 dev
if [ "${2:-}" = dev ];then exit;fi
run_set 90101 256 test
python3 effects.py "$b/coupled"

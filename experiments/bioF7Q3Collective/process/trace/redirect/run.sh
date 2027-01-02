set -eu
b=$(realpath "$1")
mkdir -p "$b/redirect"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
sed '/^int main(/,$d' ../general_exception/compare.cpp > "$b/ge.hpp"
sed '/^fields=/,$d;s/ scope.cpp / redirect.cpp /;s/q3scope/q3redirect/' ../write_scope/run.sh > "$b/build-redirect.sh"
sh "$b/build-redirect.sh" "$b"
python3 batch.py "$b" 97001 4 dev
if [ "${2:-}" = dev ];then exit;fi
python3 batch.py "$b" 97101 256 test
python3 analyze.py "$b/redirect"

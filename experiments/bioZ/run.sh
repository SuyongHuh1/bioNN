set -eu
cd "$(dirname "$0")"
for stem in z new signed local; do
 g++ -O3 -std=c++17 -march=native "$stem.cpp" -o "$stem"
 "./$stem"
done
for code in summarize newsummary signedsum localsum; do python "$code.py"; done

set -eu
sha256sum -c plan.sha256
g++ -O3 -march=native -std=gnu++17 path.cpp -o path
./path
cut -d, -f1,2,3,5 cases.csv|tr ',' ' '|xargs -n4 sh -c './path "$@" check' _
sha256sum path.cpp engine.h cases.csv plan.md >freeze.sha256
cut -d, -f1,2,3,5 cases.csv|tr ',' ' '|xargs -P8 -n4 sh -c './path "$@" >raw/${1}_${2}_${3}.csv 2>raw/${1}_${2}_${3}.err' _

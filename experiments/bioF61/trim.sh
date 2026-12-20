set -eu
cut -d, -f1,2,3,5 cases.csv|tr ',' ' '|xargs -P6 -n4 sh -c './reduce "$@" >trim/${1}_${2}_${3}.txt' _

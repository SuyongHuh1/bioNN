set -eu
cd "$(dirname "$0")"
sed 's/if(old==y||gap/if(policy==7\&\&old==y)last[a][g]=0; if(old==y||gap/;s/policy==3)/policy==3||policy==7)/' flow.cpp >confirm.cpp
sed 's/"flow.cpp"/"confirm.cpp"/' double.cpp >probe.cpp
g++ -O3 -std=c++17 probe.cpp -o probe
./probe >double.txt
g++ -O3 -std=c++17 confirm.cpp -o confirm
./confirm 7 1 100 >1-7.dat
awk '{for(i=2;i<=11;i++)s[i]+=$i}END{for(i=2;i<=11;i++)printf "%s ",s[i]}' 1-7.dat

set -eu
for m in 0 1 2 3 4 5;do
 (for b in 4 6 8;do ./test $m $b 1 150; if [ "$m" -le 1 ];then break;fi;done >dev$m.dat)&
done
wait

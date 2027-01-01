set -eu
mkdir -p dev
for t in .10 .18 .25 .35 .45;do
 (for p in .20 .30 .45 .65;do ./cell 1 200 1 1 "$t" "$p";done > dev/$t)&
done
wait
cat dev/.*[0-9] | awk '{a[$1,$2,$5]+=$10} END{for(k in a){v=a[k];gsub(SUBSEP," ",k); print k,v}}' | sort -n -k1,1 -k2,2 -k3,3 >dev.txt

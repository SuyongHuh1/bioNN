cd $B; python3 probe6.py $B $B/llr_c16.json 1290000 6 지금,r8k1,r5k1둘째 >/dev/null 2>e1
cd $B/bioF7Q3Slow; python3 -u try.py '{"지금":{"fair":1,"rest":20},"r8k1":{"fair":1,"rest":20,"g_":-2,"base":0.8,"rate":1},"r5k1둘째":{"fair":1,"rest":20,"g_":-3,"base":0.5,"rate":1}}' 1290000 16 16 mushroom,soybean,optdigits,zoo > $B/llr_real.txt 2>&1
cd $B; sed "s/for mo in ('blank','pure')/for mo in ('pure',)/" probe6.py > probe7.py; GS=64 python3 probe7.py $B $B/llr_c64.json 1290000 4 지금,r8k1,r5k1둘째 >/dev/null 2>e2; echo done > $B/llr_done

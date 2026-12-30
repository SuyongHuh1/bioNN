cd "$(dirname "$0")"; rm -f cf_done; unset PYTHONSAFEPATH
python3 probe14.py $PWD $PWD/cf_k48.json '[[768,48,64,0.5,2,"real@"],[768,48,64,0.5,2,"real@late5s48"],[768,48,64,0.5,2,"ideal@"],[768,48,64,0.5,2,"ideal@late5s48"]]' 1420000 4 > cf_k48.log 2>&1
cd bioF7Q3Slow
python3 oldworlds.py 1420000 2080 '{"base":-5,"span":48}' > ../cf_worlds.txt 2>&1
FROM=1420000 python3 one_broken.py "$(cat ../s_one.json)" 12 16 3 > ../cf_broken.txt 2>&1
python3 try.py "$(cat ../s_al5.json)" 1420000 16 16 mushroom,soybean,optdigits,zoo > ../cf_real.txt 2>&1
python3 digits.py ../cf_dg.json 1420000 3 real:3: real:-5:span48 ideal:3: ideal:-5:span48 > ../cf_dg.txt 2>&1
echo done > ../cf_done

#!/bin/bash
set -euo pipefail
ulimit -s 65536
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
(cd ../bioF7L18K; python3 make.py) | sed '/^ unique_ptr<Z> saved;/,$d' > "$d/f.cpp"
cat >> "$d/f.cpp" <<'CPP'
 for(int ph=0;ph<2;ph++){
   printf("order,%d,%d,",seed,ph);
   for(int j:seq[ph])printf("%02x",j);
   puts("");
   stream=ph;
   memset(z.s.x,0,sizeof z.s.x);
   for(int pos=ph?-32:0;pos<32;pos++){
     int k=pos+32,j=ph?(k%2)*16+(k/2)%16:pos;
     z.feel(aim(j));
     if(pos<0)continue;
     printf("scene,%d,%d,%d,",seed,ph,j);
     for(int q=0;q<8;q++)printf("%d",z.wv[q]>0);
     printf(",");
     for(int i=0;i<32;i++)printf("%d",int(z.da[i]*8));
     puts("");
   }
 }
 return 0;
}}}
CPP
g++ -std=c++17 -O2 -mavx2 -mno-fma -ffp-contract=off -fno-tree-vectorize -w -I../bioF7L18/noteacher "$d/f.cpp" -o "$d/f"
export MODE=AB ARM=R LIMIT=0
for s in {89030..89033};do
 "$d/f" "$s" DIR 1 WIDE 1 LO 0 HI 4 KEEP 0 RACE 1 RF .1 FAST 1 KT 8 CAP 4096 TL 128 DEP 4 MD 5 NB 16 RD 32 GP 24 END 46 CH 2 PG .001 PRT 0 QP 0 NOIN 1
done >features.csv

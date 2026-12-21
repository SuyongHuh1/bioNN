"""Historical comparison only. Use every R arm before cue selection in 6Q."""
import glob,gzip,statistics as st
rows=[]
for f in sorted(glob.glob('../bioF76Q/seeds-*.csv.gz')):
    for line in gzip.open(f,'rt'):
        k,*a=line.strip().split(',')
        if k=='S':initial=int(a[4]).bit_count()
        if k=='Z' and a[0]=='0':
            A=int(a[1]).bit_count();B=int(a[2]).bit_count()
            rows.append((initial/4,A/4,B/4,(A+B)/8,A>=3 and B>=3,A+B==8))
assert len(rows)==2048
print('6Q R all before selection',len(rows),'initial A B J joint3 perfect')
print(*map(st.mean,zip(*rows)))

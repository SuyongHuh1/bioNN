"""Post hoc same-state check, no intervention in N."""
import csv,gzip,glob
from collections import Counter
for rule in ('P','L','H'):
    c=Counter()
    for f in glob.glob('seeds-*.csv.gz'):
        for row in csv.reader(gzip.open(f,'rt')):
            tag,*a=row
            if tag=='S':arm=a[3];m=int(a[4])
            if tag!='E' or arm!='N':continue
            j,end,u,tr,alt,n,*v=map(int,a)
            if n:
                q=v[:n];marked=[x for x in q if x%4];cells={x//32 for x in marked}
                block={'P':len(marked)==n,'L':all(x//32 in cells for x in q),'H':2*len(marked)>=n}[rule]
                for name,flag in [('all',True),('damage',m&~end),('safe_gain',m!=end and m&~end==0),('fix',end&(1<<j)),('up',end.bit_count()>m.bit_count())]:
                    if flag:c[name]+=1;c[name+'_blocked']+=block
            m=end
    print(rule,dict(c))

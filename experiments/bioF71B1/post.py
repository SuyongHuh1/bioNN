# Descriptive only. Conditioned on post-treatment outcomes.
import glob,csv,pandas as pd
v=[]
for f in sorted(glob.glob('raw/512-2-*.csv')):
    for z in csv.reader(open(f)):
        if z[6]=='0':continue
        a,b,ab,y=map(int,z[8:12])
        e=a.bit_count()>=3
        kept=z[-1]==format(a,'x')*128
        v.append([int(z[5]),int(z[3]),int(z[15]),int(z[18]),e,e and kept,y.bit_count()>b.bit_count(),int(z[0])])
d=pd.DataFrame(v,columns='L type edits active eligible kept better seed'.split())
d['none']=d.edits==0
d['changed']=d.active>0
d['strong']=d.kept & d.better & d.changed
print('all B edits')
print(d.groupby('L').edits.agg(['mean','median']))
print('A eligible')
print(d[d.eligible].groupby('L').edits.agg(['mean','median']))
print('eligible and kept')
print(d[d.kept].groupby('L').agg({'kept':'sum','none':'sum','changed':'sum','better':'sum','strong':'sum','edits':'median'}))
print('strong by type')
print(d.groupby(['L','type']).strong.sum())

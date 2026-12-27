import csv,collections
import glob
rows=[r for p in glob.glob('probe-*.csv') for r in csv.reader(open(p))]
d={(x[1],x[6]):int(x[11]) for x in rows if x[0]=='edge'}
c=collections.Counter()
for x in rows:
    if x[0]=='pair' and x[4]=='0':
        c[bool(d[x[1],x[2]] and d[x[1],x[3]]),int(x[5])>0]+=1
print(c)
import statistics as st
for pg in ('0.001','0.003'):
    for u in ('0','4'):
        for k in ('1','3'):
            a=[r for r in csv.reader(open('budget.csv')) if r[2:5]==[pg,k,u]]
            print(pg,u,k,'hit',st.mean(int(r[7]) for r in a),'at hit %',st.mean(int(r[8]) for r in a)*100/32,'attempts',[int(r[10]) for r in a])
for seed in range(89030,89034):
    for g in '01':
        a=[r for r in rows if r[0]=='edge' and int(r[1])==seed and r[4]==g]
        print(seed,g,'G>0,=0,<0',sum(float(r[9])>0 for r in a),sum(float(r[9])==0 for r in a),sum(float(r[9])<0 for r in a))

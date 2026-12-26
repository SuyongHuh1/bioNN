import csv
from statistics import mean as m,stdev
from math import sqrt
ids=range(486000,486016)
base={};d={};rates={}
for i,a,b,*v in csv.reader(open('raw.csv')):
    if a=='E' and b!='stats':base[int(i),b,*v[:3]]=v[3:]
for i,k,*v in csv.reader(open('protect.csv')):
    i=int(i)
    if k=='stats':continue
    if k=='rate':
        rates[i,v[0]]=list(map(float,v[1:]));continue
    r,p,mode,n,h,w,s,t=v
    if k=='T' or k[1]=='U':assert v[3:]==base[i,k[0],r,p,mode],(i,k,r,p,mode,v[3:],base[i,k[0],r,p,mode])
    assert sum(map(int,[h,w,s,t]))==int(n)
    d[i,k,p,int(mode)]=[100*int(x)/int(n) for x in [h,w,s,t]]
assert len(d)==16*42 and len(rates)==96
print('E baseline matches T0,T40,X40 both modes all 16 seeds')
for branch in 'TX':
    assert all(abs(rates[i,branch+'A'][2]-rates[i,branch+'M'][2])<1e-6 for i in ids)
    for a in 'UAM':
        print(branch+a,'spikes, calculated, applied',*[round(m(v),5) for v in zip(*(rates[i,branch+a] for i in ids))])
for mode in [0,1]:
    print('continuous',mode,'W H Q (hit/wrong/silent/tie)')
    for branch in 'TX':
        for a in 'UAM':
            print(branch+a,*['/'.join('%.2f'%m(v) for v in zip(*(d[i,branch+a,p,mode] for i in ids))) for p in 'WHQ'])
        for a,p,b in [('U','W',5),('M','W',5),('U','H',-5)]:
            z=[d[i,branch+'A',p,mode][0]-d[i,branch+a,p,mode][0] for i in ids]
            x=m(z);e=4.5*stdev(z)/sqrt(len(ids))
            print(branch,'A-'+a,p,'%.2f [%.2f,%.2f]'%(x,x-e,x+e),'>',b,'yes' if x-e>b else 'no' if x+e<=b else '?')

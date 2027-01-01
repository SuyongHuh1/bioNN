from statistics import mean,stdev
import csv
for name,pairs in [('3',[(6,5)]),('4',[(8,2),(8,9),(8,10)])]:
 x={(s,k):(e/126,r/21,f/21,m.bit_count()/21) for s,k,e,r,f,m,g,u in (map(int,row) for row in csv.reader(open(name+'.csv')))}
 for a,b in pairs:
    print(name,a,b,end=' ')
    for j in range(4):
        d=[100*(v[j]-x[s,b][j]) for (s,k),v in x.items() if k==a]
        assert len(d)==500
        print('%.2f±%.2f'%(mean(d),1.96*stdev(d)/500**.5),end=' ')
    print()

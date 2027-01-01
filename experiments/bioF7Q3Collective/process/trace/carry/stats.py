import csv,statistics as st
rows=[list(map(int,row)) for row in csv.reader(open('raw.csv'))]
assert len(rows)==2000
def ci(v):
 return '%.2f±%.2f'%(100*st.mean(v),196*st.stdev(v)/len(v)**.5)
pos=sum((a<<j)>>(2*d+1)&1 for a in [9,11,13,15] for j in range(3) for d in range(3))
print('n+',pos)
for start in [25501,26001]:
 for kind in [0,3]:
    r=[x for x in rows if x[1]==kind and start<=x[0]<start+500]
    assert len(r)==500
    print(start,kind,'rank4,valid,LP,patterns',sum(x[3]==4 for x in r),sum(x[4] for x in r),sum(x[5] for x in r),len(set(x[2] for x in r)))
    def ba(x,i):return .5*(x[i]/pos+x[i+1]/(36-pos))
    for i,m in zip(range(6,18,3),['K','z','shuffle','u']):
        print(m,ci([ba(x,i) for x in r]),*[ci([x[i+j]/d for x in r]) for j,d in enumerate([pos,36-pos,1])])
    print('z-K',ci([ba(x,9)-ba(x,6) for x in r]))
    for i,m in zip(range(18,38,4),['K','off','mix','split','u']):
        print(m,*[ci([x[i+j]/d for x in r]) for j,d in enumerate([48,12,4,1])])
    print('split-mix',ci([(x[31]-x[27])/12 for x in r]))
    print('split full domain',ci([x[38]/128 for x in r]),'perfect',sum(x[38]==128 for x in r))

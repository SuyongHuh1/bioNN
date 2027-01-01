import csv,collections,math,statistics
groups=collections.defaultdict(dict)
with open('raw.csv') as f:
    reader=csv.reader(f);next(reader)
    for seed,k,r,q,*row in reader:
        n=list(map(int,row));assert seed not in groups[k,r,q]
        groups[k,r,q][seed]=n
assert len(groups)==144
def mean(x):return sum(x)/len(x)
def metrics(row,base):
    a,b,c,d,e,f,g,h,i=row[8:]
    return [100*(1-sum(row[:4])/sum(base[:4])),100*(1-sum(row[4:8])/sum(base[4:8])),100*a,100*b,100*c,100*d/84,100*e/28,100*f/2592,100*g/2592,100*h/max(i,1)]
labels='loss usedLoss pair run12 run120 event relation final exact rare'.split()
with open('means.txt','w') as o,open('delta.txt','w') as d,open('counts.txt','w') as u:
    print('kind rule q',*labels,file=o)
    print('kind rule q vs metric pp lo hi',file=d)
    print('kind rule q U W C R usedU usedW usedC usedR lossP10 lossP90',file=u)
    for (k,r,q),rows in groups.items():
        base=groups[k,'H','0']
        assert len(rows)==500 and rows.keys()==base.keys()
        vals=[metrics(row,base[i]) for i,row in rows.items()]
        print(k,r,q,*(round(mean(v),3) for v in zip(*vals)),file=o)
        loss=sorted(x[0] for x in vals)
        print(k,r,q,*(round(mean(v),3) for v in list(zip(*rows.values()))[:8]),round(loss[49],2),round(loss[449],2),file=u)
        if r not in ['L','T','P']:continue
        for ctrl in (['H',r+'G',r+'N'] if r!='P' else ['H','T']):
            other=groups[k,ctrl,'0' if ctrl=='H' else q]
            if len(ctrl)==2:assert all(v[:4]==other[i][:4] for i,v in rows.items())
            if ctrl=='LG':assert rows==other
            if q!='50':continue
            ref=[metrics(other[i],base[i]) for i in rows]
            for name,x,y in zip(labels,zip(*vals),zip(*ref)):
                if name not in (labels[:2]+(labels[5:] if k=='3' else labels[2:5])):continue
                diff=[a-b for a,b in zip(x,y)]
                m=mean(diff);w=1.96*statistics.stdev(diff)/math.sqrt(500)
                print(k,r,q,ctrl,name,*(round(v,3) for v in [m,m-w,m+w]),file=d)

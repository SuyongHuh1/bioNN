"""Recount paired outcomes from archived event strings, without pandas."""
import csv,glob,collections,statistics
stats=collections.defaultdict(collections.Counter)
pairs=collections.defaultdict(collections.Counter)
for f in glob.glob('raw/*.csv'):
    n,s=map(int,f[4:-4].split('-'))
    data=list(csv.reader(open(f)))
    assert len(data)==28
    for i in range(0,28,7):
        group=data[i:i+7]
        assert [r[4] for r in group]==['L0','L1','L2','L3','Z','M0','M1']
        assert group[5][-1]==group[6][-1]
        for r in group:
            assert (int(r[0]),int(r[1]))==(s,n)
            a,pre,ab,b=map(int,r[5:9])
            keep=a in (7,11,13,14,15) and set(r[-2])=={format(a,'x')}
            gain=bin(b).count('1')>bin(pre).count('1')
            stats[n,r[4]].update(dict(total=1,kept=keep,strong=keep and gain and int(r[13])>0,hits=bin(ab*16+b).count('1')))
        if n==512 and int(group[0][5]).bit_count()>=3:
            for j in [0,5]:
                u,v=group[j:j+2]
                h=lambda x:len(set(x[-2]+format(int(x[5]),'x')))==1
                pairs[u[4]][h(u),h(v)]+=1
for r in csv.DictReader(open('summary.csv')):
    d=stats[int(r['N']),r['arm']]
    for k in ['total','kept','strong']:assert d[k]==int(r[k])
    assert 12.5*d['hits']/d['total']==float(r['J'])
for arm,d in sorted(pairs.items()):
    print(arm,'vs near, eligible A, kept neither/far only/near only/both',*[d[k] for k in [(False,False),(True,False),(False,True),(True,True)]])

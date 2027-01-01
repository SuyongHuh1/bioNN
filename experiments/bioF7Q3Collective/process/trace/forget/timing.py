from pathlib import Path
exec(Path('stats.py').read_text().split('with open(\'means.txt\'')[0].replace('raw.csv','mechanism.csv').replace('==144','==28'))
with open('timing.csv') as f:
    rows=csv.reader(f);next(rows)
    for seed,k,r,miss,*row in rows:
        v=list(map(int,row))
        ref=groups[k,'I','50'][seed]
        groups[k,r,'50'][seed]=[int(miss)>0,ref[:4]!=v[:4],*metrics(v,groups[k,'H','0'][seed])]
with open('timing.txt','w') as f:
    print('kind rule anyMismatch finalMismatch',*labels,'IminusCtrlRun120 lo hi',file=f)
    for k in '0123':
        for r in ['G4','N4']:
            d=groups[k,r,'50'];assert len(d)==500
            delta=[100*groups[k,'I','50'][i][10]-x[6] for i,x in d.items()]
            m=mean(delta);h=1.96*statistics.stdev(delta)/math.sqrt(500)
            print(k,r,*(round(mean(x)*(100 if j<2 else 1),3) for j,x in enumerate(zip(*d.values()))),m,round(m-h,3),round(m+h,3),file=f)

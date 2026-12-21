import csv,glob,statistics,collections
from pathlib import Path
bc=int.bit_count
moves={}
diff=collections.defaultdict(list)
for f in sorted(glob.glob('raw/*.csv')):
    for r in csv.reader(open(f)):
        if r[0]=='D':
            s,t,v,h,k,j,first,o,x,src,wx,_,_,_,_,u=map(int,r[1:17])
            combos=[list(map(int,r[17:]))]
            g='U'
        elif r[0]=='P':
            g='RSLTO'[int(r[1])]
            combos=[list(map(int,r[4:13])),list(map(int,r[13:]))]
        else:continue
        vals=[]
        for y,srcy,wy,bn,hit,tm,port,w,z in combos:
            joint=lambda a: a%16==o%16 and bc(a)>bc(o)
            loss=lambda a: bc(a%16)<bc(o%16)
            vals.append([100*joint(z),100*(joint(z) and not joint(u) and not joint(w)),12.5*(bc(z)-bc(o)),100*loss(z)])
            key=(s,t,v,h,min(x,y),max(x,y))
            record=(o,u if x<y else w,w if x<y else u,z,first)
            assert moves.setdefault(key,record)==record
        if g!='U':
            delta=lambda a:(1 if a>0 else -1)*(3-2*abs(a))
            group='opposite' if delta(wx)!=delta(wy) else 'same'
            d=[a-b for a,b in zip(*vals)]
            diff[g,s,(t,v),h,k].append(d)
            if g=='R':diff[group,s,(t,v),h,k].append(d)
def collapse(rows):
    grouped=collections.defaultdict(list)
    for key,values in rows.items():grouped[key[:-1]].append([statistics.mean(col) for col in zip(*values)])
    return grouped
seed=collapse(collapse(collapse(diff)))
tests={(r['group'],r['metric']):float(r['mean']) for r in csv.DictReader(open('tests.csv'))}
for (g,),values in collapse(seed).items():
    avg=[statistics.mean(v) for v in zip(*values)]
    if len(g)==1:
        for m,val in zip(['joint','exclusive','J','loss'],avg):assert abs(tests[g,m]-val)<1e-8
    else:
        print('Post hoc R',g,'seed count',len(values),'joint, exclusive, J, loss (pp)',[round(x,4) for x in avg])
print('Verified 20 matched differences')
tot=collections.Counter()
with open('reversals.csv','x') as o:
    w=csv.writer(o);w.writerow('seed type rev path lo hi before one two both first'.split())
    for key,(a,b,c,z,first) in moves.items():
        success=(a%16==z%16 and bc(z)>bc(a))
        flat=a==b==c
        cost=max(bc(b%16),bc(c%16))<bc(a%16)
        bad=max(bc(b),bc(c))<bc(a)
        revived=bad and bc(z)>bc(a)
        if revived:w.writerow([*key,a,b,c,z,first])
        tot.update(dict(total=1,flat=flat,flatJoint=flat and success,bothLoss=cost,bothLossJoint=cost and success,origCostJoint=cost and success and not first,bothBad=bad,badReverse=revived,badJoint=bad and success,originalBadJoint=bad and success and not first))
print(dict(tot))

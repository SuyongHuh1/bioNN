import csv,glob,collections,statistics
from itertools import product
bc=int.bit_count
counts=collections.defaultdict(collections.Counter)
groups=collections.defaultdict(list)
seen=set();positions=collections.Counter();special=[]
for f in sorted(glob.glob('raw/*.csv')):
    for r in csv.reader(open(f)):
        if r[0]!='D':continue
        s,t,v,h,k,m,j,first,x,wx,tx,y,wy,ty,*grid=map(int,r[1:])
        orig=grid[4]
        def val(a,b):return grid[3*(1+a)+1+b]
        def effect(mask):
            return (bc(mask)-bc(orig),int(mask%16==orig%16 and bc(mask)>bc(orig)),int(bc(mask%16)<bc(orig%16)))
        plus,minus=effect(val(1,0)),effect(val(-1,0))
        groups[s,m].append([tx*(a-b)*scale/2 for a,b,scale in zip(plus,minus,(12.5,100,100))])
        for dx,dy in product([-1,1],repeat=2):
            a,b,c=val(dx,0),val(0,dy),val(dx,dy)
            u,vv,w=effect(a),effect(b),effect(c)
            name='bothBad' if max(u[0],vv[0])<0 else 'bothGood' if min(u[0],vv[0])>0 else 'bothFlat' if u[0]==vv[0]==0 else 'other'
            counts[name].update(dict(total=1,positive=w[0]>0,zero=w[0]==0,negative=w[0]<0,joint=w[1]))
            key=(s,t,v,h,*sorted([(x,dx),(y,dy)]))
            if key in seen:continue
            seen.add(key)
            if a==b==orig:
                positions.update(dict(inert=1,inertGain=w[0]>0,inertLoss=w[0]<0,inertJoint=w[1],inertJointOriginal=w[1] and not first))
            if w[1] and u[2] and vv[2]:
                special.append([s,t,v,h,k,m,j,first,x,wx,dx,y,wy,dy,orig,a,b,c,tx==dx and ty==dy])
            if name=='bothBad' and w[0]>0:
                positions.update(dict(reversal=1,reversalOriginal=not first))
            if u[1] and vv[1]:
                positions.update(dict(eachJoint=1,remainJoint=w[1]))
for r in csv.DictReader(open('pairedTotal.csv')):
    for name,n in counts[r['class']].items():assert int(r[name])==n
for r in csv.DictReader(open('tests.csv')):
    if r['test'].split()[-1] not in ['J','joint','loss']:continue
    mode,name=r['test'].split()
    idx=['J','joint','loss'].index(name)
    delta=statistics.mean(statistics.mean(x[idx] for x in g) for (s,m),g in groups.items() if m==int(mode))
    assert abs(delta-float(r['mean']))<1e-8
with open('special.csv','x') as out:
    w=csv.writer(out);w.writerow('seed type rev path pos mode draw first x wx dx y wy dy orig a b both timingAligned'.split());w.writerows(special)
print('verified 6 direction contrasts and all raw pair classes')
print('post hoc deduplicated by seed type rev path unordered edge-direction pair',len(seen))
print(dict(positions))
print('both single A counts decline, combined preserve A and gain B:',len(special),'of which original A retained:',sum(not row[7] for row in special))

import glob,csv,gzip,statistics as st,math
from collections import defaultdict
D=defaultdict(dict)
arms=['I','W','P','WP']
for file in sorted(glob.glob('seeds-*.csv.gz')):
    for row in csv.reader(gzip.open(file,'rt')):
        seed,typ,rev=map(int,row[:3]);key=seed,typ,rev;arm=row[3]
        A,B,a,b,err,w,net,act,aw,ab,bb=map(int,row[4:15])
        path=[int(x,16) for x in row[15]]
        assert len(path)==128 and path[-1]==a and act<=net<=w and arm not in D[key]
        assert arm in ('P','WP') or (ab==bb==0)
        pc=int.bit_count; eligible=pc(A)>=3
        cont=all(x==A for x in path)
        strong=eligible and cont and pc(b)>pc(B) and act>0
        D[key][arm]=dict(J=(pc(a)+pc(b))/8,strong=int(strong),initial=pc(A)/4,A=pc(a)/4,
            preB=pc(B)/4,B=pc(b)/4,loss=(pc(A)-pc(a))/4,gain=(pc(b)-pc(B))/4,
            joint3=int(pc(a)>=3 and pc(b)>=3),perfect=int(a==b==15),
            nonstop=int(A==15 and cont and b==15),eligible=int(eligible),
            stable=int(eligible and cont),improved=int(pc(b)>pc(B)),zero=int(w==0),
            writesA=aw,writesB=w,blockedA=ab,blockedB=bb,held=pc(A&a),start=pc(A),
            overFreeze=(pc(a)+pc(b)-pc(A)-pc(B))/8)
assert set(D)=={(s,t,r) for s in range(58000,58128) for t in [0,5] for r in [0,1]}
assert all(set(z)==set(arms) for z in D.values())
print('metric',*arms)
for k in next(iter(D.values()))['I']:
    print(k,*(st.mean(z[a][k] for z in D.values()) for a in arms))
print('pooledRetention',*(sum(z[a]['held'] for z in D.values())/sum(z[a]['start'] for z in D.values()) for a in arms))
for k in ['strong','eligible','stable','joint3','perfect','nonstop','zero']:
    print('count_'+k,*(sum(z[a][k] for z in D.values()) for a in arms))
for k in ['J','strong','initial','A','B','joint3','overFreeze']:
    raw=[[st.mean(D[s,t,r][a][k] for t in [0,5] for r in range(2)) for a in arms] for s in range(58000,58128)]
    for name,weights in [('WP-I',[-1,0,0,1]),('WP-W',[0,-1,0,1]),('WP-P',[0,0,-1,1]),('interaction',[1,-1,-1,1]),('W-I',[-1,1,0,0]),('P-I',[-1,0,1,0])]:
        d=[sum(x*y for x,y in zip(row,weights)) for row in raw]
        m=st.mean(d);h=3.2*st.stdev(d)/math.sqrt(len(d))
        print(k,name,m,m-h,m+h,'nonzero',sum(v!=0 for v in d))

import csv,statistics as st,math,collections
def load(name,n):
    g=collections.defaultdict(list)
    for r in csv.DictReader(open(name+'.csv')):
        t=r.pop('mode');i=int(r.pop('seed'))
        g[t,i].append({k:int(v) for k,v in r.items()})
    assert len(g)==1500
    for (m,i),a in g.items():
        assert [r['step'] for r in a]==list(range(1,n+1))
        assert sorted(r['cue' if n==21 else 'g'] for r in a)==list(range(n))
        assert all(r.get('cue',r.get('g'))==s.get('cue',s.get('g')) for r,s in zip(a,g['H',i]))
    return g
def agg(seq):return round(st.mean(seq),4)
def table(name,rows):
    with open(name+'.txt','w') as f:
        print('mode',*next(iter(rows.values())).keys(),file=f)
        for m in 'HID':
            a=[v for (t,i),v in rows.items() if m==t]
            print(m,*(agg(x[k] for x in a) for k in a[0]),file=f)
    with open(name+'Diff.txt','w') as f:
        print('vsH metric difference low high',file=f)
        for m in 'ID':
            for key in rows['H',19501]:
                d=[v[key]-rows['H',i][key] for (t,i),v in rows.items() if t==m]
                mean=st.mean(d);w=1.96*st.stdev(d)/math.sqrt(len(d))
                print(m,key,*(round(x,4) for x in (mean,mean-w,mean+w)),file=f)
p=load('paths',21);mix=load('mix',7)
def total(rows,k):return sum(r[k] for r in rows)
out={}
for (m,i),a in p.items():
    for j,r in enumerate(a):
        assert r['mask'].bit_count()==r['total'] and r['mask']>>j==r['hit']
        assert r['reused']==sum(r[k] for k in 'UWCR')<=r['eligible']
        assert r['active']<=3376 and (m!='H' or not r['deleted'])
        assert r['acquired'].bit_count()==total(a[:j+1],'hit')
    f=a[-1];b=a[1:]
    out[m,i]=dict(acquired=total(a,'hit'),newPct=100*total(a,'hit')/21,final=f['total'],kept=(f['mask']&f['acquired']).bit_count(),peak=max(r['total'] for r in a),pairs=f['pairs'],active=f['active'],updates=total(a,'writes'),erased=total(a,'deleted'),writes=total(a,'writes')+total(a,'deleted'),reused=total(b,'reused'),eligible=total(b,'eligible'),reuseSteps=sum(r['reused']>0 for r in b),newAfterFirst=total(b,'hit'),lostKO=sum(r['hit'] and not r['ko'] for r in b),lostRnd=sum(r['hit'] and not r['rnd'] for r in b),gainKO=sum(not r['hit'] and r['ko'] for r in b),overlap=total(b,'overlap'),**{k:total(b,k) for k in 'UWCR'})
table('summary',out)
with open('steps.txt','w') as f:
    print('mode step newPct oldPct total pairs active reused writes',file=f)
    for m in 'HID':
        for j in range(21):
            a=[v[j] for (t,i),v in p.items() if t==m]
            print(m,j+1,total(a,'hit')/5,round((total(a,'total')-total(a,'hit'))/(5*j),3) if j else '-',*(total(a,k)/500 for k in ['total','pairs','active','reused']), (total(a,'writes')+total(a,'deleted'))/500,file=f)
out={}
for key,a in mix.items():
    r=a[-1]
    out[key]=dict(event=100*r['event']/84,relation=100*r['relation']/28,new=100*total(a,'new')/84,final=100*r['final']/2592,exact=100*r['exact']/2592,rare=100*r['rhit']/r['rare'],updates=total(a,'writes'),erase=total(a,'deleted'))
table('mixture',out)
with open('mixsteps.txt','w') as f:
    print('mode step newPct eventPct relationPct',file=f)
    for m in 'HID':
        for j in range(7):
            a=[v[j] for (t,i),v in mix.items() if t==m]
            print(m,j+1,total(a,'new')/60,total(a,'event')/(60*(j+1)),total(a,'relation')/(20*(j+1)),file=f)

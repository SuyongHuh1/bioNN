import collections,csv,gzip,glob
import numpy as np
rows=[];matched=[];diff=collections.Counter()
def ids(s):return list(map(int,s.split('.'))) if s else []
def metrics(m):
    a=(base&15&~m)==0
    b=(m>>4).bit_count()>(base>>4).bit_count()
    return [m.bit_count()/8,a and b,a,b]
for fn in sorted(glob.glob('seeds-*.csv.gz')):
    with gzip.open(fn,'rt') as f:
        it=csv.reader(f)
        for h in it:
            assert h[0]=='B'
            seed,typ,rev,base=map(int,h[1:])
            seen=set()
            for r in range(4):
                R=next(it)
                assert R[:2]==['R',str(r)] and R[3][:16] not in seen
                seen.add(R[3][:16])
                assert all(sorted(R[3][i:i+4])==list('0123') for i in range(0,32,4))
                rec={};startA=(base&15).bit_count()
                for mode in 'FHSU':
                    pending={};n=c=d=u=mixed=0
                    intact=True
                    for t in range(32):
                        entry=next(it);a=None
                        if entry[0]=='D':
                            assert mode=='H' and mixed==0 and int(entry[1])==t
                            k,H,S,U,N,ds,du=map(int,entry[2:9])
                            a={int(y.split(':')[0]):[int(b)-1 for b in y.split(':')[1]] for y in entry[10:]}
                            assert sorted(entry[9])==list('1234')
                            matched.append((seed,np.array([metrics(y) for y in [H,S,U,N]],float)))
                            diff.update(dict(S_set=ds,U_set=du,S_mask=int(H!=S),U_mask=int(H!=U),N_mask=int(H!=N)))
                            entry=next(it)
                        assert entry[0]==mode and int(entry[1])==t
                        m,cancel,due=map(int,entry[2:5]);ed,undo=map(ids,entry[5:])
                        intact &= metrics(m)[2]
                        n+=len(ed);c+=cancel;d+=due;u+=len(undo)
                        assert len(set(ed))==len(ed) and len(set(undo))==len(undo)
                        if mode=='F':
                            assert cancel==due==len(undo)==0
                            continue
                        assert sum(q in pending for q in ed)==cancel
                        for q in ed:pending[q]=t
                        ripe={q for q in pending if pending[q]==t-4}
                        assert len(ripe)==due and set(undo)<=ripe
                        for q in ripe:del pending[q]
                        if mode=='H' and 0<len(undo)<due:
                            mixed+=1
                            if mixed==1:
                                assert a is not None and set(a)==ripe and len(undo)==k and m==H
                                assert set(undo)=={q for q,v in a.items() if sum(i*z for i,z in enumerate(v,1))<0}
                        elif a is not None:raise AssertionError()
                    assert mode=='F' or c+d+len(pending)==n
                    rec[mode]=metrics(m)+[intact,n,u,n+u,c,d,len(pending)]
                rows.append((seed,typ,rev,r,startA,np.array([rec[k] for k in 'HFSU'],float)))
assert len(rows)==len(set(x[:4] for x in rows))==2048
print('first mixed:',len(matched),diff)
for title,z,arms in [('all',rows,'HFSU'),('matched',matched,'HSUN'),('A3',[x for x in rows if x[4]>=3],'HFSU')]:
    group=collections.defaultdict(list)
    for x in z:group[x[0]].append(x[-1])
    print(title,'seeds',len(group),'trials',len(z))
    if len(group)<2:continue
    v=np.array([np.mean(y,0) for y in group.values()])
    print('metric',*arms,'then H minus each control: mean low high')
    for i,m in enumerate('J K P B P_cont L0 rollback writes cancel mature pending'.split()[:v.shape[2]]):
        out=list(v[:,:,i].mean(0))
        for j in [1,2,3]:
            delta=v[:,0,i]-v[:,j,i]
            h=3.2*delta.std(ddof=1)/np.sqrt(len(v))
            out.extend([delta.mean(),delta.mean()-h,delta.mean()+h])
        print(m,*('%.7f'%b for b in out))

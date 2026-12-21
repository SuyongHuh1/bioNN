from collections import defaultdict
import csv,glob,gzip,statistics as st,math
out=defaultdict(dict);paths={};initial={}
for folder in ('','supplement/'):
    for f in sorted(glob.glob(folder+'seeds-*.csv.gz')):
        it=csv.reader(gzip.open(f,'rt'))
        for _,s,t,r,arm,m in it:
            k=int(s),int(t),int(r);m=int(m)
            assert initial.setdefault(k,m)==m
            seq=[];n=0;edits=0
            for _ in range(128):
                kind,j,*a=next(it);j=int(j);seq.append(j)
                assert (kind=='C')==bool(m&(1<<j))
                if kind=='C':continue
                reach,count,natural,proposal,end,*q=map(int,a)
                if arm=='X':
                    assert natural==len(q)
                    assert end==(m if m&~proposal else proposal)
                    assert not m&~end
                    n+=proposal!=end
                    if proposal==end:edits+=len(q)
                m=end
            assert paths.setdefault(k,seq)==seq
            out[k][arm]=(m.bit_count()/4,m==15,n,edits)
assert len(out)==512 and all(set(g)==set('NOGDX') for g in out.values())
print('X mean accuracy, perfect count, rejections, accepted edits')
print(st.mean(g['X'][0] for g in out.values()),*[sum(g['X'][i] for g in out.values()) for i in range(1,4)])
for name,weights in [('X-N',[-1,0,0,1]),('G-X',[0,0,1,-1]),('interaction',[1,-1,1,-1])]:
    d=[st.mean(sum(w*out[s,t,r][a][0] for w,a in zip(weights,'NOGX')) for t in [0,5] for r in range(2)) for s in range(59000,59128)]
    m=st.mean(d);h=3.2*st.stdev(d)/math.sqrt(len(d))
    print(name,m,m-h,m+h,'nonzero',sum(x!=0 for x in d))

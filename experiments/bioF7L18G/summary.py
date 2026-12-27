from pathlib import Path
import csv,statistics as st,sys,zlib,base64
from collections import defaultdict
if len(sys.argv)>1:
    raw=Path(sys.argv[1]).read_bytes()
else:
    raw=zlib.decompress(base64.b64decode(Path('raw.zlib.b64').read_text()))
rows=list(csv.reader(raw.decode().splitlines()))
def group(key):return [r for r in rows if r[0]==key]
prev=[r for p in sorted(Path('../bioF7L18F').glob('raw-*.csv')) for r in csv.reader(p.open())]
assert sorted(r for r in group('budget') if r[3] in '13')==sorted(r for r in prev if r[0]=='budget')
effects=group('effect')
old=sorted(r for r in prev if r[0]=='keep')
keep=[r for r in effects if r[4]=='1']
assert len(old)==64 and sorted([['keep',*r[1:4],r[5],r[8],r[6]] for r in keep if r[3] in '13'])==old
starts={(*r[1:4],r[5],r[8]):r for r in effects if r[4]=='0'}
for r in prev:
    if r[0]=='single' and r[4]!='0':
        a=starts[(*r[1:5],r[6])]
        assert a[10]==r[8] and a[11]==r[9] and abs(float(a[12])-float(r[10]))<1e-12
print('L18F matched 16 runs,64 commits,729 starts')
avg=st.mean
def show(*v):print(' '.join(str(round(x,7)) if isinstance(x,float) else str(x) for x in v))
def mean(a,i):return avg(float(r[i]) for r in a)
seeds=list(map(str,range(89030,89034)))
print('A policy seed RstartKept Rcommit Gcommit final% trials Wmin countsK,F massK,F')
for p in '13456':
    for s in seeds+['all']:
        match=lambda r:r[3]==p and s in (r[1],'all')
        k=list(filter(match,keep));b=list(filter(match,group('budget')));m=list(filter(match,group('mass')))
        a=[starts[(*r[1:4],r[5],r[8])] for r in k]
        show(p,s,mean(a,12),mean(k,12),mean(k,11),mean(b,9)*100/32,mean(b,10),min(int(r[6]) for r in b),*[mean(m,i) for i in range(4,8)])
print('A PG policy W final')
for b in group('budget'):
    assert len([k for k in keep if k[1:4]==b[1:4]])==int(b[6])
for pg in ['0.001','0.003']:
    for p in '13456':
        b=[r for r in group('budget') if r[2]==pg and r[3]==p]
        assert len(b)==4
        show(pg,p,mean(b,6),mean(b,9)*100/32)
paths={(*r[1:5],r[6],r[7]):r for r in group('path')}
assert len(paths)==512
ids=defaultdict(int)
res=[]
for k in keep:
    if k[3] not in '13':continue
    key=tuple(k[1:4]);ids[key]+=1
    a=starts[(*key,k[5],k[8])]
    v=[]
    for d in ['0','32','128','256']:
        i,j=[paths[(*key,str(ids[key]),d,bit)] for bit in '01']
        assert int(i[5])==int(j[5])==int(k[6])+int(d)
        assert len(i[10])==len(j[10])==1024
        v.append((float(j[8])-float(i[8]),int(i[9])-int(j[9]),sum(x!=y for x,y in zip(i[10],j[10]))))
    res.append([*key,k[5],k[8],a[10],k[10],*(x for t in v for x in t),v[3][0]-v[0][0]])
print('B silent seed n stillSilentCommit B0 B32 B128 B256 D countDiff0 countDiff256 correct0 correct256')
for bit in '10':
    for s in seeds+['all']:
        a=[r for r in res if r[5]==bit and s in (r[0],'all')]
        show(bit,s,len(a),sum(int(r[6]) for r in a),*[mean(a,i) for i in (7,10,13,16,19,9,18,8,17)])
print('C exclusions',group('exclude'))
ds=group('delay')
def I(r):return float(r[10])-float(r[11])-float(r[8])+float(r[9])
print('C seed n I0 I32 I128 delta changed')
for s in seeds+['all']:
    a=[[I(r) for r in ds if r[7]==d and s in (r[1],'all')] for d in ('0','32','128')]
    dif=[u-v for u,v in zip(a[2],a[0])]
    show(s,len(dif),*map(avg,a),avg(dif),sum(abs(x)>1e-9 for x in dif))
for d in ('0','32','128'):
    a=[r for r in ds if r[7]==d]
    show('delay joint lost plus minus',d,*[sum(int(r[i]) for r in a) for i in range(12,16)])
if len(sys.argv)>1:
    import textwrap
    Path('raw.zlib.b64').write_text('\n'.join(textwrap.wrap(base64.b64encode(zlib.compress(raw,9)).decode(),100))+'\n')
    with open('branches.csv','w') as f:csv.writer(f,lineterminator='\n').writerows(res)
print('Post hoc: silent n, meanD, medianD, positive, zero, negative')
silent=[r for r in res if r[5]=='1']
for name,a in [('all',silent),('K',[r for r in silent if r[2]=='1']),('S',[r for r in silent if r[2]=='3']),('no count change',[r for r in silent if r[9]==0]),('count change',[r for r in silent if r[9]>0])]:
    ds=[r[-1] for r in a]
    show(name,len(ds),avg(ds),st.median(ds),sum(v>0 for v in ds),sum(v==0 for v in ds),sum(v<0 for v in ds))
print('top two share',sum(sorted([r[-1] for r in silent])[-2:])/sum(r[-1] for r in silent))

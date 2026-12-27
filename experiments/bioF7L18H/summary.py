import base64,csv,zlib,statistics as st,sys
from collections import defaultdict
from pathlib import Path
prev=Path('../bioF7L18G')
old=list(csv.reader(zlib.decompress(base64.b64decode((prev/'raw.zlib.b64').read_bytes())).decode().splitlines()))
reference=[r for r in old if r[0] in ('budget','path') and r[3] in ('1','3')]
if len(sys.argv)>1:
    new=list(csv.reader(open(sys.argv[1])))
    assert sorted(reference)==sorted(r for r in new if r[0] in ('budget','path'))
    with open('cross.csv','w') as f:csv.writer(f,lineterminator='\n').writerows(r for r in new if r[0]=='cross')
raw=list(csv.reader(open('cross.csv')))
by={tuple(r[1:5]+r[6:8]):r for r in raw}
assert len(raw)==len(by)==512
for r in reference:
    if r[0]=='path':
        a=by[tuple(r[1:5]+r[6:8])]
        assert a[5]==r[5] and a[12]==r[8] and a[16]==r[9]
ids=defaultdict(int);eps=1e-12;events=[]
def terms(r):
    a,b,c,d=map(float,r[9:13])
    return (b-a+d-c)/2,(c-a+d-b)/2
for r in csv.reader((prev/'branches.csv').open()):
    k=tuple(r[:3]);ids[k]+=1
    key=(*k,str(ids[k]))
    t0=by[key+('0','0')]
    for idx,d in enumerate(['0','32','128','256']):
        x,y=[by[key+(d,b)] for b in '01']
        for a in (x,y):
            if d=='0' or t0[8]=='4':
                assert len(set(a[9:13]))==len(set(a[13:17]))==1 and int(a[17])==0 and float(a[18])==0
        read=float(y[9])-float(x[9])
        total=float(y[12])-float(x[12])
        I=total-read
        P,Q=[j-i for i,j in zip(terms(x),terms(y))]
        assert abs(I-P-Q)<eps and abs(total-float(r[7+3*idx]))<eps
        if d=='0' or t0[8]=='4': assert abs(I)<eps
        events.append(dict(seed=k[0],pg=k[1],policy=k[2],id=ids[k],q=r[4],silent=int(r[5]),same=int(r[9])==0,
           W0=int(t0[8]),d=int(d),initial=float(r[7]),Vread=read,Vtotal=total,readGain=read-float(r[7]),
           totalGain=total-float(r[7]),I=I,P=P,Q=Q,readCorrect=int(x[13])-int(y[13]),totalCorrect=int(x[16])-int(y[16]),
           Icorrect=int(x[16])-int(y[16])-int(x[13])+int(y[13]),wKeep=int(x[17]),wSkip=int(y[17])))
assert len(events)==256
if len(sys.argv)>1:
    with open('events.csv','w') as f:
        writer=csv.DictWriter(f,fieldnames=events[0],lineterminator='\n')
        writer.writeheader();writer.writerows(events)
assert list(csv.DictReader(open('events.csv')))==[{k:str(v) for k,v in r.items()} for r in events]
print('group n initial Vread Vtotal readGain totalGain I P Q medianI pos zero neg Icorrect')
def report(label,a):
    if not a:return
    vals=[r['I'] for r in a]
    print(label,len(a),*['%.8f'%st.mean(r[k] for r in a) for k in 'initial Vread Vtotal readGain totalGain I P Q'.split()],
          round(st.median(vals),8),sum(x>eps for x in vals),sum(abs(x)<=eps for x in vals),sum(x< -eps for x in vals),sum(r['Icorrect'] for r in a))
for d in (0,32,128,256):
    for g in (1,0):report(f'd{d}_silent{g}',[r for r in events if r['d']==d and r['silent']==g])
a=[r for r in events if r['d']==256 and r['silent']]
def top(r):return (r['seed'],r['policy'],r['q']) in [('89030','3','828'),('89031','3','3705')]
for name,test in [('all',lambda r:True),('trim',lambda r:not top(r)),('K',lambda r:r['policy']=='1'),('S',lambda r:r['policy']=='3'),('same',lambda r:r['same']),('different',lambda r:not r['same']),('Wleft',lambda r:r['W0']<4),('Wfull',lambda r:r['W0']==4)]:
    b=[r for r in a if test(r)]
    report(name,b)
    if name in ('all','trim','Wleft'):
        for seed in sorted(set(r['seed'] for r in b)):report(name+'_'+seed,[r for r in b if r['seed']==seed])
for r in sorted(a,key=lambda r:-r['totalGain']):
    report('_'.join([r['seed'],r['policy'],r['q']]),[r])

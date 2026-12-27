import base64,zlib,csv,math,sys,hashlib
from pathlib import Path
from collections import defaultdict
old=list(csv.reader(zlib.decompress(base64.b64decode(Path('../bioF7L18I/raw.zlib.b64').read_bytes())).decode().splitlines()))
h={(r['seed'],r['pg'],r['policy'],r['id']):r for r in csv.DictReader(open('../bioF7L18I/events.csv')) if r['d']=='256'}
orig=[r for r in old if r[0]=='budget' or (r[0]=='arm' and r[8]=='0')]
ref=[]; logs={};snaps={};arms={}
path=Path(sys.argv[1])
for r in csv.reader(path.open()):
    if r[0]=='budget':ref.append(r)
    elif r[0]=='arm':
        if r[8]=='0' and int(r[6]) in (0,32,128,256):ref.append(r)
        arms[(*r[1:5],r[7],r[8],int(r[6]))]=r
    else:
        k=(*r[1:7],int(r[7]))
        (logs if r[0]=='log' else snaps)[k]=r
assert sorted(ref)==sorted(orig) and len(logs)==65536 and len(arms)==len(snaps)
def norm(v):return math.sqrt(sum(x*x for x in v))
def diff(x,y):return [a-b for a,b in zip(x,y)]
def actions(l,c):return '|'.join(v for v in l[11].split('|') if v.startswith(c))
def write(name,rs):
    with open(name,'w') as f:
        w=csv.DictWriter(f,fieldnames=rs[0],lineterminator='\n');w.writeheader();w.writerows(rs)
events=[];points=[];seen=set()
for key in sorted(h):
 for skip in '01':
    k=(*key,skip)
    def pair(data,t):return [data[(*k,c,t)] for c in '01']
    start=int(pair(snaps,0)[0][8])
    trigger=int(pair(snaps,256)[0][9])
    pulse=trigger-start if trigger else 0
    assert 0<=pulse<=256
    dedup=(*key[:3],skip,trigger)
    unique=bool(trigger and dedup not in seen)
    seen.add(dedup)
    common=dict(seed=k[0],pg=k[1],policy=k[2],id=k[3],q=h[key]['q'],skip=skip,start=start,pulse=pulse,unique=int(unique))
    first={'p':0,'w':0,'feat':0};source={};proj=None;err=0.;prev=None;out=[];peak=0
    for t in range(257):
        if t:
            x,y=pair(logs,t)
            assert x[8:10]==y[8:10] and int(x[8])==start+t
            for c in first:
                u,v=(x[10],y[10]) if c=='feat' else (actions(x,c),actions(y,c))
                if not first[c] and u!=v:
                    assert pulse and t>pulse
                    first[c]=t;source[c]=[u,v]
            if proj is not None and not first['feat']:
                a=[int(j)/8 for j in x[10]]+[1.]
                eta=.05/max(1,sum(z*z for z in a)/8)
                tmp=[sum(a[j]*proj[8*j+i] for j in range(33)) for i in range(8)]
                proj=[z-eta*a[j//8]*tmp[j%8] for j,z in enumerate(proj)]
        if t not in (0,32,128,256,pulse):continue
        x,y=pair(snaps,t);ax,ay=pair(arms,t)
        assert x[9]==y[9] and int(x[9])==(trigger if t>=pulse else 0)
        delta=diff(list(map(float.fromhex,x[12:])),list(map(float.fromhex,y[12:])))
        n=norm(delta)
        if t==pulse and pulse:proj=delta;assert n>0
        if not pulse or t<pulse:assert n==0
        if proj is not None and not first['feat']:
            err=max(err,norm(diff(proj,delta)))
            assert err<1e-10
        if t==0:base=x[11]
        def changes(m):return sum(a=='1' and b=='0' for a,b in zip(base,m)),sum(a=='0' and b=='1' for a,b in zip(base,m))
        le,ge=changes(x[11]);lj,gj=changes(y[11])
        bitdiff=sum((a^b).bit_count() for a,b in zip(bytes.fromhex(x[10]),bytes.fromhex(y[10])))
        sym=sum(a!=b for a,b in zip(x[11],y[11]))
        assert sum(c=='1' for c in x[11])==int(ax[13]) and sum(c=='1' for c in y[11])==int(ay[13])
        out.append(bitdiff)
        points.append(dict(**common,t=t,norm=n,bits=bitdiff,sym=sym,lossE=ax[12],lossJ=ay[12],rightE=x[11],rightJ=y[11],outE=x[10],outJ=y[10],countDiff=sum(a!=b for a,b in zip(ax[14],ay[14]))))
        if t==pulse:n0=n
        peak=max(peak,n)
    events.append(dict(**common,**first,pE=source.get('p',['',''])[0],pJ=source.get('p',['',''])[1],wE=source.get('w',['',''])[0],wJ=source.get('w',['',''])[1],
       initial=n0,final=n,ratio=n/n0 if n0 else 0,peak=peak,err=err,bits=bitdiff,sym=sym,rejoin=int(max(out)>0 and out[-1]==0),oldLostE=le,oldLostJ=lj,newE=ge,newJ=gj,M=float(ay[12])-float(ax[12]),MI=h[key]['M']))
write('events.csv',events);write('points.csv',points)
Path('trace.sha256').write_text(hashlib.sha256(path.read_bytes()).hexdigest()+'  trace.csv\n')

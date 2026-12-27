"""Recompute all exact-scene scores from model predictions and raw target patterns."""
from pathlib import Path
import csv,sys,zlib,base64,textwrap
from collections import defaultdict
if len(sys.argv)>1:
    files=sorted(Path(sys.argv[1]).glob('*.csv'))
    assert len(files)==252,len(files)
    data=b''.join(p.read_bytes() for p in files)
    Path('raw.zlib.b64').write_text('\n'.join(textwrap.wrap(base64.b64encode(zlib.compress(data,9)).decode(),100))+'\n')
data=zlib.decompress(base64.b64decode(Path('raw.zlib.b64').read_bytes()))
rows=list(csv.reader(data.decode().splitlines()))
targets={};inputs={};cost={};ev={};dig=defaultdict(set)
for row in rows:
    tag,seed,arm,p,cap,mode,ph,t,*r=row
    key=(int(seed),arm,int(round(float(p)*1000)),int(cap),mode,int(ph),int(t))
    if tag=='stim':
        i=int(r[0]);targets[key[0],i]=int(r[2][::-1],2);inputs[key[0],i]=r[1]
    if tag=='cost':
        assert key not in cost
        w,hit,tries,rej,can,pending,one,two,digest=map(int,r)
        assert w+rej+can+pending==tries and one+two==int(t)
        if int(cap):assert w<=8
        if t=='4096':assert pending==0
        dig[key[0],mode=='mix',ph,t].add(digest)
        cost[key]=list(map(int,r))
    if tag=='eval':
        assert (*key,r[0]) not in ev
        ev[(*key,r[0])]=(int(r[1],16),float(r[2]),float(r[3]),r[4])
assert all(len(v)==1 for v in dig.values())
assert len(targets)==128
for s in range(89030,89034):
    print('stim',s,'unique',len(set(inputs[s,i] for i in range(32))),'overlap',set(inputs[s,i] for i in range(16))&set(inputs[s,i] for i in range(16,32)))
    for tag in ('shared','recombine'):
        seen=set(inputs[s,i] for i in range(16))
        print(tag,'already seen in A',sum(inputs[s,i][:8]+inputs[s,(i+16 if tag=='shared' else (i+4)%16)][8:] in seen for i in range(16)))
for key,(mask,la,lb,output) in ev.items():
    s,*_,tag=key
    pred=bytes.fromhex(output)
    assert len(pred)==(16 if tag in ('shared','recombine','conflict') else 32)
    m=0
    for i,v in enumerate(pred):
        target=targets[s,i if tag!='conflict' else i^1]
        if v==target:m|=1<<i
    assert m==mask,(key,mask,m)
    if tag=='conflict':assert not (m & ev[(*key[:-1],'reset')][0])
for key,c in cost.items():
    s,a,p,w,m,ph,t=key
    assert (*key,'reset') in ev
    if m=='AB' and ph==1 and t==0:assert ev[(*key,'reset')]==ev[s,a,p,w,m,0,4096,'reset']
    if c[1]>0:assert (*key[:-1],c[1],'reset') in ev
    if w and ph==0 and (c[1]<0 or t<=c[1]):
        other=(s,a,p,0,m,ph,t,'reset')
        if other in ev:assert ev[(*key,'reset')]==ev[other]
print('validated',len(cost),'training checkpoints',len(ev),'evaluation records')
for key,(mask,la,lb,out) in ev.items():
    s,a,p,w,m,ph,t,tag=key
    if tag=='conflict':assert out==ev[(*key[:-1],'reset')][3][:32]
    if a=='R' and tag in ('X0R1','X1R0'):
        assert ev[key]==ev[(s,a,p,w,m,int(tag=='X0R1'),4096,'reset')]
    if tag=='reset' and t==0 and (ph==0 or m=='B'):assert mask==0

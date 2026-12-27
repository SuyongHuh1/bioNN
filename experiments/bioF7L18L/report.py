import base64,zlib,csv,statistics as st
from pathlib import Path
import numpy as np
arms=['R','N','C','CN','F']
rows=list(csv.DictReader(open('seeds.csv')))
for r in rows:
    for k in r.keys()-{'arm'}:r[k]=float(r[k]) if r[k] else None
def pick(a):return [r for r in rows if r['arm']==a]
tr=np.frombuffer(zlib.decompress(base64.b64decode(Path('trace.b64').read_bytes())),dtype='<u2').reshape(4,4097,5)
m=np.array([[int(r[a],16) for a in arms] for r in csv.DictReader(open('masks.csv'))],dtype=np.uint32).reshape(4,2,257,5)
assert np.array_equal(tr[:,::16],m[:,1]&65535)
assert np.array_equal(m[:,0,-1],m[:,1,0])
for j in range(4):
 for i,a in enumerate(arms):
    x=tr[j,:,i];d=int(x[0]);r=pick(a)[j]
    assert r['seed']==89030+j and r['A0']==d.bit_count()*6.25
    assert r['retained']==100*(int(x[-1])&d).bit_count()/d.bit_count()
    assert abs(r['everLost']-(100-100*int(np.bitwise_and.reduce(x)).bit_count()/d.bit_count()))<1e-10
    assert r['first']==next((16*t for t,v in enumerate(m[j,1,:,i]) if (int(v)>>16).bit_count()>=6),None)
print('arm A0 A1 B retained everLost overlap writeRMS driftRMS stream0 streamA streamB reached joint')
for a in arms:
    g=pick(a)
    print(a,*[round(st.mean(r[k] for r in g),6) for k in 'A0 A1 B retained everLost overlap writeRMS driftRMS stream0 streamA streamB'.split()],sum(r['first']!=None for r in g),sum(min(r['A1'],r['B'])>=75 for r in g))
print('paired overlap↓ everLost↓ retained↑ A0≥-1 B≥-1 all')
for a,b in [('CN','N'),('C','R'),('N','R'),('F','CN')]:
    flags=[]
    for x,y in zip(pick(a),pick(b)):
        f=[x['overlap']<y['overlap'],x['everLost']<y['everLost'],x['retained']>y['retained'],x['A0']>=y['A0']-6.25,x['B']>=y['B']-6.25]
        flags.append(f+[all(f)])
    print(a,b,*np.sum(flags,axis=0))
with open('curves.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['arm','B_step','A','B'])
    for i,a in enumerate(arms):
        for t in range(257):
            v=m[:,1,t,i]
            w.writerow([a,16*t,np.bitwise_count(v&65535).mean()*6.25,np.bitwise_count(v>>16).mean()*6.25])

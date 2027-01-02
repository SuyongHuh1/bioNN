"""Post hoc. Cross-check normal responses and analyze reversed choices and controls."""
import numpy as np
import pandas as pd
import run
from pathlib import Path
import argparse, tempfile, subprocess as sp
here=run.here
parser=argparse.ArgumentParser()
parser.add_argument('folder',type=Path)
parser.add_argument('--headers',type=Path)
args=parser.parse_args()
folder=args.folder.resolve()
assert here.parents[4] not in (folder,*folder.parents)
with tempfile.TemporaryDirectory() as tmp:
    b=Path(tmp)
    run.build(b,args.headers)
    src=(b/'main.cpp').read_text().split('int main(')[0]
    (b/'probe.cpp').write_text(src+(here/'probe.cpp').read_text())
    sp.run(['g++','-std=c++17','-O3','-DDIM=48','-I',b,'-I',here,b/'probe.cpp','-o',b/'probe'],check=True)
    cuts=(here.parent/'forget/cuts.txt').read_bytes()
    r=sp.run([b/'probe','1834101','1834357'],input=cuts,capture_output=True,check=True)
    (folder/'probe.csv').write_bytes(b'seed,train,side,d,clear,f,revF,g,revG,Df,centerF,Dg,centerG,dz\n'+r.stdout)
a=pd.read_csv(folder/'probe.csv')
assert len(a)==256*68 and not a.duplicated(['seed','train','side','d']).any()
p=pd.read_csv(folder/'test-pair.csv')
u=pd.read_csv(folder/'test-time.csv')
v=a[a.train==0]
z=v.groupby(['seed','d'])[['f','revF','g','revG']].min()
z['joint']=z.f&z.g
z['reverse']=z.revF&z.revG
assert not (z.joint&z.reverse).any()
cols=['f','g','joint']
pd.testing.assert_frame_equal(z[cols],u[u.arm=='R'].set_index(['seed','d']).sort_index()[cols])
print('R trained at 0, both F assignments and both G directions, 256 seeds')
print('d normal reversed rest allDpositive allDnegative medianDf medianDg medianDz')
signs=v.assign(pos=(v.Df>0)&(v.Dg>0),neg=(v.Df<0)&(v.Dg<0)).groupby(['seed','d'])[['pos','neg']].min()
for d,m in v.groupby('d'):
    t=z.xs(d,level='d')
    pos,neg=signs.xs(d,level='d').sum()
    print(d,t.joint.sum(),t.reverse.sum(),256-t.joint.sum()-t.reverse.sum(),pos,neg,
          '%.8g %.8g %.8g'%(m.Df.median(),m.Dg.median(),m.dz.median()))
for d,m in a[a.train==a.d].groupby('d'):
    hit=m.groupby('seed').clear.sum()
    orig=p[(p.arm=='R')&(p.case=='d'+str(d))].set_index('seed').sort_index()
    assert hit.eq(0).eq(orig.zeroLearnFails).all()
    print('R cleared-write successes out of two, d',d,'counts for 0,1,2',*np.bincount(hit,minlength=3))
for arm,x in p.groupby('arm'):
    tails=x[x.case.str.startswith('tail')].groupby('seed')[['read','learn','joint','genF','genG']].min()
    print(arm,'both tails: read+learn, joint, held-out F+G, all three, nonfinite seeds',
          (tails.read&tails.learn).sum(),tails.joint.sum(),(tails.genF&tails.genG).sum(),
          (tails.joint&tails.genF&tails.genG).sum(),x[x.bad==1].seed.nunique())

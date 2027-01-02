"""Post-hoc, same seeds. Run after run.py test. Standard output is aggregate only."""
from pathlib import Path
import subprocess as sp, tempfile, sys
from hashlib import sha256
import pandas as pd
here=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve()
assert here.parent not in (root,*root.parents)
dest=root/'dose.csv'
def digest(p):return sha256(p.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory() as tmp:
    b=Path(tmp)
    sp.run([sys.executable,here.parent/'local/build.py',b],check=True)
    assert digest(b/'contacts_model.hpp')=='6a476646c81e5d9a72cef2c6d4bfcbf5cf372b6a4ad1849410a302ab3399841c'
    assert digest(b/'task.hpp')=='c1bb1132a1a613e10c5a94fd8800b69b98db74b85798cd42ae8f24859c495523'
    code=(here/'through.cpp').read_text()
    assert code.count('int main(')==1
    (b/'through_helpers.hpp').write_text(code.split('int main(')[0])
    sp.run(['g++','-O3','-DDIM=48','-std=c++17','-I',b,here/'dose.cpp','-o',b/'dose'],check=True)
    with (here.parent/'forget/cuts.txt').open() as cuts,dest.open('wb') as out:
        sp.run([b/'dose','1820101','1820357'],stdin=cuts,stdout=out,check=True)
d=pd.read_csv(dest)
print('dose.csv',len(d),digest(dest))
a=pd.read_csv(root/'test-pairs.csv').query("arm=='L'").set_index(['case','seed']).sort_index()
assert len(d)==4096 and len(set(d.seed))==256 and not d.duplicated(['seed','n','training']).any()
x=a.loc['d0']
for k,mode,key in [(1280,'paired','learn'),(6,'single','single')]:
    y=d[(d.n==k)&(d.training==mode)].set_index('seed').sort_index()
    assert y.both.equals(x[key])
z=d[(d.n==1280)&(d.training=='zero')].set_index('seed').sort_index()
assert (z.oneDirection+z.both==1-x.zeroLearnFails).all()
print('seed denominators 256, both, hit and hold require both assignments. oneDirection = exactly one assignment solves both histories')
table=d.groupby(['n','training'])[['both','hit','hold','oneDirection']].sum().to_string()
print('\n'.join(line.rstrip() for line in table.splitlines()))
print('one-sided formula, mean cross/self ratio, range across orientations, maximum eta*norm2, maximum margin error')
print(*(f'{c:.9g}' for c in [d.meanRatio.mean(),d.minRatio.min(),d.maxRatio.max(),d.maxFactor.max(),d.err.max()]))
A=a.loc['tailA'];B=a.loc['tailB']
print('both tails: F read, G normal, G swapped, joint, transfer F, transfer G, transfer both and joint')
print(*(int((A[k]*B[k]).sum()) for k in ['read','learn','swapLearn','joint','genF','genG']),
      int((A.joint*B.joint*A.genF*A.genG*B.genF*B.genG).sum()))
print('verified original normal 1280, single 6, cleared 1280 by seed')

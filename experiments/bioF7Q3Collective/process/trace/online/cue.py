"""Exploratory crossover: hold the original weights and vary just one cue at a time."""
from pathlib import Path
import pandas as pd
import sys
if 'build' in sys.argv:
    s=Path('run.cpp').read_text()
    a=s.index('   for(auto cfg:',s.index('}else if(stage==2)'))
    b=s.index('  }else{',a)
    s=s[:a]+'''   for(auto cfg:{Config("I"),joint()}){
    Circuit m(seed,6,48,'A',.020f,cfg);vector<Record> log(6);m.train(pool,0,6,log);
    for(warmL=6;warmL>=0;warmL--)for(int L=6;L>=0;L--)
      if(L==6||warmL==6||L==warmL)test(m,pool,6,L,log,2,warmL,20,true);
   }
'''+s[b:]
    s='int warmL;\n'+s.replace('for(int t=6-L;t<6;t++)z=advanceZ','for(int t=6-warmL;t<6;t++)z=advanceZ')
    if 'shift' in sys.argv:
        for pos in [0,2,5]:
            s=s.replace(f'read(pastPath(q,{pos}),L,oracle)',f'read(pastPath(q,{pos+1}),min(L+1,6),oracle)')
        Path('shift.cpp').write_text(s)
        sys.exit()
    Path('cue.cpp').write_text(s)
    sys.exit()
a=pd.read_csv('cue.csv')
ref=pd.read_csv('s2.csv').query("d==48")
diag=a.query("hard==L").copy()
diag['hard']=0
assert diag.reset_index(drop=True).equals(ref.reset_index(drop=True))
print(len(diag),'matched original rows')
print('profile, selector length, handoff length, relation %, end %')
a['rel']*=100
a['end']*=50
print(a.groupby(['profile','L','hard'])[['rel','end']].mean().round(3).to_string())
from itertools import permutations
from collections import defaultdict
qs=[(a,d,b,a,d,c) for a,b,c,d in permutations(range(4)) if b<c]
for L in range(7):
    allpos=defaultdict(set)
    for i,q in enumerate(qs):
        for j in range(6):allpos[(q*2)[j+6-L:j+6]].add(i)
    ambiguous=sum(len(allpos[(q*2)[j+6-L:j+6]])>1 for q in qs for j in [2,5])
    print('L',L,'ambiguous at 2/5 among all keys',ambiguous,'/24')


if 'shift' in sys.argv:
    y=pd.read_csv('shift.csv')
    assert len(y)==len(a) and a[['seed','i','profile','L','hard','changes']].equals(y[['seed','i','profile','L','hard','changes']])
    y['route25']=(y.b==y.id)&(y.c==y.id)&(y.unique==1)
    print('read with current symbol, handoff 1 or equal L, in %')
    print((100*y[(y.hard==y.L)|((y.hard==1)&(y.L==6))].groupby(['profile','L','hard'])[['route25','rel','walk']].mean()).round(3).to_string())

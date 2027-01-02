"""Audit old pre-change states and run the same-history negative control."""
from pathlib import Path
import csv, os, subprocess, sys
from collections import Counter
b = Path(sys.argv[1]).resolve()
out = b/'ge'
def read(x):
    with x.open() as f:
        return list(csv.DictReader(f))
# Compare the pre-change state to the preceding tag learner.
names = 'seed d mix env pre sep graph'.split()
def vals(row):
    return tuple(row[key] for key in names)
ref = sorted(vals(row) for row in read(b/'ref.csv') if row['gap']=='-1'
             and row['kind']=='tag' and row['noise']=='0' and row['env'] in ('grid','iid','both'))
log = sorted(tuple(x.split(',')) for x in (b/'check-dev').read_text().splitlines() if x.startswith('95'))
assert len(set(ref))==96 and log==ref
print('alignment versus native reset histories, 96 rows x (pre,sep,graph), differences 0')

# Only for this control, copy the S-centred history to the last two cells as
# well. Independently replay A/C and B/D. The evaluator still wants A != C.
s=Path('compare.cpp').read_text()
def change(old,new):
    global s
    assert s.count(old)==1
    s=s.replace(old,new)
change('banks,alt,ids);\n            extend(m,t,natural,f[1],ids,nArms,rows,banks,alt,ids);',
       'banks,alt,alt);')
change('if(i+1<min(s.firstP,s.firstE))sameState', '''sameState(state[a][0],state[a][2]);
            sameState(state[a][1],state[a][3]);
            if(i+1<min(s.firstP,s.firstE))sameState''')
change('if(i+1<min(s.firstP,s.firstE))assert(out', '''assert(out[0].y==out[2].y && out[1].y==out[3].y);
                if(i+1<min(s.firstP,s.firstE))assert(out''')
change('for(int d:{0,1})','for(int d:{0})')
change('for(auto mix:{audit::noBB,audit::noAA,audit::noBA,audit::noAB})','for(auto mix:{audit::noBB})')
change('for(auto c:ge::layers)ge::run','for(auto c:ge::layers)if(string(c.name)=="both")ge::run')
change('for(int j=0;j<11;j++){\n        cout','for(int j=4;j<5;j++){\n        cout')
(b/'clone.cpp').write_text(s)
build=(b/'build-ge.sh').read_text().splitlines()[-1]
assert 'compare.cpp' in build
build=build.replace('compare.cpp','-I. "$b/clone.cpp"').replace('q3compare','q3clone')
env=dict(os.environ,CPLUS_INCLUDE_PATH=str(Path('../irregular').resolve()))
subprocess.run(['sh','-ec',build,'audit',b],env=dict(env,b=str(b)),check=True)
fields=(out/'dev.csv').open().readline().strip()
subprocess.run([sys.executable,'../cochange/run.py',b,'q3clone','95101','256','6',fields,out/'clone.csv'],check=True)
rows=read(out/'clone.csv')
assert Counter(r['arm'] for r in rows)=={a:256 for a in 'native self late off givenN givenS'.split()}
for row in rows:
    assert row['point']=='h12' and row['n']=='12' and row['a']==row['c'] and row['b']==row['d0']
    assert row['pair']==row['ok']=='0'
print('same-history replay h12, 256 seeds x 6 arms x 12, P quartet and full successes 0 of 18432')

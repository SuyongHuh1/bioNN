from pathlib import Path
import tempfile,subprocess,csv,shutil,sys
p=Path('../bioF7S2')
def src(f):
    return p/(sys.argv[1]+f) if len(sys.argv)>1 else p/f
d={}
with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp)
    for f in ['analysis.py','arms.json']:shutil.copy(src(f),t/f)
    with (t/'cases.csv').open('w') as out:
        print('circuit,task,seed,part,correct,silent,burst',file=out)
        for name,g,k,seq in list(csv.reader(src('seeds.csv').open()))[1:]:
            n={'new':64,'path':60}[k]
            assert len(seq.split())==24
            for j,z in enumerate(seq.split(),450000):
                key=(name,g,str(j),k)
                assert key not in d and 0<=int(z)<=n
                d[key]=int(z)
                print(*key,'%.4f'%(int(z)/n),0,0,sep=',',file=out)
    assert len(d)==2832
    output=subprocess.check_output(['python3','analysis.py'],cwd=t,text=True)
    def verdict(s):return s.split('\n판정\n')[1].split('\n\n')[0].splitlines()
    a,b=verdict(output),verdict(src('summary.txt').read_text())
    print(len(d),'seed counts,',sum(x==y for x,y in zip(a,b)),'of 16 exact lines')
    print('\n'.join(a))
    assert len(a)==len(b)==16 and all(x.split('|')[0]==y.split('|')[0] for x,y in zip(a,b))
    print('verdict counts',sum(x.startswith('지지') for x in a),sum(x.startswith('미결') for x in a))
if len(sys.argv)>1:
    v=[]
    for name,g,i,k,z,_,_ in list(csv.reader((p/'cases.csv').open()))[1:]:
        if k in ('new','path'):v.append(round(float(z)*{'new':64,'path':60}[k])==d[name,g,i,k])
    print('partial exact',sum(v),len(v))

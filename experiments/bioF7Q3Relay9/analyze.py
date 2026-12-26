import csv,statistics as st
from pathlib import Path
data={}
arms=[]
for r in csv.DictReader(Path('raw.csv').open()):
    key=(r['seed'],r['arm'],r['task'],r['cont'])
    assert key not in data
    if r['arm'] not in arms:arms.append(r['arm'])
    d=data[key]={k:int(v) for k,v in list(r.items())[4:]}
    assert d['n']==sum(d[k] for k in 'hit wrong silent tie'.split())==sum(d[k] for k in 'correct_first wrong_first same silent'.split())
    d['residual']=d['wrong']-d['correct_first_wrong']-d['wrong_first_wrong'] # residual includes simultaneous
    assert 0<=d['residual']<=d['same']
assert len(data)==1632
matches=0
for a in csv.reader(Path('../bioF7Q3Relay8/raw.csv').open()):
    if a[1:3]==['E','T'] and a[3] in ('5','40'):
        d=data[a[0],'early' if a[3]=='5' else 'late',a[4],a[5]]
        assert list(d.values())[:5]==list(map(int,a[6:]))
        matches+=1
assert matches==192
print('Relay8 baseline matches',matches,'rows')
for c in '01':
    def vals(arm,t='W',k='hit'):
        rows=[data[str(i),arm,t,c] for i in range(486000,486016)]
        return [100*r[k]/r['n'] for r in rows]
    def diff(a,b,t='W',k='hit'):
        xs=[x-y for x,y in zip(vals(a,t,k),vals(b,t,k))]
        m=st.mean(xs);h=4.5*st.stdev(xs)/4
        return f'{m:+.2f} [{m-h:+.2f},{m+h:+.2f}]'
    print('continuous',c,'hit W H Q | W wrong silent tie correct_first wrong_first same both wrong_first_wrong correct_first_wrong simultaneous_wrong | W & H delta vs late in pp')
    for a in arms:
        metrics=[st.mean(vals(a,t)) for t in 'WHQ']+[st.mean(vals(a,'W',k)) for k in 'wrong silent tie correct_first wrong_first same both wrong_first_wrong correct_first_wrong residual'.split()]
        print(a,' '.join(f'{x:.2f}' for x in metrics),'|',diff(a,'late'),diff(a,'late','H'))
    for a,b in [('earlyCut','early'),('relearn','rest'),('relearn','early'),('relearn','naive'),('oldAll','early')]:
        print(a,b,'W H',diff(a,b),diff(a,b,'H'))
    for k in ('correct_first','wrong_first','both'):
        print(k,'W late-early',diff('late','early','W',k))

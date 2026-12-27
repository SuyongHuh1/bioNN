import csv,statistics as st
from pathlib import Path
def read(path):
    return list(csv.reader(open(path)))
def avg(xs):
    return round(st.mean(xs),6) if xs else None
seeds=list(map(str,range(89030,89034)))
data=sum([read(p) for p in sorted(Path('.').glob('raw-*.csv'))],[])
assert sorted(r for r in data if r[0]=='budget')==sorted(r for r in read('../bioF7L18E/budget.csv') if r[3] in ('1','3') and r[4]=='0')
print('L18E budget rows match')
singles={(*r[1:5],r[6]):r for r in data if r[0]=='single'}
kept={tuple(r[1:6]) for r in data if r[0]=='keep'}
assert len(kept)==64 and kept<=singles.keys()
for r in data:
    if r[0]=='budget':
        assert len([k for k in singles if k[:3]==tuple(r[1:4]) and k[3]!='0'])==int(r[10])
for status in ('start','keep'):
    print(status,'seed K/S n, silent, improved fraction, R, correct')
    for seed in seeds:
        for k in ('1','3'):
            a=[r for key,r in singles.items() if r[1]==seed and r[3]==k and r[4]!='0' and (status=='start' or key in kept)]
            print(seed,k,len(a),sum(int(r[8]) for r in a),avg([float(r[9])>0 for r in a]),avg([float(r[10]) for r in a]),sum(int(r[11]) for r in a))
pairs=[r for r in data if r[0]=='pair']
def keys(r):return [(*r[1:5],q) for q in r[7:9]]
def both(r):return all(singles[k][8]=='1' for k in keys(r))
def stats(a):
    return (len(a),sum(r[9]=='0' for r in a),sum(float(r[10])>0 for r in a),sum(int(r[13]) for r in a),avg([float(r[11]) for r in a]),sum(all(k in kept for k in keys(r)) for r in a))
print('pairs n,changed,improved,correct,R,both kept')
for g in 'ZAHT':
    a=[r for r in pairs if r[6]==g]
    if g=='Z':assert all(map(both,a))
    print(g,stats(a))
    for seed in seeds:print(seed,stats([r for r in a if r[1]==seed]))
    if g=='T':
        print('T both silent',stats([r for r in a if both(r)]))
        for k in '13':print('T',k,stats([r for r in a if r[3]==k]))
        print('T both kept',stats([r for r in a if all(k in kept for k in keys(r))]))
        print('T silent both kept',stats([r for r in a if both(r) and all(k in kept for k in keys(r))]))
    print('new answers neither alone correct',sum(r[13]=='1' and all(singles[k][11]=='0' for k in keys(r)) for r in a))
old={(r[1],r[3]):int(r[5])>0 for seed in seeds for r in read('../bioF7L18E/probe-'+seed+'.csv') if r[0]=='time' and r[2]=='0'}
lags={(r[1],r[2]):r for r in data if r[0]=='lag'}
assert old.keys()==lags.keys() and len(old)==1462
print('lag, detected, safe retained, missed')
for t in (1,2,4,34):
    blocked={k for k,r in lags.items() if (int(r[4]) if t==34 else int(r[3])<=t)}
    found=sum(old[k] for k in blocked)
    print(t,found,1359-len(blocked)+found,103-found)
extra=read('extra.csv')
extra.sort(key=lambda r:r[1:8])
pairs.sort(key=lambda r:r[1:5]+r[6:9])
assert len(extra)==len(pairs)
for e,r in zip(extra,pairs):
    assert e[1:8]==r[1:5]+r[6:9]
    if r[13]=='1':
        print('answer',e,'single correct',[singles[k][11] for k in keys(r)])
for g in 'ZAHT':
    a=[(r,e) for r,e in zip(pairs,extra) if r[6]==g]
    print(g,'count interaction',sum(e[8]!='0' for r,e in a),'linear only correct',sum(r[13]=='0' and e[9]=='1' for r,e in a))

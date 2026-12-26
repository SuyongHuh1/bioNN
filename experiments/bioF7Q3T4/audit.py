from collections import Counter,defaultdict
import csv,subprocess,sys,pathlib,statistics as st
from measure import jobs
rows=list(csv.DictReader(open('cases.csv')))
assert len(rows)==384
spec=list(jobs())
assert len(spec)==384
tables=Counter()
D=defaultdict(dict)
for r,(seed,a,table,step,offset,mix) in zip(rows,spec):
    assert (int(r['seed']),r['arm'],r['table'])==(seed,a,table)
    assert table.count('1')==8
    if a.endswith('P'):assert table=='0101101001011010'
    if a.endswith('X'):
        assert table!='0101101001011010'
        assert all(table[i*4:i*4+4].count('1')==table[i::4].count('1')==2 for i in range(4))
        assert all(int(table[i*4+j])==int(table[i*4])^int(table[j]) for i in range(4) for j in range(4))
    if a=='c37X':tables[table]+=1
    if not a.startswith('edge'):
        d=[((step*i+offset)%580)%19 for i in range(580)]
        assert len(set((step*i+offset)%580 for i in range(580)))==580
        assert st.mean(len(set(d[i:i+48])) for i in range(0,384,48))==float(r['palette'])
        assert int(r['used'])==580
    D[a][seed]=r
assert len(tables)==8 and set(tables.values())=={3}
for s in range(374000,374024):
    assert len({q[s]['links'] for q in D.values()})==1
    for a in ['edge','c1','c37']:
        assert len({D[a+g][s]['delivered'] for g in 'PXR'})==1
for a,q in D.items():
    c=Counter(''.join(r['normal'] for r in q.values()))
    assert sum(c.values())+80*sum(int(r['dead']) for r in q.values())==1920
    print(a,round(c['1']/19.2,3),c)
assert subprocess.check_output([sys.executable,'analysis.py'],text=True)==pathlib.Path('summary.md').read_text()

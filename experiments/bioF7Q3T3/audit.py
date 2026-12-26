import csv,collections,subprocess,sys,pathlib,statistics
r=list(csv.DictReader(open('cases.csv')))
assert len(r)==264 and len({(v['seed'],v['arm']) for v in r})==264
for v in r:
    assert 0<=float(v['delivered'])<=19
    if v['arm'] not in ('distance','edge'):
        assert float(v['delivered'])<=float(v['palette'])+.001
    if v['arm'].startswith('near'):
        assert int(v['exchanges'])<=int(v['before'])-int(v['after'])<=2*int(v['exchanges'])
for step,a in [(1,'cycle'),(37,'cycle37')]:
    p=[(i*step%580)%19 for i in range(580)]
    n=sum(len(set(p[i:i+48])) for i in range(0,384,48))/8
    assert {float(v['palette']) for v in r if v['arm']==a}=={n}
    print(a,n)
for a in dict.fromkeys(v['arm'] for v in r):
    rows=[v for v in r if v['arm']==a]
    c=collections.Counter(''.join(v['normal'] for v in rows))
    assert sum(c.values())+sum(int(v['dead'])*80 for v in rows)==1920
    print(a,c,round(c['1']/19.2,3))
assert subprocess.check_output([sys.executable,'analysis.py'],text=True)==pathlib.Path('summary.md').read_text()

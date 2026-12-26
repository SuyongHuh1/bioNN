import csv,collections,subprocess,sys,pathlib,statistics
r=list(csv.DictReader(open('cases.csv')))
assert len(r)==192 and len({(v['seed'],v['arm']) for v in r})==192
for v in r:
    assert v['dead']=='0' and len(v['normal'])==80
    assert int(v['used'])==580*{'edge':19,'s1':1,'b1':1,'redraw':1,'s2':2,'b2':2,'s4':4,'b4':4}[v['arm']]
    assert float(v['delivered'])<=float(v['palette'])+.001 or v['arm']=='edge'
for a in ['edge','s1','redraw','b1','s2','b2','s4','b4']:
    rows=[v for v in r if v['arm']==a]
    c=collections.Counter(''.join(v['normal'] for v in rows))
    assert sum(c.values())==1920
    print(a,c,round(c['1']/19.2,3))
    if a=='b1':
        print('75 미달',[(v['seed'],v['normal'].count('1'),v['normal'].count('s')) for v in rows if v['normal'].count('1')<60])
        print('비트',580*5,statistics.mean(int(v['links'])*5 for v in rows))
assert subprocess.check_output([sys.executable,'analysis.py'],text=True)==pathlib.Path('summary.md').read_text()

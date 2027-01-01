from pathlib import Path
import csv
ref=[r for r in csv.reader(open('raw.csv')) if r[2]=='R']
assert len(ref)==300 and ref==[r for r in csv.reader(open('audit.csv')) if r[2]=='R']
print('300 R rows identical')
for tag,start in [('audit',32201),('check',32301)]:
 print(tag)
 code=Path('stats.py').read_text().replace("sys.argv[1] if len(sys.argv)>1 else 'raw.csv'",repr(tag+'.csv')).replace('range(32201,32301)',f'range({start},{start+100})').replace("('R','L')","('R','D')")
 exec(code)
 for o in '012':
    x=[list(map(int,r[3:])) for r in csv.reader(open(tag+'.csv')) if r[1]==o and r[2]=='R']
    assert len(x)==100
    print(o,'both B,C select dominant path block',sum(b==c==int(p>688) for n,p,*_,b,c in x))

import base64,csv,statistics as st,sys,zlib,textwrap
from pathlib import Path
eps=1e-12
def unpack(p):return zlib.decompress(base64.b64decode(Path(p).read_bytes()))
def parse(raw):return list(csv.reader(raw.decode().splitlines()))
old=parse(unpack('../bioF7L18G/raw.zlib.b64'))
raw=Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else unpack('raw.zlib.b64')
data=parse(raw)
assert sorted(r for r in old if r[0]=='budget' and r[3] in ('1','3'))==sorted(r for r in data if r[0]=='budget')
arms={tuple(r[1:5]+r[6:9]):r for r in data if r[0]=='arm'}
assert len(arms)==1024 and len(data)==1040
for r in old:
    if r[0]=='path':
        x=arms[tuple(r[1:5]+r[6:8]+['0'])]
        assert x[1:8]+x[12:]==r[1:]
shadow={tuple(r[1:5]+r[6:8]):float(r[8]) for r in csv.reader(open('../bioF7L18H/shadow.csv'))}
events=[]
for h in csv.DictReader(open('../bioF7L18H/events.csv')):
    key=tuple(h[k] for k in ('seed','pg','policy','id','d'))
    a,b,c,d=[arms[key+(removed,clean)] for clean in '01' for removed in '01']
    if h['d']=='0' or h['W0']=='4':
        assert a[9:]==c[9:] and b[9:]==d[9:]
    ve=float(b[12])-float(a[12]);vc=float(d[12])-float(c[12])
    assert abs(ve-float(h['Vtotal']))<eps
    t=ve-shadow[key+('1',)]+shadow[key+('0',)]
    event={k:h[k] for k in ('seed','pg','policy','id','q','silent','same','W0','d')}
    event.update(VE=ve,VC=vc,delta=ve-vc,M=float(c[12])-float(a[12]),T=t,feedback=ve-vc-t,
                 correctM=int(a[13])-int(c[13]),correctDelta=int(a[13])-int(b[13])-int(c[13])+int(d[13]),
                 Wdiff=int(a[9])-int(c[9]),triesDiff=int(a[10])-int(c[10]),secondDiff=int(a[11])-int(c[11]),
                 changed=sum(x!=y for x,y in zip(a[14],c[14])))
    events.append(event)
assert len(events)==256
if len(sys.argv)>1:
    Path('raw.zlib.b64').write_text('\n'.join(textwrap.wrap(base64.b64encode(zlib.compress(raw,9)).decode(),100))+'\n')
    with open('events.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=events[0],lineterminator='\n');w.writeheader();w.writerows(events)
assert list(csv.DictReader(open('events.csv')))==[{k:str(v) for k,v in r.items()} for r in events]
print('group n VE VC delta M T feedback medianDelta +/0/-delta +/0/-M correctM correctDelta Wdiff_cases changed_cases trialsDiff secondDiff')
def report(label,rs):
    def count(k):
        return '/'.join(map(str,[sum(r[k]>eps for r in rs),sum(abs(r[k])<=eps for r in rs),sum(r[k]<-eps for r in rs)]))
    print(label,len(rs),*['%.8f'%st.mean(r[k] for r in rs) for k in ('VE','VC','delta','M','T','feedback')],
          round(st.median(r['delta'] for r in rs),8),count('delta'),count('M'),
          sum(r['correctM'] for r in rs),sum(r['correctDelta'] for r in rs),
          sum(r['Wdiff']!=0 for r in rs),sum(r['changed']!=0 for r in rs),sum(r['triesDiff'] for r in rs),sum(r['secondDiff'] for r in rs))
for t in ('0','32','128','256'):
    for g in '10':report('t'+t+'_silent'+g,[r for r in events if r['d']==t and r['silent']==g])
a=[r for r in events if r['silent']=='1' and r['d']=='256']
assert len(a)==22
for label,rs in [('all',a),('trim',[r for r in a if r['q'] not in ('828','3705')]),('remaining',[r for r in a if r['W0']!='4'])]:
    report(label,rs)
    for s in sorted(set(r['seed'] for r in rs)):report(label+s,[r for r in rs if r['seed']==s])
for k in ['policy','same','pg']:
    for val in sorted(set(r[k] for r in a)):report(k+val,[r for r in a if r[k]==val])
for r in a:report('q'+r['q'],[r])

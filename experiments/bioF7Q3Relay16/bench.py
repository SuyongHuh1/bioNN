from memory import Memory
import csv,random,statistics as st,tempfile,sys,subprocess,json
from pathlib import Path
rows=list(csv.reader(Path('dual.csv').read_text().splitlines()))
def answer(events):return [(t,j,x) for j,(t,x) in enumerate(events,1)]
def rate(m,items,**kw):
    return sum(m.recall(a,g,**kw)==answer(e) for a,g,e in items)/len(items)
def write(m,items):
    for row in items:m.learn(*row)
out=[]
for seed in range(493000,493016):
    cases=[(a,g,[(int(b),x),(int(b)+9,y)]) for i,t,mode,a,g,b,x,y,*_ in rows if int(i)==seed and t=='one']
    assert len(cases)==8
    m=Memory();write(m,cases)
    assert all(m.recall(a,None)==m.recall(None,g)==m.recall(a,g,blocked={1})==[] for a,g,e in cases)
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'x';m.save(p);m=Memory.load(p)
    one=rate(m,cases)
    for _ in range(39):write(m,cases)
    split=Memory()
    old,new=cases[::2],cases[1::2]
    for _ in range(40):write(split,old)
    for _ in range(40):write(split,new)
    out.append([one,rate(m,cases),rate(split,old),rate(split,new),rate(m,cases,offset=1)])
print('one mix old new g+1',*[st.mean(x) for x in zip(*out)])
assert all(x==[1,1,1,1,0] for x in out)
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'demo.json'
    def cli(*args):return json.loads(subprocess.check_output([sys.executable,'memory.py',args[0],str(p),*args[1:]],text=True))
    cli('write','A','short','7:B','16:Y')
    cli('write','A','long','21:B','30:Y')
    for g,t in [('short',7),('long',21)]:
        assert cli('read','A',g)==[[t,1,'B'],[t+9,2,'Y']]
    print('separate CLI processes: pass')
# Scaling with disjoint outputs, then random sharing in a fixed pool
for n in [4,16,64,256]:
    items=[(str(i),str(g),[(t,str(i)),(t+9,str(i))]) for i in range(n) for g in range(2) for t in [7+14*((i%2)^g)]]
    m=Memory();write(m,items)
    values=[]
    for seed in range(16):
        rand=random.Random(seed)
        items2=[]
        for i in range(n):
            b=str(rand.randrange(16));phase=rand.randrange(2)
            for g in range(2):
                t=7+14*(g^phase)
                items2.append((str(i),str(g),[(t,b),(t+9,b)]))
        z=Memory();write(z,items2);values.append(rate(z,items2))
    print('sequences',n*2,'unique',rate(m,items),'edges',sum(map(len,m.edges.values())),'shared16',round(st.mean(values),5))
m=Memory();m.learn('A','g',[(7,'B'),(16,'Y')])
m.learn('C','g',[(7,'B'),(16,'Z')])
print('shared suffix conflict',m.recall('A','g'))
assert len(m.recall('A','g'))==3
try:m.learn('new','g',[(2,'x'),(30,'z')])
except ValueError:assert not m.recall('new','g')
else:raise AssertionError
# Post hoc one-tick local trace, never used in the original exact test.
for hold in [0,1]:
    for offset in [0,1,2]:
        score=[]
        for seed in range(493000,493016):
            cases=[(a,g,[(int(b),x),(int(b)+9,y)]) for i,t,mode,a,g,b,x,y,*_ in rows if int(i)==seed and t=='one']
            m=Memory();write(m,cases)
            for a,g,events in cases:
                observed=m.recall(a,g,hold=hold,offset=offset)
                expected=answer([(t+offset,s) for t,s in events])
                score.append((observed==expected,observed==answer(events)))
        print('hold',hold,'offset',offset,'relative to last cue / first cue',*[st.mean(col) for col in zip(*score)])
# Sweep inter-event delays independently of the first benchmark.
m=Memory()
train=[(str(i),str(g),[(7+14*((i%2)^g),str(i)),(16+14*((i%2)^g),str(i))]) for i in range(4) for g in (0,1)]
write(m,train)
for offset in (7,14,21):
    print('alias offset',offset,'nonempty',sum(bool(m.recall(a,g,offset=offset)) for a,g,_ in train))

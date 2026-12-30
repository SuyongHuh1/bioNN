import sys; sys.argv=['q','x','0','1']
exec(open('audit.py').read().split("if __name__=='__main__':\n    S=")[0])
from collections import defaultdict
for w,W in {'무리4':{},'무리32':dict(K=32)}.items():
    x=world1(1400000,**W); V=defaultdict(set); [V[g,d].add((b,y)) for a,g,E_ in x['ep'] for d,b,y in E_]; R=defaultdict(set); [R[g,d].add((b,y)) for (a,g),e in x["T"].items() for d,b,y in e]
    print(w,'단서',x['A'],'맥락',x['G'],'겪은 칸',len(x['met']),'경험',len(x['ep']),'줄마다 본 값 평균',st.mean(len(v) for v in V.values()),"합",sum(len(v) for v in V.values()),"참 값만",sum(len(v) for v in R.values()))

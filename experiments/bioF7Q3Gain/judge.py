"""python3 judge.py gain.json : 사전등록한 차이와 시드를 다시 뽑은 95% 구간"""
import sys, json, numpy as np
D = json.load(open(sys.argv[1])); MADE = ['기본','사물 384','상황 32','성김']; REAL = ['버섯','콩 병해','손글씨 숫자','동물원']; rng = np.random.default_rng(0)
def per(w, n, q):      # 시드마다 (맞은 수, 물음 수)
    t = D[w][n]; ok,s,c = np.array(t['ok']),np.array(t['w']),np.array(t['c'],object); k = np.ones(len(ok),bool) if q is None else c == q; u = np.unique(s); return np.array([[ok[k&(s == i)].sum(),(k&(s == i)).sum()] for i in u])
def diff(ws, a, b, q=None, B=4000):
    P = [(per(w,a,q),per(w,b,q)) for w in ws]; f = lambda I: np.mean([100*(x[i,0].sum()/x[i,1].sum()-y[i,0].sum()/y[i,1].sum()) for (x,y),i in zip(P,I)]); z = [f([rng.integers(0,len(x),len(x)) for x,_ in P]) for _ in range(B)]
    return f([np.arange(len(x)) for x,_ in P]),*np.percentile(z,[2.5,97.5])
def mean(ws, n, q=None): return np.mean([100*np.divide(*per(w,n,q).sum(0)) for w in ws])
N = list(D['기본'])
for q in (None,'겪음','안 겪음','예외','소식, 들음','소식, 못 들음'):
    ws = MADE if q == '예외' else MADE+REAL; print('##',q or '전체'); [print('  ',w,' | '.join(f"{n} {mean([w],n,q):.1f}" for n in N)) for w in ws]; print('   평균',' | '.join(f"{n} {mean(ws,n,q):.1f}" for n in N))
U,M_ = '안 겪음','소식, 못 들음'; A = MADE+REAL
for t,ws,a,b,q in (('1 만든 넷',MADE,'제 경험 모두','기억 없음',U),('1 참고: 실제 넷',REAL,'제 경험 모두','기억 없음',U),('2',A,'Q3 증거','기억 없음',U),('3 성김',['성김'],'Q3 증거','기억 없음',U),('4',A,'Q3 증거','Q3 답 하나',None),('5 앞',A,'그 칸만','기억 없음',M_),('5 뒤',A,'Q3 증거','기억 없음',M_),('6',A,'Q3 증거','검색 스물',None)): print(f"예측 {t}: {a} − {b} ({q or '전체'}) = {'%+.1f [%+.1f, %+.1f]' % diff(ws,a,b,q)}")

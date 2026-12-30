"""이론의 예측 넷을 지금 회로로 확인한다. python3 gain.py 세계 첫시드 배움 시험 [결과.json]
같은 AI와 판독기(Q3-Work의 것)에 기억만 바꿔 끼운다."""
import sys, os, json; from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'bioF7Q3Work'))
from world import *; from concurrent.futures import ProcessPoolExecutor
WORLD = {'기본':{},'사물 384':{'A':384},'상황 32':{'G':32},'성김':{'A':384,'K':48},'버섯':{'name':'mushroom'},'콩 병해':{'name':'soybean'},'손글씨 숫자':{'name':'optdigits'},'동물원':{'name':'zoo'}}
NAMES = ['기억 없음','그 칸만','제 경험 모두','검색 스물','Q3 답 하나','Q3 증거']
def own(W):      # 그 칸의 기록에 더해, 제가 다른 상황에서 낸 답을 모두 센다. 남의 기록은 보지 않는다
    h = defaultdict(dict); [h[a].__setitem__(g,v) for a,g,v in W['e1']+W['e2']]; M = np.zeros((len(W['Q']),V,6)); M[:,:,:3] = exact(W)
    for i,(a,g,_) in enumerate(W['Q']):
        z = Counter(v for q,v in h[a].items() if q != g); n = sum(z.values())
        for v in range(V): M[i,v,3] = z[v]; M[i,v,4] = z[v]/n if n else 0; M[i,v,5] = n > 0 and z[v] == max(z.values())
    return M
def one_life(j):
    s,wk = j; W = real(s,**wk) if 'name' in wk else world(s,**wk); m = live(W,fair=1,rest=20); Vo = [voices(m,a,g) for a,g,_ in W['Q']]
    return dict(y=W['y'],c=W['c'],S=senses(W),W=dict(s=s),**dict(zip(NAMES,(none(W),exact(W),own(W),near(W,20),answer(W,m),dated(W,m,Vo)))))
def run(name, lo, a, b):
    with ProcessPoolExecutor(os.cpu_count()) as ex: R = list(ex.map(one_life,[(lo+i,WORLD[name]) for i in range(a+b)]))
    print('==',name,flush=True); T = table(R,a,names=NAMES); return {n:{k:(v.tolist() if v.dtype.kind in 'OUS' else v.astype(float).tolist()) for k,v in t.items()} for n,t in T.items()}
if __name__ == '__main__':
    w,lo,a,b = sys.argv[1],*map(int,sys.argv[2:5]); D = {n:run(n,lo,a,b) for n in (WORLD if w == '모두' else w.split(','))}
    if len(sys.argv) > 5: json.dump(D,open(sys.argv[5],'w'),ensure_ascii=False)

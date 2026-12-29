
import pickle, numpy as np
r=np.random.default_rng(0)
def d(fs,a,b):
    o=[]
    for f in fs:
        T=pickle.load(open(f+'.pkl','rb')); W=np.unique(T['기억 없음']['w']); m=lambda n: np.array([T[n]['ok'][T[n]['w']==w].mean() for w in W]); o.append(100*(m(a)-m(b)))
    q=np.percentile(np.mean([x[r.integers(0,len(x),(4000,len(x)))].mean(1) for x in o],0),[2.5,97.5]); return f"{np.mean([x.mean() for x in o]):+.1f} [{q[0]:+.1f}, {q[1]:+.1f}]"
R=('mushroom','soybean','optdigits','zoo')
for fs in (R,('a96',),('a384',),('a1536',),('a4096',),('k48',)):
    for b in ('검색, 모두와 견줌','검색, 이웃 목록 (40)','검색, 무리 지어 둠','검색, 무리 세 곳'): print('실제 자료 넷' if fs is R else fs[0],'| 기준 회로 −',b,d(fs,'기준 흔적의 때까지',b))

"""논문을 위해 Q3-Join을 옛 Q3의 시험대 셋에 올린다: 맥락 메모리의 세 조건(Q3-Three), 작은 신경망(Q3-Pulse), 굳힌 언어 모델의 저장된 점수(Q3-Pulse의 lm.pkl).
python3 ai.py cond 첫시드 짜임수 되풀이 | use 첫시드 배움 시험 | net 첫시드 배움 시험 | lm"""
import sys, os, pickle; from pathlib import Path; A_=Path(__file__).resolve().parent; ARG=sys.argv[1:]; sys.path[:0]=[str(A_.parent/'bioF7Q3Three')]
import three as th; from three import *; sys.path[:0]=[str(A_.parent/'bioF7Q3Join')]
import join as jn; import ctypes as C, lm
jn.LJ.tell.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_void_p]; J2=dict(jn.TAIL,own=2,readb=1,gate=.2,D=32); KAP=2.; DV={'':'FeFET (HZO)',', AlOx':'AlOx/HfO2',', EpiRAM':'EpiRAM (SiGe)'}
DV={k:next(d for d in jn.DEV if d.split(' ')[0].split('/')[0]==v.split(' ')[0].split('/')[0]) for k,v in DV.items()}
def grown(W,s,dev,**k): m=jn.Join(W['A'],W['G'],s+1,dev,**{**J2,**k}).live(W['e1'],8).live([],20); return m.live(W['e2'],2).live([],4) if len(W['e2']) else m
def told(W,m): o=np.zeros(8,np.float32); T=np.zeros((len(W['Q']),V,2)); [(jn.LJ.tell(m.p,int(a),int(g),o.ctypes.data),T.__setitem__(i,o.reshape(2,4).T)) for i,(a,g,*_) in enumerate(W['Q'])]; return T
def ev(W,s,dev,kap=None): T=told(W,grown(W,s,dev)); return T[:,:,0]+(KAP if kap is None else kap)*T[:,:,1]      # 답마다 값 하나: 세포의 전압 + 직접 접점의 전류
NEW={'Q3-Join'+k:(lambda W,s,d=d: ev(W,s,d)) for k,d in DV.items()}; OLD=('그 칸의 표','경험이 닮은 단서 검색','Q3 회로')
def setup(keep): th.MEM=dict({k:MEM[k] for k in keep},**NEW); th.LUCK=LUCK+tuple(NEW)
def life4(j):
    s,wk,_=j; W=real(s,**wk) if 'name' in wk else world(s,**wk); m=live(W,fair=1,rest=20); r=dict(y=W['y'],c=np.array(W['c']).astype(str),S=senses(W)); r['기억 없음']=none(W); r['그 칸만']=exact(W); r['Q3 펄스']=pulses(W,m); n=near(W,20); r['검색, 로그 하나']=np.log(n@LOGW+1)[:,:,None]
    for k,d in DV.items(): T=told(W,grown(W,s,d)); r['Q3-Join'+k]=(T[:,:,0]+KAP*T[:,:,1])[:,:,None]
    return r
def net(lo,a,b):
    with ProcessPoolExecutor(os.cpu_count()) as ex: R={w:list(ex.map(life4,[(lo+i,WORLD[w],0) for i in range(a+b)])) for w in WORLD}
    N=['기억 없음','그 칸만','Q3 펄스','검색, 로그 하나',*NEW]; O=judge(R,N,cut=a); h=' / 더하기'
    for k in NEW:
        for q,t in (('기억 없음',None),('기억 없음','안 겪음'),('기억 없음','소식, 못 들음'),('Q3 펄스',None),('Q3 펄스','안 겪음'),('검색, 로그 하나',None)): diff(*O,k+h,q+h,t)
    diff(*O,'그 칸만'+h,'기억 없음'+h,'소식, 못 들음')
def again(s):
    W=world(s,**WORLD['사물 384']); J=lm.pick(W,32); W2=dict(W,Q=[W['Q'][i] for i in J]); return W['y'][J],{k:(lambda T:(T[:,:,0]+KAP*T[:,:,1])[:,:,None])(told(W2,grown(W,s,d))) for k,d in DV.items()}
def lmrun():
    P=pickle.load(open(A_.parent/'bioF7Q3Pulse/lm.pkl','rb')); D=P['D']
    with ProcessPoolExecutor(os.cpu_count()) as ex: R=list(ex.map(again,range(1340000,1340000+len(D))))
    for d,(y,M) in zip(D,R): assert (d['y']==y).all(),'다른 물음'; d['M'].update({'Q3-Join'+k:v for k,v in M.items()})
    a=P['cut']; A,B=D[:a],D[a:]; Y=lambda D: np.concatenate([d['y'] for d in D]); c=np.concatenate([d['c'] for d in B]); i=np.repeat(np.arange(len(B)),[len(d['y']) for d in B]); w=np.zeros(len(i),int); OK={}
    X=lambda D,n: (lambda Z,M: (Z[:,:,0],np.concatenate([Z[:,:,1:],M],2)))(np.concatenate([np.concatenate([d['none'][0][:,:,None],np.broadcast_to(np.eye(V),(len(d['y']),V,V))],2) for d in D]),np.concatenate([d['M'][n] for d in D]) if n else np.zeros((sum(len(d['y']) for d in D),V,1)))
    for n in (None,'펄스','표','검색, 로그 하나',*NEW): L,M=X(A,n); u=plus(L,M,Y(A),1e-2); L,M=X(B,n); ok=OK[n or '언어 모델만']=((np.concatenate([L[:,:,None],M],2)@u).argmax(1)==Y(B)).astype(float); print(f"{n or '언어 모델만':14s} {100*ok.mean():.1f} | "+' '.join(f"{k} {100*ok[c==k].mean():.1f}" for k in KIND),flush=True)
    O=(OK,c,w,i)
    for k in NEW: [diff(*O,k,q,t) for q,t in (('언어 모델만',None),('언어 모델만','안 겪음'),('언어 모델만','소식, 못 들음'),('펄스',None),('검색, 로그 하나',None))]
def kap_(j): s,w=j; wk=WORLD[w]; W=real(s,**wk) if 'name' in wk else world(s,**wk); return W['y'],senses(W),told(W,grown(W,s,DV['']))
if __name__=='__main__':
    q=ARG[0]; z=list(map(int,ARG[1:]))
    if q=='cond': setup(OLD); cond(*z)
    elif q=='use': setup(OLD); use(*z)
    elif q=='net': net(*z)
    elif q=='lm': lmrun()
    elif q=='kap':      # 개발 시드에서 직접 접점의 크기를 정한다
        with ProcessPoolExecutor(os.cpu_count()) as ex: R=list(ex.map(kap_,[(200+i,w) for w in WORLD for i in range(6)]))
        ya=np.random.default_rng(5).integers(0,V,6000); ai=MLPClassifier((48,),max_iter=60,random_state=0).fit(senses(dict(s=10**7,y=ya)),ya); L=np.concatenate([np.log(ai.predict_proba(r[1])+1e-6) for r in R]); y=np.concatenate([r[0] for r in R]); T=np.concatenate([r[2] for r in R]); u=plus(L,T,y); print('무게: AI, 세포, 접점',u,'비',u[2]/u[1])
        for k in (1,2,4,6,8): M=(T[:,:,0]+k*T[:,:,1])[:,:,None]; u=plus(L,M,y); print(k,100*((np.concatenate([L[:,:,None],M],2)@u).argmax(1)==y).mean())

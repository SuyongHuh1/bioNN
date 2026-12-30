"""굳힌 언어 모델에 펄스를 잇는다. python3 lm_pulse.py 모델.gguf 첫시드 배움 시험 물음수 결과.pkl. 언어 모델은 기억을 글로 읽지 않는다"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent)); from pulse import *; import lm, time
def remember(s): W = world(s,**WORLD['사물 384']); m = live(W,fair=1,rest=20); Vo = [voices(m,a,g) for a,g,_ in W['Q']]; n = near(W,20); return W,{'표':dated(W,m,Vo),'답 하나':answer(W,m),'검색 스물':n,'검색, 로그 하나':np.log(n@LOGW+1)[:,:,None],'펄스':pulses(W,m),'펄스, 잡음':pulses(W,m,**SETS['펄스, 잡음'])}
def tell(P):
    D,a = P['D'],P['cut']; A,B = D[:a],D[a:]; y = lambda D: np.concatenate([d['y'] for d in D]); c = np.concatenate([d['c'] for d in B]); i = np.repeat(np.arange(len(B)),[len(d['y']) for d in B]); w = np.zeros(len(i),int); OK = {}
    X = lambda D,n: (lambda Z,M: (Z[:,:,0],np.concatenate([Z[:,:,1:],M],2)))(np.concatenate([np.concatenate([d['none'][0][:,:,None],np.broadcast_to(np.eye(V),(len(d['y']),V,V))],2) for d in D]),np.concatenate([d['M'][n] for d in D]) if n else np.zeros((sum(len(d['y']) for d in D),V,1)))
    for n in (None,*D[0]['M']):
        L,M = X(A,n); u = plus(L,M,y(A),1e-2); L,M = X(B,n); ok = OK[n or '언어 모델만'] = ((np.concatenate([L[:,:,None],M],2)@u).argmax(1) == y(B)).astype(float); print(f"{n or '언어 모델만':14s} {100*ok.mean():.1f} | "+' '.join(f"{k} {100*ok[c==k].mean():.1f}" for k in KIND))
    O = (OK,c,w,i); diff(*O,'펄스','언어 모델만'); diff(*O,'펄스','언어 모델만','안 겪음'); diff(*O,'펄스','표'); diff(*O,'펄스','답 하나'); diff(*O,'펄스','검색, 로그 하나'); diff(*O,'펄스','검색 스물'); diff(*O,'펄스','언어 모델만','소식, 못 들음')
if __name__ == '__main__':
    path,lo,a,b,n,out = sys.argv[1],*map(int,sys.argv[2:6]),sys.argv[6]
    with ProcessPoolExecutor(os.cpu_count()) as ex: R = list(ex.map(remember,range(lo,lo+a+b)))
    q = lm.LM(path); D = []
    for i,(W,M) in enumerate(R): J = lm.pick(W,n); D.append(dict(y=W['y'][J],c=np.array(W['c'])[J].astype(str),M={k:v[J] for k,v in M.items()},none=lm.ask(q,W,'none',J))); print(i+1,end=' ',file=sys.stderr,flush=True); pickle.dump(dict(cut=a,D=D),open(out,'wb'))
    print(); tell(dict(cut=a,D=D))

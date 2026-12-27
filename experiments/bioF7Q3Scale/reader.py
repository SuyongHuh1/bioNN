"""Q3-Out again, only the core swapped: does gathering close the gap to the indexed table?"""
import sys
from pathlib import Path
from fast import Gather, Fast, audit
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'bioF7Q3Out'))
import out
from out import *
def job(j):
    seed,frac,n = j; truth, seen, kind, times, r = world(seed,frac); nets = dict(core=Core2((7,21),(n,n),0,seed,32), gather=Gather((7,21),(n,n),0,seed,32), table=Table2((7,21),(n,n),0,seed))
    live(list(nets.values()),truth,times,r,n); D = {k:[] for k in nets}; D['bad'] = len(audit(nets['gather']))
    for p in truth:
        for k,m in nets.items():
            keys,F = feats((read_table(m,*p,2) if k == 'table' else read_cells(m,*p))[0],'all'); D[k].append((kind[p],F,keys.index(truth[p]) if truth[p] in keys else -1,0))
    return D
if __name__ == '__main__':
    a,b,c,d = map(int,sys.argv[1:])
    with ProcessPoolExecutor(2) as ex:
        for frac,n in [(.6,1),(.35,1),(.6,2)]:
            R,T = list(ex.map(job,[(s,frac,n) for s in range(a,b)])), list(ex.map(job,[(s,frac,n) for s in range(c,d)])); S = {}; print(f'== 겪은 비율 {frac}, 흔들림 ±{n}, 검수 실패 {sum(x["bad"] for x in R+T)}')
            for k in ('core','gather','table'):
                w = train([x for D in R for x in D[k]]); C = Counter(); S[k] = []
                for D in T:
                    q = 0
                    for kd,F,t,_ in D[k]:
                        z = np.append(F@w[:9],w[9]); i = int(z.argmax()); C[kd] += 1
                        if i < len(F): C[kd,i == t] += 1; q += 1 if i == t else -1
                    S[k].append(100*q/len(D[k]))
                print(f'{k:7s}', ' '.join(f'{kd} {100*C[kd,True]/C[kd]:.1f}/{100*C[kd,False]/C[kd]:.1f}' for kd in ('seen','rule','norule')), f'| 점수 {st.mean(S[k]):.1f}')
            for x,y in (('gather','core'),('gather','table')): q = [i-j for i,j in zip(S[x],S[y])]; print(f'   {x} - {y}: {st.mean(q):+.2f} ± {st.stdev(q)/len(q)**.5:.2f}')

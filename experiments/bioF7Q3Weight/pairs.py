"""Seed-paired differences against nine levels, for predictions 9 and 10."""
from life import *
if __name__ == '__main__':
    with ProcessPoolExecutor(2) as ex:
        for w in list(W)[:-1]:
            R = {a: [x['ok']['회로'] for x in ex.map(one,[(a,s,*W[w]) for s in range(910000,910004)])] for a in ('nine','three','rough9')}
            for a in ('three','rough9'): d = [x-y for x,y in zip(R[a],R['nine'])]; print(f"{w} | {ARMS[a]} - 9단계 {st.mean(d):+.2f} ± {st.stdev(d)/2:.2f}", flush=True)

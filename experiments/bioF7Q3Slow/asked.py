"""Work for one question, of each circuit by itself (in Q3-Work both were given the last one's). python3 asked.py knobs-json first worlds world-json"""
import os, sys, json; from world import *; from concurrent.futures import ProcessPoolExecutor
def f(j):
    s,wk,k = j; W = real(s,**wk) if 'name' in wk else world(s,**wk); m = live(W,**k); q = (C.c_int*64)(); w = (C.c_float*64)(); T = [[q[i] for i in range(L5.ties(m.m.m,a,q,w))] for a in range(W['A'])]; n = Counter(c for t in T for c in t); return np.mean([sum(n[c]+W['G'] for c in T[a]) for a,_,_ in W['Q']])
if __name__ == '__main__':
    k = json.loads(sys.argv[1]); lo,n = map(int,sys.argv[2:4]); wk = json.loads(sys.argv[4])
    with ProcessPoolExecutor(os.cpu_count()) as ex: x = list(ex.map(f,[(lo+i,wk,k) for i in range(n)]))
    print(round(float(np.mean(x)),1))

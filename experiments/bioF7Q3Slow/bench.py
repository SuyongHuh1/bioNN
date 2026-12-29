"""python3 bench.py sets.json-string first train test [world as json]"""
import os, sys, json, pickle; from world import *; from concurrent.futures import ProcessPoolExecutor
if __name__ == '__main__':
    S = json.loads(sys.argv[1]); lo,a,b = map(int,sys.argv[2:5]); wk = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
    with ProcessPoolExecutor(os.cpu_count()) as ex: R = list(ex.map(job,[(lo+i,wk,S) for i in range(a+b)]))
    T = table(R,a); n = np.mean([len(x['W']['e1']+x['W']['e2']) for x in R]); print(f"경험 {n:.0f} | 하나를 겪는 데 드는 일 | 정리에 드는 일 (경험 하나로 나눔) | 물음 하나 | 비트/경험")
    for k in R[0]['일']: z = np.mean([x['일'][k] for x in R],0); print(f"{k:24s} {z[0]/n:10.0f} {z[1]/n:12.0f} {z[2]:10.0f} {z[3]:8.1f}")
    if len(sys.argv) > 6: pickle.dump(T,open(sys.argv[6],'wb'))

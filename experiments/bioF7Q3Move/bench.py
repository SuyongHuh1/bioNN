"""python3 bench.py sets.json-string first train test [world as json]"""
import os, sys, json, pickle; from world import *; from concurrent.futures import ProcessPoolExecutor
if __name__ == '__main__':
    S = json.loads(sys.argv[1]); lo,a,b = map(int,sys.argv[2:5]); wk = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
    with ProcessPoolExecutor(os.cpu_count()) as ex: R = list(ex.map(job,[(lo+i,wk,S) for i in range(a+b)]))
    T = table(R,a); print('비트/경험',{n:round(float(np.mean([x['B'+n]/len(x['W']['e1']+x['W']['e2']) for x in R])),1) for n in S},'| 촘촘한 색인',round(float(np.mean([x['Bidx']/len(x['W']['e1']+x['W']['e2']) for x in R])),1))
    print('물음 하나에 훑는 항목: 검색',round(float(np.mean([x['N검색'] for x in R]))),{n:round(float(np.mean([x['N'+n] for x in R]))) for n in S})
    if len(sys.argv) > 6: pickle.dump(T,open(sys.argv[6],'wb'))

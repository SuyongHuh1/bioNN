"""Why does the reader invent 15% on unruled cues at +-2? Swap one thing at a time: reader weights, false contacts."""
import sys, random, statistics as st
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'bioF7Q3Out'))
import out
from out import *
def grab(job):
    seed,n,clean = job; truth, seen, kind, times, r = world(seed); core, tab = Core2((7,21),(n,n),0,seed,32), Table2((7,21),(n,n),0,seed); live([core,tab],truth,times,r,n)
    if clean:
        for k in sorted(core.str):
            c = core.cells.get(k[0])
            if c and truth.get((k[2],c['g'].get(k[1]))) != (k[1],c['b'],c['y']): core._drop(k)
        for p,D in tab.tab.items():
            for k in [k for k in D if k != truth[p]]: del D[k]
    row = {'core':[], 'table':[]}
    for p in truth:
        for nm,C in (('core',read_cells(core,*p)[0]),('table',read_table(tab,*p,2)[0])):
            keys,F = feats(C,'all'); row[nm].append((kind[p],F,keys.index(truth[p]) if truth[p] in keys else -1,0))
    return row
def ev(w, T, nm):
    c = Counter()
    one = Counter()
    for d in T:
        for k,F,t,_ in d[nm]:
            c[k] += 1; z = np.append(F@w[:9],w[9]); a = int(z.argmax())
            if a < len(F):
                c[k,'ok' if a == t else 'bad'] += 1
                if k == 'norule' and a != t: one[int(F[a][7]), int(round(np.expm1(F[a][6]))), len(F)] += 1
    return [round(100*c[x]/c[x[0]],1) for x in (('seen','ok'),('rule','ok'),('norule','bad'))], sum(one.values()), one.most_common(3)
if __name__ == '__main__':
    with ProcessPoolExecutor(2) as ex:
        g = lambda lo,hi,n,c=0: list(ex.map(grab,[(s,n,c) for s in range(lo,hi)]))
        for n in (1,2):
            A,B,A0,B0 = g(0,32,n), g(621000,621032,n), g(100,132,n), g(620000,620032,n); X0 = g(620000,620032,n,1)
            print(f'== 흔들림 ±{n}  (겪은 것 정답, 규칙 있는 새 조합 정답, 규칙 없는 새 조합 오답)')
            for nm in ('core','table'):
                wa,wb = train([x for d in A for x in d[nm]]), train([x for d in B for x in d[nm]])
                for a,w in (('판독기 가',wa),('판독기 나',wb)):
                    print(nm, a, '| 시험 세계 가', *ev(w,A0,nm)[:1], '| 나', *ev(w,B0,nm), '| 나에서 틀린 접점 제거', ev(w,X0,nm)[0])
                    lone = lambda s,q,o: float(w[3]+w[4]+w[5]*np.log1p(s)+w[6]*np.log1p(q)+w[7]*o-w[9])
                    print('     혼자 남은 관련 후보의 점수(0 넘으면 답함): 겹침1·단서1 %.2f, 겹침1·단서2 %.2f, 겹침2·단서1 %.2f' % (lone(1,1,1),lone(2,2,1),lone(2,1,2)))

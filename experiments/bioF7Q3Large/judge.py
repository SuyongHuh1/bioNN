"""Is the witness worth it? World by world, with and without, on 60 worlds drawn for this and the 60 of the confirmation."""
from lot import *
if __name__ == '__main__':
    lo,N = int(sys.argv[1]),int(sys.argv[2])
    with ProcessPoolExecutor(2) as ex: R = go(lo,N,{'on':{},'off':dict(judge=0)},ex)
    W = [draw(i) for i in range(lo,lo+N)]; D = [a['new']-b['new'] for a,b in zip(R['on'],R['off'])]; S_ = [a['seen']-b['seen'] for a,b in zip(R['on'],R['off'])]
    for n,f in (('모두',lambda w:True),('두 얼굴',lambda w:w['faces']),('두 얼굴 아님',lambda w:not w['faces']),('옮김',lambda w:w['move']),('우연 있음',lambda w:w['chance']),('우연 없음',lambda w:not w['chance'])):
        d = [x for x,w in zip(D,W) if f(w)]; s = [x for x,w in zip(S_,W) if f(w)]; print(f"{n:10s} {len(d):3d}개 | 새 조합 {st.mean(d):+5.1f} ± {2*st.stdev(d)/len(d)**.5:.1f} (중앙 {st.median(d):+.1f}, 나아짐 {sum(x > 1 for x in d)}, 나빠짐 {sum(x < -1 for x in d)}) | 겪은 것 {st.mean(s):+5.1f}")

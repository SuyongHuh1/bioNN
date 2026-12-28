from turn import *
def last(j): s,o = t(j); return o[-1][3],o[-1][4],max(z[2] for z in o)
if __name__ == '__main__':
    V = [('Q3-Large',dict(ref=2,sheet=0,pure=0,alone=0)),('Q3-Own',dict(sheet=.05,rel=0,meek=0)),('고친 회로',{})]; S = range(int(sys.argv[1]),int(sys.argv[1])+int(sys.argv[2]))
    with ProcessPoolExecutor(2) as ex:
        for v,k in V: R = list(ex.map(last,[(s,k) for s in S],chunksize=2)); print(f'{v:14s} 겪은 평균 {st.mean(r[0] for r in R):5.1f} 새 {st.mean(r[1] for r in R):5.1f} | 겪은 90 아래 {sum(r[0]<90 for r in R)}/{len(R)}: {sorted(r[0] for r in R)[:6]} | 가장 큰 묶음 최대 {max(r[2] for r in R)}',flush=True)

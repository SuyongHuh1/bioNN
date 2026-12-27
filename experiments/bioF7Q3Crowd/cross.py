"""Crowding crossed with every other hardship, and the places where earlier fixes had broken: many nights, a large circuit, a rule that just changed."""
from worlds import *
OFF = dict(claim=0,mineok=0,path=0,most=0)
W = [('기준',{}),('옮김',dict(move=.3)),('두 얼굴',dict(faces=1)),('예외',dict(exc=.1)),('우연 20%',dict(chance=.2)),('옮김·흔들림2',dict(move=.3,jitter=2))]
C = [('붐빔',dict(gap=0)),('보통',{}),('보통, 밤 20번',dict(naps=20)),('붐빔, 단서 2048',dict(gap=0,A=2048))]
if __name__ == '__main__':
    lo,N = int(sys.argv[1]),int(sys.argv[2]); V = [('앞 회로',dict(OFF,n=1)),('앞 회로, 창 2',OFF),('고친 회로',{}),('  길 뺌',dict(path=0)),('  남의 것 뺌',dict(claim=0)),('  내 것 왔음 뺌',dict(mineok=0)),('  가장 찬 뺌',dict(most=0))]
    J = [({**w,**c},v,s) for cn,c in C for vn,v in V for _,w in W for s in range(lo,lo+N) if cn == '붐빔' or not vn.startswith('  ')]
    with ProcessPoolExecutor(2) as ex: R = iter(list(ex.map(run,J,chunksize=2)))
    for cn,c in C:
        print(f'\n{cn}: 겪은 것/새 조합/비트'.ljust(30)+''.join(f'{n:>19s}' for n,_ in W)); tab = None
        for vn,v in V:
            if cn != '붐빔' and vn.startswith('  '): continue
            r = [mean([next(R) for _ in range(N)]) for _ in W]; tab = r; print(vn.ljust(24)+''.join(f"{z['seen']:8.1f}/{z['new']:5.1f}/{z['bits']:4.0f}" for z in r),flush=True)
        print('(표)'.ljust(24)+''.join(f"{z['tseen']:8.1f}/{z['tnew']:5.1f}     " for z in tab))

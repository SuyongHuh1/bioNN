"""Walk along one axis of the world at a time."""
from worlds import *
AX = dict(naps=(1,2,5,10,20,40),K=(2,4,8,16,32),G=(4,8,16,32),frac=(.3,.45,.6,.8),often=(1,3,8),noise=(0,.25,1,3),gap=(0,1,2,3),A=(128,512,2048))
NAME = dict(naps='밤의 수',K='무리의 수',G='맥락의 수',frac='겪은 비율',often='되풀이(배)',noise='소음(경험마다)',gap='간격(0 붐빔~3 한산)',A='단서의 수')
KIND = {'기준':{},'옮김':dict(move=.3),'두 얼굴':dict(faces=1),'예외':dict(exc=.1),'우연 20%':dict(chance=.2)}
if __name__ == '__main__':
    lo,N = int(sys.argv[1]),int(sys.argv[2]); J = [({**w,a:v},{},s) for a,V in AX.items() for v in V for w in KIND.values() for s in range(lo,lo+N)]
    with ProcessPoolExecutor(2) as ex: R = iter(list(ex.map(run,J,chunksize=2)))
    print('새 조합 (표와의 차이) | 겪은 것의 차이\n'+' '*24+''.join(f'{k:>20s}' for k in KIND))
    for a,V in AX.items():
        for v in V: print(f'{NAME[a]} {v}'.ljust(24)+''.join((lambda r: f"{r['new']:8.1f}({r['new']-r['tnew']:+5.1f})|{r['seen']-r['tseen']:+4.0f}")(mean([next(R) for _ in range(N)])) for _ in KIND),flush=True)

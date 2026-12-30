"""한 삶을 정수 회로로"""
import sys; sys.argv=['q','x','0','1']
exec(open('fixed.py').read().split("def one_(j):")[0].replace("lo_,n_=int(sys.argv[1]),int(sys.argv[2]); ","").replace("sys.argv=['q','x','0','1']",""))
def lf(j):
    s,W,fx,sd,t,u=j; circuit(); L.aud(0,0,0,t); L.fx(*fx); return life1((s,{**IDE,'side':sd,'up':u},'one',W))['전체 평균']
if __name__=='__main__':
    ex=ProcessPoolExecutor(2)
    for w in ('무리4','무리32'):
        b=None
        for n,fx,sd,t,u in (('실수 40x40',(0,0,0,0),40,0,.1),('6비트 16x16 이름표16 걸음 1/8',(6,8,32,4),16,16,.125)):
            r=list(ex.map(lf,[(s,WORLD[w],fx,sd,t,u) for s in range(1460000,1460010)])); b=b or r; d=[x-y for x,y in zip(r,b)]; print(w,n,round(st.mean(r),1),f'짝 차이 {st.mean(d):+.1f} ± {2.26*st.stdev(d)/10**.5:.1f}',flush=True)

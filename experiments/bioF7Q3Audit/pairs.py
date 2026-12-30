"""같은 시드끼리: 회로(이상적) − 때 있는 표. python3 pairs.py"""
import sys; sys.argv=['q','x','0','1']
exec(open('audit.py').read().split("if __name__=='__main__':\n    S=")[0])
if __name__=='__main__':
    ex=ProcessPoolExecutor(os.cpu_count()); S=range(1400000,1400006)
    for w,W in WORLD.items():
        a=[r['전체 평균'] for r in ex.map(cir,[(s,IDE,W,(0,0,0,0)) for s in S])]; b=[r['전체 평균'] for r in ex.map(rival,[(s,'때 있는 표',W,{}) for s in S])]
        d=[x-y for x,y in zip(a,b)]; print(f'{w}: 회로 {st.mean(a):.1f} 표 {st.mean(b):.1f} 차이 {st.mean(d):+.1f} ± {2.57*st.stdev(d)/6**.5:.1f} (95%)',flush=True)

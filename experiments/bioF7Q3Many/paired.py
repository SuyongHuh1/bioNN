"""Seed by seed: Q3-Many minus Q3-Whole in the places that decide the story, with 3.5 standard errors."""
from battery import *
if __name__ == '__main__':
    P = [('단서 30%가 무리를 옮김','many','whole'),('단서 30%가 무리를 옮김','many','one'),('단서 30%가 무리를 옮김','many','full'),('맥락에 따라 무리가 다름','many','whole'),('맥락에 따라 무리가 다름','many','one'),('두 얼굴, 맥락 16','many','whole'),('여러 가지가 한꺼번에','many','whole'),('쉬지 않음','many','whole'),('예외 10%','many','whole'),('예외 10%','many','off'),('무리 40개','many','whole'),('붐빔 (1~6틱마다)','many','whole'),('늘 같은 방해가 따라옴','many','whole'),('때가 흔들림 ±4틱','many','whole'),('맥락이 셋뿐','many','whole')]
    jobs = sorted({(n,a,s,()) for n,x,y in P for a in (x,y) for s in range(980000,980004)})
    with ProcessPoolExecutor(2) as ex: R = dict(zip(jobs,ex.map(one,[(n,a,s,{}) for n,a,s,_ in jobs])))
    for n,x,y in P:
        d = [R[n,x,s,()]['new']-R[n,y,s,()]['new'] for s in range(980000,980004)]; e = 3.5*st.stdev(d)/2; print(f"{n:22s} {x}-{y:6s} {st.mean(d):+6.1f} ± {e:4.1f} {'분명' if abs(st.mean(d)) > e else '안 갈림'}  시드마다 {' '.join(f'{z:+.1f}' for z in d)}")

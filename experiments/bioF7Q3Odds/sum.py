"""python3 sum.py a.json b.json ... : means by family, first file is the reference; ± is over seeds"""
import json, sys, numpy as np
F = [json.load(open(f)) for f in sys.argv[1:]]; fam = {}
def name(t,l,c):
    if '비트' in l or '안 적은' in l: return None
    if t == '1': return '1 열쇠-값'
    if t == '2': return '2 저장, 겪은 것 정답' if '정답' in l else None
    if t == '3': return '3 '+('틀린 쓰기' if '틀림' in l else '고친 칸' if '고친 칸' in l else '그대로인 칸')+(', 임의' if '임의' in l else ', 무리')
    if t == '4': return '4 결함, 무리' if '무리' in l and '0%가 죽음' not in l.replace('10%','').replace('30%','').replace('50%','') else None
    if t == '5': return '5 완성, '+('25% 틀림' if '25%' in l else '깨끗함')
    if t == '6': return '6 '+('겪은 칸' if '겪은 칸' in l else '빈칸')+c[2:]
    if t == '7': return '7 분류, 숫자 그림' if '손글씨' in l or 'MNIST' in l else '7 분류, 나머지 여섯'
    if t == '8': return '8 목록' if '목록' in l else '8 숫자'
    k = '만든 세계' if '무리' in l else '실제 자료'; return '9 '+('안 바뀐 칸, ' if '안 바뀐' in l else '소식, ')+k
for i,f in enumerate(F):
    for t in f:
        for s,r in f[t]:
            for l,c,v in r:
                n = c.startswith('회로') and name(t,l,c)
                if n: fam.setdefault(n,{}).setdefault(i,{}).setdefault(s,[]).append(v)
for n,d in fam.items():
    m = {i:np.array([np.mean(x) for _,x in sorted(q.items())]) for i,q in d.items()}; print(f'{n:28s} {m[0].mean():6.1f}',*[f'| {m[i].mean():6.1f} ({(m[i]-m[0]).mean():+5.1f} ±{1.96*(m[i]-m[0]).std(ddof=1)/len(m[i])**.5:4.1f})' for i in sorted(m) if i])

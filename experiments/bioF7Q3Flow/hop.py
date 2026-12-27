"""At night a cue leaves its bundle for another that fires. Towards the bigger one, or away from it? (with the condition still in place)"""
from battery import *
for n in ('기준','붐빔 (1~6틱마다)','늘 같은 방해가 따라옴','무리 40개'):
    x = SIT[n](0); m = Local(x['A'],x['G'],x['width'],0,**x['net'],copy=0); drive(m,x['ep'],random.Random(2),**x['kw']); o = (C.c_long*24)(); L.events(m.m,o); a = o[17],o[18],o[19]; B = m.bundles(); g = x['grp']; own = Counter(max(Counter(g[c] for c in M).items(),key=lambda z:z[1])[0] for M in B.values()); s1 = [o[17],o[18],o[19]]
    for _ in range(6): m.nap(1)
    L.events(m.m,o); print(f"{n:16s} 갈아탐: 큰 쪽 {a[0]} 작은 쪽 {a[1]} 같은 크기 {a[2]} | 무리 하나를 나눠 가진 묶음 {st.mean(own.values()):.1f}개 | 여섯 밤 더: 묶음 {len(B)} → {len(m.bundles())}, 갈아탐 큰 쪽 {o[17]-a[0]} 작은 쪽 {o[18]-a[1]}")

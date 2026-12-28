"""Where does each circuit stand against the free table? held: within 5 points."""
import re
from collections import Counter, defaultdict
R = defaultdict(dict)
for l in open('results.txt'):
    n = l[:l.index('[')].strip(); a = re.search(r'\[(\w+)\]',l)[1]; v = float(re.search(r'새 조합\s+([\d.]+)',l)[1]); t = float(re.search(r'\(표\s+([\d.]+),',l)[1]); R[n][a] = v,t
k = lambda v,t: '버팀' if t-v <= 5 else '약해짐' if t-v <= 20 else '무너짐'; C = defaultdict(Counter)
for n,r in R.items():
    if n.startswith('두 얼굴'): print(f"{n:24s}",' '.join(f'{a} {v:5.1f}' for a,(v,t) in r.items()),f"표 {r['new'][1]:5.1f}"); continue
    s = {a:k(*z) for a,z in r.items()}
    for a in s: C[a][s[a]] += 1
    if len(set(s.values())) > 1 or s['new'] != '버팀': print(f"{n:24s}",' '.join(f'{a} {r[a][0]:5.1f} {s[a]:4s}' for a in s),f"표 {r['new'][1]:5.1f}")
print({a:dict(c) for a,c in C.items()})

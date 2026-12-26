"""수행 횟수와 집계표 대조. 원자료를 바꾸지 않는다."""
import csv, sys, subprocess
from pathlib import Path
from collections import Counter
rows=list(csv.DictReader(open('cases.csv')))
assert len(rows)==372
assert Counter(r['seed'] for r in rows)=={str(i):31 for i in range(371000,371012)}
for r in rows:
    for w in ['normal','wide']:
        assert sum(Counter(r[w]).values())==80*(1-int(r['dead']))
    if r['dead']=='1':assert all(not r[k] for k in ['test','active','own','wrong'])
for script,md in [('analysis.py','summary.md'),('joint.py','joint.md')]:
    assert subprocess.check_output([sys.executable,script],text=True)==Path(md).read_text()
for a in ['edge','pre','all','local','send','recv','AB','other']:
    cases=[r for r in rows if r['arm']==a]
    counts=Counter(''.join(r['normal'] for r in cases))
    print(a,counts,round(100*counts['1']/960,3))
print('표와 원자료 대조 완료')

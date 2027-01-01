from pathlib import Path
import csv,statistics as st,math
s=Path('stats.py').read_text().replace("open(name+","open('e'+name+").replace('len(g)==1500','len(g)==(2000 if n==21 else 1500)').replace('19501','20001').replace("in 'HID':","in sorted(set(t for t,i in rows)):").replace("in 'ID':","in sorted(set(t for t,i in rows)-{'H'}):").replace("open('steps.txt'","open('esteps.txt'").replace("open('mixsteps.txt'","open('emixsteps.txt'")
s=s.replace("for m in sorted(set(t for t,i in rows)):\n        for j in range(21)","for m in 'HIOX':\n        for j in range(21)").replace("for m in sorted(set(t for t,i in rows)):\n        for j in range(7)","for m in 'HIO':\n        for j in range(7)")
exec(s)
with open('reuse.txt','w') as f:
    print('set mode keptPct KOlossPct randomLossPct KOminusRand low high overlapPct activeReusedPct',file=f)
    for name in ['paths','epaths']:
        import collections
        d=collections.defaultdict(list)
        for r in csv.DictReader(open(name+'.csv')):
            m=r.pop('mode');i=int(r.pop('seed'))
            d[m,i].append({k:int(v) for k,v in r.items()})
        for m in ('HID' if name=='paths' else 'HIOX'):
            a=[v for (t,i),v in d.items() if t==m]
            kept=sum((v[-1]['acquired']&v[-1]['mask']).bit_count() for v in a)
            success=sum(v[-1]['acquired'].bit_count() for v in a)
            b=[r for v in a for r in v[1:] if r['hit']]
            pct=lambda key:100*sum(1-r[key] for r in b)/len(b)
            diff=[100*sum((r['rnd']-r['ko'])*r['hit'] for r in v[1:])/20 for v in a]
            u=st.mean(diff);h=1.96*st.stdev(diff)/math.sqrt(len(diff))
            print(name,m,*(round(x,4) for x in [100*kept/success,pct('ko'),pct('rnd'),u,u-h,u+h,100*sum(r['overlap'] for r in b)/max(1,sum(r['reused'] for r in b)),100*sum(r['reused'] for r in b)/sum(r['scope'] for r in b)]),file=f)

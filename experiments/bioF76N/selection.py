"""Exploratory selection audit, unweighted trajectory counts."""
import gzip,glob,csv,statistics as st
groups={'exact':[], 'mismatch':[], 'unchanged':[]}
for f in sorted(glob.glob('seeds-*.csv.gz')):
    for tag,*a in csv.reader(gzip.open(f,'rt')):
        if tag=='Q':
            p=[];c=[];ok=True
        if tag=='P':p.extend(a[4:])
        if tag=='D':ok &= a[1::2]==a[2::2]
        if tag=='C':
            c.extend(a[4:])
            if a[0]=='16':
                assert len(p)==len(c)
                group='mismatch' if not ok else 'exact' if p!=c else 'unchanged'
                groups[group].append((len(p),sum(i==j for i,j in zip(p,c))))
for k,items in groups.items():
    if not items:continue
    n,s=zip(*items)
    print(k,'cases',len(items),'mean edits',st.mean(n),'median',st.median(n),'self',sum(s),'of',sum(n))

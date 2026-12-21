"""Exploratory partition of final preservation into uninterrupted and recovered."""
import statistics as st,glob,gzip,collections
by=collections.defaultdict(lambda:collections.defaultdict(list))
for fn in sorted(glob.glob('seeds-*.csv.gz')):
    for line in gzip.open(fn,'rt'):
        k,*a=line.strip().split(',')
        if k=='B':
            seed=int(a[0]);start={j for j in range(4) if int(a[3])>>j&1}
        if k not in ['F','H','S','U']:continue
        if a[0]=='0':loss=False
        intact=all(int(a[1])>>j&1 for j in start)
        loss=loss or not intact
        if a[0]=='31':by[seed][k].append(intact and loss)
assert len(by)==128 and all(len(y[k])==16 for y in by.values() for k in 'FHSU')
v={k:[st.mean(y[k]) for y in by.values()] for k in 'FHSU'}
for k in v:
    d=[a-b for a,b in zip(v['H'],v[k])]
    m=st.mean(d);h=3.2*st.stdev(d)/len(d)**.5
    print(k,'recovered',st.mean(v[k]),'H minus arm',m,m-h,m+h)

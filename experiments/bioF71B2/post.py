# Exploratory breakdown, no additional confirmatory decisions.
import collections,csv,glob
d=collections.defaultdict(collections.Counter)
for f in sorted(glob.glob('raw/512-*.csv')):
 for r in csv.reader(open(f)):
    if r[4] not in ('M0','M1','L0','L1'):continue
    a,pre,ab,b=map(int,r[5:9])
    eligible=a.bit_count()>=3
    keep=eligible and r[-2]==format(a,'x')*128
    strong=keep and b.bit_count()>pre.bit_count() and int(r[13])>0
    d[r[2],r[4]].update(dict(eligible=eligible,kept=keep,strong=strong,perfect=a==15,perfectKept=a==15 and keep,perfectStrong=a==15 and strong))
for key in sorted(d):print(key,dict(d[key]))

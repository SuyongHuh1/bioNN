import csv
for seed in [29000,29001]:
 ref=list(csv.reader(open(f'../bioF72A/raw/{seed}.csv')))
 cur=list(csv.reader(open(f'dev/{seed}.csv')))
 stats=[r for r in cur if r[0]=='S']
 assert len(stats)==4
 for s in stats:
    prev=[r for r in ref if r[1:4]==s[1:4]]
    f=next(r for r in prev if r[0]=='F')
    assert s[4:7]==f[6:8]+[f[-1]]
    events=[r for r in prev if r[0]=='E' and int(r[4])<=8] if int(s[4]).bit_count()>=3 else []
    assert events==[r for r in cur if r[0]=='E' and r[1:4]==s[1:4]]
    if s[7]=='8':
        assert s[9:11]==[r[19] for r in prev if r[0]=='S' and r[4]=='8']
    for v in cur:
        if v[0]!='R' or v[1:4]!=s[1:4]:continue
        assert v[7]==v[8]
        z=next(r for r in prev if r[0]=='S' and r[4]=='8' and r[5]==v[4])
        assert v[10:13]==z[9:12]
print('8 development states matched')

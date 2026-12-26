import csv,statistics as st
from pathlib import Path
def read(f):
    return {(r['seed'],r['arm'],r['task']):r for r in csv.DictReader(Path(f).open()) if r['cont']=='0'}
main=read('raw.csv')
x=read('extra.csv')
assert len(x)==288
count=0
for (i,a,t),row in x.items():
    if (i,a,t) in main:
        assert all(row[k]==v for k,v in main[i,a,t].items())
        count+=1
    assert int(row['fix'])-int(row['lost'])==int(row['hit'])-int(x[i,'late',t]['hit'])
    assert int(row['wrong_first_wrong'])==int(row['wrong_only'])+int(row['both_wrong_first_wrong'])
assert count==128
print(count,'matching rows')
for t in 'WH':
    print(t,'hit wrong silent wrong_only both_wrong_first_wrong fix lost | delta hit vs late')
    for a in dict.fromkeys(k[1] for k in x):
        def vals(a,k):
            rows=[x[str(i),a,t] for i in range(486000,486016)]
            return [100*int(r[k])/int(r['n']) for r in rows]
        d=[v-u for v,u in zip(vals(a,'hit'),vals('late','hit'))]
        m=st.mean(d);h=4.5*st.stdev(d)/4
        print(a,*['%.2f'%st.mean(vals(a,k)) for k in 'hit wrong silent wrong_only both_wrong_first_wrong fix lost'.split()],f'| {m:+.2f} [{m-h:+.2f},{m+h:+.2f}]')
print('W late counts')
for k in 'n wrong wrong_only both_wrong_first_wrong correct_first_wrong'.split():
    print(k,sum(int(x[str(i),'late','W'][k]) for i in range(486000,486016)))

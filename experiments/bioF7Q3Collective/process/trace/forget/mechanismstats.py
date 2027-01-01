from pathlib import Path
import csv
s=Path('stats.py').read_text().replace('raw.csv','mechanism.csv').replace('==144','==28').replace('means.txt','mechanismmeans.txt').replace('delta.txt','mechanismdelta.txt').replace('counts.txt','mechanismcounts.txt')
s=s[:s.index('        if r not')]+'''        if r!='I':continue
        for ctrl in ['H','G','N','baseOnly','readOnly','once']:
            other=groups[k,ctrl,'0' if ctrl=='H' else q]
            if ctrl in ['G','N']:assert all(v[:4]==other[i][:4] for i,v in rows.items())
'''+s[s.index('            ref='):]
exec(s)
with open('follow.csv') as f:
    for seed,k,r,q,*v in list(csv.reader(f))[1:]:
        if r=='I':assert groups[k,r,q][seed]==list(map(int,v))
for r in ['I','G','N','once','baseOnly','readOnly']:
    print(r,'mixture mismatches vs H',sum(row[11:]!=groups['3','H','0'][i][11:] for i,row in groups['3',r,'50'].items()))

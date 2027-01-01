from pathlib import Path
s=Path('stats.py').read_text().replace('raw.csv','follow.csv').replace('==144','==40').replace('means.txt','followmeans.txt').replace('delta.txt','followdelta.txt').replace('counts.txt','followcounts.txt')
s=s[:s.index('        if r not')]+'''        if r=='H':continue
        for ctrl in (['H'] if r=='P' else ['H','P']):
            other=groups[k,ctrl,'0' if ctrl=='H' else q]
'''+s[s.index('            ref='):]
exec(s)
for k in '0123':
    print(k,'mismatches',sum(row[:4]!=groups[k,'G','50'][i][:4] for i,row in groups[k,'P','50'].items()))

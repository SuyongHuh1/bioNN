from pathlib import Path
s=Path('stats.py').read_text().replace("csv.reader(open('raw.csv'))","csv.reader(list(open('raw.csv'))+list(open('mature.csv')))").replace('len(d)==28','len(d)==32').replace('F48 F96 B48 A48 P48 Q48 T48','M48')
s=s[:s.index('    for a,b in')]+"""    for a,b in [('M48','P48'),('M48','A48')]:
"""+s[s.index('        print(a,\'-\''):]
exec(s)

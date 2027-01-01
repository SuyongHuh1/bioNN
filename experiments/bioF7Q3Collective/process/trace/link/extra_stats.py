import csv
from pathlib import Path
import stats
assert [r[3:] for r in csv.reader(open('mixed.csv')) if r[2]=='5']==[r[3:] for r in csv.reader(open('short.csv')) if r[2]=='6']
print('100 six-input rows identical')
stats.mixed('short.csv')
s=Path('stats.py').read_text().replace('32401,32501','32501,32601').replace('cycles.csv','extra.csv').replace('len(d)==22','len(d)==12')
s=s[:s.index(' d=mixed(')]+s[s.index(' rows=defaultdict'):s.index(" for a in 'GF'")]
exec(s,{"__name__":"__main__"})
print('Harder matched suffix')
exec(s.replace('32501,32601','32601,32701').replace('extra.csv','hard.csv').replace('len(d)==12','len(d)==4'))

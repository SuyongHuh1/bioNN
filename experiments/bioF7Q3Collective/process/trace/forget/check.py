import csv,subprocess
def read(cmd):return csv.DictReader(subprocess.check_output(cmd,text=True).splitlines())
with open('raw.csv') as f:
    ref={(r['seed'],r['kind']):r for r in csv.DictReader(f) if r['rule']=='H'}
for r in read(['../competition/paths','18501','18520','H','1','0','dev']):
    a=ref[r['seed'],r['kind']]
    assert [a[x] for x in ['pair','run12','run120']]==[r[x] for x in ['pair','normal','longRun']]
for r in read(['../competition/mix','18501','18520','1','0','H']):
    if r['weak']!='0' or r['loss']!='0':continue
    a=ref[r['seed'],'3']
    assert [a[x] for x in ['event','relation','final','exact','rareHit','rare']]==[r[x] for x in ['event','relation','final','path','rareHits','rareTotal']]
print('Prior H checks passed')

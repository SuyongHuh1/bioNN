import csv,subprocess
ref=csv.DictReader(subprocess.check_output(['../times/paths','17001','17010'],text=True).splitlines())
with open('paths.csv') as f:
    rows=[r for r in csv.reader(f) if r[2]=='A' and int(r[0])<=17010]
baseline=[list(r.values()) for r in ref if r['mode']=='A']
assert len(rows)==570 and [r[:-1] for r in rows]==baseline
with open('paths.csv') as f:
    run={(r['seed'],r['kind'],r['mode']):r['normal'] for r in csv.DictReader(f) if r['loss']=='0'}
with open('probe.csv') as f:
    probe={(r['seed'],r['kind'],r['mode']):r['run12'] for r in csv.DictReader(f) if r['mode'] in 'ABCD'}
assert run==probe and len(run)==6000
print('570 baseline rows, 6000 probe checks passed')

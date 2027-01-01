import csv,subprocess
for kind in ['paths','mix']:
    with open('../forget/cuts.txt') as f:
        old=list(csv.DictReader(subprocess.check_output(['../longterm/code','22001','22010',kind,'OK'],stdin=f,text=True).splitlines()))
    if kind=='paths':
        with open('paths.csv') as f:
            rows=[r for r in csv.DictReader(f) if r['mode'] in 'OK' and int(r['seed'])<=22010 and r['arm']=='2']
        assert len(rows)==20
        for r in rows:
            a=[v for v in old if r['seed']==v['seed'] and r['mode']==v['mode']]
            assert r['final']==a[-1]['mask'] and r['first']==a[-1]['acquired'] and r['pairs']==a[-1]['pairs']
            for k in ['writes','deleted']:assert int(r[k])==sum(int(v[k]) for v in a)
    else:
        with open('mix.csv') as f:
            rows=[r for r in csv.DictReader(f) if r['mode'] in 'OK' and int(r['seed'])<=22010]
        assert rows==old
    print(kind,len(rows),'passed')

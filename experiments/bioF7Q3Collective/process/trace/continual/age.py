import csv
with open('age.txt','w') as out:
    print('cohort mode position acquiredPct finalPct bothPct',file=out)
    for name in ['paths','epaths']:
        with open(name+'.csv') as f:rows=[r for r in csv.DictReader(f) if r['step']=='21']
        for mode in sorted(set(r['mode'] for r in rows)):
            a=[(int(r['mask']),int(r['acquired'])) for r in rows if r['mode']==mode]
            for j in range(21):
                print(name,mode,j+1,*(round(sum((v>>j)&1 for v in x)/5,2) for x in zip(*[(y,x,x&y) for x,y in a])),file=out)

import csv, subprocess
def execute(s):
    return list(csv.reader(subprocess.check_output(['./run',str(s)],text=True).splitlines()))
for s in (36000,36001,36002,36003):
    orig=[r for r in csv.reader(open(f'../bioF7M/raw/{s}.csv')) if r[3] in ('I','P')]
    new=[r for r in execute(s) if r[3] in ('I','P')]
    assert len(new)==len(orig)==8
    for x,y in zip(orig,new):
        assert x[:13]+x[15:]==y[:13]+y[15:],(x,y)
    print(s,'F7M I/P',len(new))
for s in (26000,26001,26002,26003):
    orig=[r for r in csv.reader(open(f'../bioF71B1/raw/512-2-{s}.csv')) if r[5] in ('0','2') and r[6]=='1']
    new=[r for r in execute(s) if r[3] in ('I','W')]
    assert len(new)==len(orig)==8
    for x,y in zip(orig,new):
        assert x[3:5]+x[8:12]+x[14:16]+x[17:]==y[1:3]+y[4:12]+y[15:],(x,y)
    print(s,'1B1 I/W',len(new))

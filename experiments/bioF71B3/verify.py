import csv
for n in [512,1024]:
 for s in [27000,27001]:
    ref={(r[2],r[3]):[r[5],r[6],r[9]] for r in csv.reader(open(f'../bioF71B2/raw/{n}-{s}.csv')) if r[4]=='L0'}
    state=[r for r in csv.reader(open(f'dev/{n}-{s}.csv')) if r[0]=='S']
    assert len(state)==16 and len(ref)==4
    for r in state:assert ref[r[3],r[4]]==r[6:9]
print('16 matched checkpoints')

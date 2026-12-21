import csv
for seed in [33000,33001]:
 ref=[r for r in csv.reader(open(f'../bioF73/raw/{seed}.csv')) if r[3]=='K']
 got=[r[1:] for r in csv.reader(open(f'dev/{seed}.csv')) if r[0]=='S']
 assert len(ref)==4 and ref==got
print('8 F7-3 K paths matched')

import csv
for s in (33000,33001):
 old=[r[:6]+r[8:12]+r[17:] for r in csv.reader(open(f'../bioF73/raw/{s}.csv')) if r[3]=='I']
 new=[r[:12]+r[-1:] for r in csv.reader(open(f'dev/{s}.csv')) if r[3]=='I']
 assert len(old)==4 and old==new
print('8 I trajectories matched')

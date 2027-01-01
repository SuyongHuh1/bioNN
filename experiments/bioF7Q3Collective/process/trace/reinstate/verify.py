import csv,subprocess
with open('../forget/cuts.txt') as f:
 rows=subprocess.check_output(['./test','36','28001','28010'],stdin=f,text=True)
ref={int(r[0]):list(map(int,r[6:])) for r in csv.reader(open('../priority/raw.csv')) if r[1]=='-36' and r[3]=='C'}
n=0
for r in csv.reader(rows.splitlines()):
 if r[2]=='0' and r[3] in ('0','7'):
    j=3*int(r[3]=='7')
    assert [int(r[7]),int(r[8]),int(r[10]).bit_count()]==ref[int(r[0])][j:j+3]
    n+=1
assert n==20
print('previous controls passed')

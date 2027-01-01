import subprocess,csv
old={(s,m):r for s,m,*r in (map(int,row) for row in csv.reader(open('../split/follow.csv')))}
for p,m in [('A',-2),('B',-3),('B',0)]:
 with open('../forget/cuts.txt') as f:
    out=subprocess.check_output(['./test',p,'24' if m else '0','27001','27010','M'],stdin=f,text=True)
 for row in csv.reader(out.splitlines()):
    s=int(row[0])
    assert list(map(int,row[12:18]+row[23:27]+row[29:33]))==old[s,m]
print('30 baseline rows match')

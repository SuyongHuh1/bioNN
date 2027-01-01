import csv,subprocess
prior={(s,m):v for s,m,*v in (map(int,r) for r in csv.reader(open('../split/follow.csv')))}
for m in [0,-2,48]:
 with open('../forget/cuts.txt') as f:
    out=subprocess.check_output(['./test',str(m),'0','27001','27010'],stdin=f,text=True)
 n=0
 for s,_,_,k,l,live,*values in csv.reader(out.splitlines()):
    if k=='C' or int(l):continue
    v=list(map(int,values));o=prior[int(s),m]
    if k=='N':assert [v[0]+v[1],*v[2:]]==[o[1],o[3].bit_count(),o[4],o[5]]
    if k=='P':assert [v[j]+v[j+4] for j in range(4)]==o[-4:-1]+[o[-1].bit_count()]
    n+=1
 assert n==20
print('baseline verified')

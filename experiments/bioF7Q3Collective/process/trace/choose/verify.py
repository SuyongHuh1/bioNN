import csv,subprocess,collections
old={(int(s),int(m),int(h),int(k)):list(map(int,[one,run,mask])) for s,m,h,k,u,a,e,p,one,run,mask in csv.reader(open('../reinstate/follow.csv')) if k in ('0','8')}
for m in (24,36):
 with open('../forget/cuts.txt') as f:
    r=subprocess.check_output(['./test',str(m),'29501','29510'],stdin=f,text=True)
 check=collections.defaultdict(lambda:[0,0,0])
 for row in csv.reader(r.splitlines()):
    s,m,h,i,j,u,z,v=map(int,row[:8])
    for k,n in [(0,z),(8,v)]:
        a=check[s,m,h,k];a[0]+=n>=3;a[1]+=n>=120
        if j==2: a[2]|=(n>=3)<<i
        elif n<3:a[2]&=~(1<<i)
 assert len(check)==60 and all(old[k]==v for k,v in check.items())
print('120 previous control rows passed')

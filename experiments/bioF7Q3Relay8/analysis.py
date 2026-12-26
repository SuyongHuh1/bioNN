import csv
from statistics import mean as m,stdev
D={};A={}
seeds=range(486000,486016)
for line in csv.reader(open('raw.csv')):
    i,a,k,*rest=line
    i=int(i)
    assert i in seeds and a in ['R','E','RG','EG']
    if k=='stats':
        assert (i,a) not in A
        A[i,a]=list(map(float,rest))
        continue
    time,p,mode,n,h,w,s,t=rest
    key=i,a,k,int(time),p,int(mode)
    n,h,w,s,t=map(int,[n,h,w,s,t])
    assert n=={'W':96,'Q':60,'H':64}[p] and n==h+w+s+t and min(h,w,s,t)>=0 and key not in D
    D[key]=[100*x/n for x in [h,w,s,t,h-w]]
assert len(A)==64 and len(D)==1536
print('training | spikes, mean learning multiplier, fraction exchanged')
for a in ['R','RG','E','EG']:
    print(a,*[round(m(v),5) for v in zip(*(A[i,a] for i in seeds))])
def ci(title,z,b):
    x=m(z);e=4.5*stdev(z)/4
    print(title,'%.2f [%.2f,%.2f]'%(x,x-e,x+e),'>',b,'yes' if x-e>b else 'no' if x+e<=b else '?')
def minus(x,y):return [u-v for u,v in zip(x,y)]
for mode in [0,1]:
    print('\n',('reset','continuous')[mode])
    def get(a,k='T',r=0,p='H',j=0):return [D[i,a,k,r,p,mode][j] for i in seeds]
    print('arm branch round W H Q | hit / wrong / silent / tie / S')
    for a in ['R','RG','E','EG']:
        for k in (['T'] if len(a)>1 else ['T','X','N']):
            for r in ([0] if len(a)>1 else [0,5,40]):
                print(a,k,r,*['/'.join('%.2f'%m(get(a,k,r,p,j)) for j in range(5)) if k!='N' or p=='H' else '-' for p in 'WHQ'])
        if len(a)==1:
            for p in 'WQ':
                assert get(a,'T',0,p)==get(a,'X',0,p)
            for j in [0,1,2,3]:assert get(a,'T',0,'H',j)==get(a,'X',0,'H',[1,0,2,3][j])
    for a in ['R','E']:
        for p in 'HQ':
            for j in [0,4]:
                ci(a+'-swap '+p+(' hit' if not j else ' S'),minus(get(a,p=p,j=j),get(a+'G',p=p,j=j)),5)
        ci(a+' T-N H5',minus(get(a,'T',5),get(a,'N',5)),10)
        ci(a+' X H40',get(a,'X',40),70)
        for k in 'TX':
            for p in 'WQ':ci(a+' '+k+' '+p+' 40-0',minus(get(a,k,40,p),get(a,k,0,p)),-10)
        print(a,'T-N H0; difference in change by round 5',round(m(minus(get(a),get(a,'N'))),2),round(m(minus(minus(get(a,r=5),get(a)),minus(get(a,'N',5),get(a,'N')))),2))

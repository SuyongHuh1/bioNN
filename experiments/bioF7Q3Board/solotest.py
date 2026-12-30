import sys; sys.argv=['q','1490000','2','작은판']
s=open('../bioF7Q3Fpga/fixed.py').read().split("if __name__=='__main__':\n    ex=")[0].replace("libfixed.so","libsolo.so")
exec(s)
def one2(j):
    L.solo(int(j[-1]>0)); KF2.update(step=13/64 if j[-1]==2 else .2,blank=1/16 if j[-1]==2 else .06); return one_(j[:-1])
if __name__=='__main__':
    print({k:v for k,v in broad.KI2.items()},{**broad.KF2}); print(IDE)
    ex=ProcessPoolExecutor(2); I=(6,8,32,4)
    for w,q,N in (('단서32',(32,8,2,2,'이상적',1,.5,0),40),('단서512',(512,16,4,4,'이상적',4,.2,.05),12)):
        b=None
        for n,sd,so in (('겹침',3 if w=='단서32' else 16,0),('하나씩',3 if w=='단서32' else 16,1),('하나씩, 정수 걸음',3 if w=='단서32' else 16,2)):
            R=list(ex.map(one2,[((1500000+i,)+q,I,sd,16,.125,so) for i in range(N)])); z=[r['회로','옛것만 겪음'] for r in R]; b=b or z; e=[x-y for x,y in zip(z,b)]
            print(w,n,' | '.join(f'{k} {st.mean(r["회로",k] for r in R if ("회로",k) in r):.1f}' for k in ('들음','옛것만 겪음','한 번도 안 겪음','안 바뀐 칸','예외') if any(("회로",k) in r for r in R)),f'차이 {st.mean(e):+.1f}±{2.1*st.stdev(e)/N**.5:.1f}',flush=True)

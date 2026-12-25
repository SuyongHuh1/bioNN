import random,subprocess,sys,time,math
from concurrent.futures import ThreadPoolExecutor
random.seed(int(sys.argv[1]));T=float(sys.argv[2]);fixed=sys.argv[3] if len(sys.argv)>3 else ''
lg=lambda a,b:math.exp(random.uniform(math.log(a),math.log(b)))
def cfg():
    pc=random.choice([1,.5,.3,.15]);d=dict(RI=lg(.08,.5),IE=lg(.5,8),PC=pc,W0=lg(.03,.3)/pc,TH=lg(.8,4),GI=lg(.05,1.5),ETA=lg(.01,.2),TX=lg(2,12),FA=lg(.3,3),HP=lg(.002,.03),HR=random.choice([0,.003,.01,.03,.1]),TB=random.choice([6,12,25]),CAP=random.choice([200,600]))
    return ' '.join(f'{k} {v:.4g}' for k,v in d.items())
def one(a):
    if time.time()>end:return
    R=[]
    for s in(1,2):
        try:o=subprocess.run(['/tmp/r2',str(s),'WD','3']+a.split()+fixed.split(),capture_output=True,text=True,timeout=60).stdout.splitlines()[-1].split(',')
        except Exception:return
        R.append(o)
    f=lambda c:sum(float(r[c]) for r in R)/2
    return (f(4),f(5),f(6),f(7),f(8),f(9),sum(r[2]=='99999' for r in R),a)
end=time.time()+T
with ThreadPoolExecutor(2) as e:Z=[z for z in e.map(one,[cfg() for _ in range(6000)]) if z]
Z.sort(reverse=True);n=len(Z);print('회로',n,'폭주',sum(z[6]>0 for z in Z),'침묵>50%',sum(z[1]>.5 and not z[6] for z in Z),'맞힘>75%',sum(z[0]>.75 for z in Z),'>90%',sum(z[0]>.9 for z in Z),'한 조합 세포 10개 이상',sum(z[5]>=10 for z in Z))
for z in Z[:14]:print(*(f'{x:.2f}' for x in z[:6]),z[7])
print('-- 한 조합 세포 많은 순');[print(*(f'{x:.2f}' for x in z[:6]),z[7]) for z in sorted(Z,key=lambda z:-z[5])[:8]]

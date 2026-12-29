"""What it costs: bits for one experience, cells, time. python3 weigh.py seed"""
import sys; sys.argv += ['0','1','2']; import run; from run import *; import time
s = int(sys.argv[1]); from tests import mnist
def W(s):
    r = np.random.default_rng(s); yield '임의',rand(512,8,r); yield '무리 4',rows(1024,8,4,r)[0]; yield '무리 32',rows(1024,32,32,r)[0]
    for n in ('mushroom','soybean','optdigits'): yield SETS[n],table(n,s)[0]
    X,y = mnist(s,700); yield 'MNIST',np.column_stack([X[:,X.max(0)>X.min(0)],y])
for n,X in W(s):
    M = np.random.default_rng(s+1).random(X.shape) < .2; k = (~M).sum(); L = []
    for o in (0,.02): put(o,3); t = time.time(); m = life(np.where(M,-1,X),s,3,8); c = m.m.count(); L.append((m.bits()/k,c['굳음'],c['줄'],c['가입'],time.time()-t))
    a,b = L; print(f"{n:14s} 비트/경험 {a[0]:.1f} → {b[0]:.1f} ({100*(b[0]/a[0]-1):+.0f}%, 새 수의 몫 {6*b[2]/k:.2f}) | 굳은 세포 {a[1]:.0f} → {b[1]:.0f} | 가입 {a[3]:.0f} → {b[3]:.0f} | 시뮬레이션 {a[4]:.1f} → {b[4]:.1f}초",flush=True)

"""표본 재현: 각 실험을 빌드해 일부 시드를 다시 돌리고 raw/와 바이트 단위로 비교한다.
사용: python3 verify.py            (g++ 필요, 2코어에서 몇 분)
      python3 verify.py S15        (이름이 맞는 것만)"""
import os,subprocess,sys,tarfile,tempfile
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));E=os.path.join(H,'../../experiments/bioE0');B=tempfile.mkdtemp()
# 폴더, 소스, N, 인자, 비교할 파일
J=[('S00-learning-length','long.cpp',0,'59000 59001 1024',None),
('S01-reexposure','p.cpp',0,'90003','90003.csv'),('S02-reexposure-guard','p.cpp',0,'90003','90003.csv'),
('S03-overlap-inhibition','p.cpp',0,'90003 2','90003-2.csv'),('S03-overlap-inhibition','p.cpp',0,'90003 6','90003-6.csv'),
('S04-thin','t.cpp',0,'90003 0','90003-0.csv'),('S04-thin','t.cpp',0,'90003 4','90003-4.csv'),
('S05-branch','t.cpp',0,'90003 6','90003-1.csv'),('S07-fatigue','t.cpp',0,'90003 0','90003-0.csv'),('S07-fatigue','t.cpp',0,'90003 2','90003-2.csv'),
('S08-capacity','m2.cpp',512,'90003 1 0 1024 1','512_1_0_1_90003.csv'),('S08-capacity','m2.cpp',1024,'90003 1 2 1024 2','1024_1_2_2_90003.csv'),
('S09a-site-equal','s.cpp',512,'94003 1 0 1024 1 32','512_32_94003.csv'),('S09b-site','s.cpp',512,'94003 1 0 1024 1 112','512_112_94003.csv'),('S09b-site','s.cpp',2048,'94003 1 0 1024 4 96','2048_96_94003.csv'),
('S10-context-site','x.cpp',512,'95003 1 0 1024 1 32','512_32_95003.csv'),('S11-harden','h.cpp',512,'96003 1 0 1024 1 32','32_96003.csv'),
('S12-spill','k.cpp',512,'97003 1 0 1024 1 32','97003.csv'),('S14-order-task','o2.cpp',512,'98003 0 0','0_98003.csv'),('S14-order-task','o2.cpp',512,'98003 0.5 0','0.5_98003.csv'),
('S15-predict-next','f.cpp',512,'99003 .0625 0 3 512 6','f_99003.csv'),
('S16-used-wiring','g.cpp',0,'99103 .0625 0 3 512 6','g_99103.csv'),
('S17-fade-sprout','t.cpp',0,'99203 .0625 0 3 512 6 .02 .002 0 1','t_99203.csv'),('S18-shrink','u.cpp',0,'99303 .0625 0 3 512 6 .02 8 1','u1_99303.csv'),
('S18b-shrink-recheck','u.cpp',0,'99403 .0625 0 3 512 6 .02 8 1 025','u1_99403.csv'),('S19-slow-tired','v.cpp',0,'99703 .0625 0 3 512 6 1024 16 0','v_99703.csv'),
('S21-switch','s.cpp',0,'99803 0 -1','s_99803.csv'),
('S13-order-seen','q.cpp',512,'97003 1 0 1024 1 32',None),('S06-free-activity','c.cpp',0,'90003',None)]
def ref(d,f):
    p=os.path.join(H,d,'raw',f)
    if os.path.exists(p): return open(p).read()
    with tarfile.open(os.path.join(H,d,'raw.tar.xz')) as t: return t.extractfile('raw/'+f).read().decode()
def job(j):
    d,s,n,a,f=j;x=os.path.join(B,d+s[:-4]+str(n)+str(abs(hash(a))))
    c=['g++','-std=c++17','-O3','-w','-I'+E,'-I'+os.path.join(H,'S08-capacity')]+(['-DN_=%d'%n] if n else [])+[os.path.join(H,d,s),'-o',x]
    r=subprocess.run(c,capture_output=True,text=True)
    if r.returncode: return d,a,'BUILD FAIL '+r.stderr[:300]
    o=subprocess.run('ulimit -s 262144; '+x+' '+a,shell=True,capture_output=True,text=True).stdout
    if f: ok=o==ref(d,f)
    else:
        q=ref(d,'cont.csv' if d[:3]=='S06' else 'out.csv');ok=bool(o) and set(o.splitlines())<=set(q.splitlines())
    return d,a,'일치' if ok else 'MISMATCH '+repr(o[:160])
if __name__=='__main__':
    L=[j for j in J if len(sys.argv)<2 or j[0].startswith(sys.argv[1])];bad=0
    with ThreadPoolExecutor(2) as p:
        for d,a,r in p.map(job,L): print(d,'['+a+']',r,flush=True);bad+=r!='일치'
    print('불일치',bad,'/',len(L));sys.exit(bad>0)

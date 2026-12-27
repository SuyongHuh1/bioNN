"""Compare historical implementations and counter-only builds on a short prefix."""
from pathlib import Path
from subprocess import run, PIPE
import sys

root = Path(sys.argv[1]).resolve()  # experiments/
out = Path('audit')
out.mkdir(exist_ok=True)
flags = '-std=c++17 -O2 -mavx2 -mno-fma -ffp-contract=off -fno-tree-vectorize -w'.split()
base = 'DIR 1 WIDE 1 LO 0 HI 4 KEEP 0 RACE 1 RF .1 FAST 1 KT 8 TL 128 DEP 4 MD 5 NB 16 CAP 128'
def build(src, dst, instrument=False):
    if instrument:
        f = (src/'run.cpp').read_text()
        for old,new in [
            ('long W=0,','long launched=0;long W=0,'),
            ('if(pv[g].q<0)pv[g]=nw[g];','if(pv[g].q<0){launched+=nw[g].q>=0;pv[g]=nw[g];}'),
            ('if(DIAG==2)printf("E,','fprintf(stderr,"%d,%d,%d,%d,%d,%ld,%ld,%ld,%ld,%ld\\n",seed,type,rev,lim,seen,nOne,nTwo,launched,W,rej);if(DIAG==2)printf("E,')]:
            assert f.count(old)==1
            f=f.replace(old,new)
        path=out/(dst+'.cpp')
        path.write_text(f)
    else:
        path=src/'run.cpp'
    run(['g++',*flags,'-I',str(src),str(path),'-o',str(out/dst)],check=True)
def check(tag, exe, seed, extra):
    p=run([str(out/exe),str(seed),*base.split(),*extra.split()],stdout=PIPE,stderr=PIPE,check=True)
    assert p.stdout.count(b'L,')==8
    if exe.endswith('_count'):
        (out/(tag+'.csv')).write_bytes(p.stderr)
        assert len(p.stderr.splitlines())==8
        for line in p.stderr.splitlines():
            _,_,_,_,seen,one,two,launched,w,rej=map(int,line.split(b','))
            assert seen==one+2*two and 0<=launched-w-rej<=16
    return p.stdout
for task in ('teacher','noteacher'):
    src=root/'bioF7L18'/task
    build(src,task)
    build(src,task+'_count',True)
    seed=88000 if task=='teacher' else 89030
    rd='' if task=='teacher' else ' RD 32'
    for m,args in [('B','PG .001'),('K','PG .001 PRT 1 CH 2'),('U','PG .003 QP 4'),('KU','PG .003 QP 4 PRT 1 CH 2')]:
        args+=' GP 24 END 46'+rd
        tag=task+'_'+m
        assert check(tag,task,seed,args)==check(tag,task+'_count',seed,args),tag
        print(tag,'counter output parity',flush=True)
for old,task,seed,opts,extra in [
 ('K1','teacher',88000,'PG .001 PRT 1 CH 2 GP 24 END 46',''),
 ('K2','noteacher',89030,'PG .001 PRT 1 CH 2 GP 24 END 46 RD 32',''),
 ('U2','noteacher',89030,'PG .003 QP 4 RD 32 END 22',' GP 0')]:
    build(root/('bioF7'+old),old)
    left=check(old,old,seed,opts)
    right=check(old,task,seed,opts+extra)
    (out/(old+'.old')).write_bytes(left)
    (out/(old+'.new')).write_bytes(right)
    print(old,'match' if left==right else 'MISMATCH',flush=True)


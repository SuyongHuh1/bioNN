"""Use the frozen trial code with one new arm T and trace six updates separately."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys,subprocess
b=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
here=Path(__file__).resolve().parent
def patch(s,x,y):
    assert s.count(x)==1
    return s.replace(x,y)
h=(b/'contacts_model.hpp').read_text()
h=patch(h,'q.lived=true;', "if(arm!='T')q.lived=true;")
h=patch(h,'q.c[v]=clamp(', "if(arm!='T')q.c[v]=clamp(")
h=patch(h,'    void rest(){\n        for(int a=0;', '''    void rest(){
        if(arm=='T'){
            for(auto& q:m){assert(!q.lived);for(float z:q.c)assert(z==0);}
            return;
        }
        for(int a=0;''')
(b/'knockout.hpp').write_text(h)
s=(here/'study.cpp').read_text()
s=patch(s,'contacts_model.hpp','knockout.hpp')
s=patch(s,'LFSCHZ','LFSCHZT')
s=patch(s,'int main(', (here/'diagnostic.hpp').read_text()+'\nint main(')
s=patch(s,'        for(int d:{0,1,2,4,8})',"""        if(arm=='L'){
            for(int d:{0,1})diagnose(Task(seed,d),false);
            diagnose(world(seed+300,'A'),true);
        }
        for(int d:{0,1,2,4,8})""")
(b/'control.cpp').write_text(s)
subprocess.run(['g++','-std=c++17','-O3','-DDIM=48','-DLOCAL=1','-Wall','-Wextra',
                '-Wno-unused-parameter',b/'control.cpp','-o',b/'control'],check=True)

def run(job):
    a,i=job
    with (here.parent/'forget/cuts.txt').open() as inp:
        r=subprocess.run([b/('reference' if a=='O' else 'control'),a,str(i),str(i+4),'0'],
                         stdin=inp,capture_output=True)
    assert r.returncode==0,r.stderr
    assert r.stdout.count(b'\n')==44 and r.stderr.count(b'\n')==12*(a=='L')
    return r.stdout,r.stderr

with (out/'control.csv').open('wb') as f,(out/'six.csv').open('wb') as g:
    f.write((out/'test.csv').read_bytes().splitlines(True)[0])
    g.write(b'seed,d,count,self,other,positive_self,positive_other,min_other,error\n')
    with ThreadPoolExecutor(max_workers=8) as pool:
        for raw,diag in pool.map(run,[(a,i) for i in range(71101,71229,4) for a in 'OLST']):
            f.write(raw)
            g.write(diag)


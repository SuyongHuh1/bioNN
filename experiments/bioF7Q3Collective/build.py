from pathlib import Path
import subprocess
s=Path('archive/core.hpp').read_text()
def patch(x,y):
    global s
    assert s.count(x)==1
    s=s.replace(x,y)
patch('struct Net{','struct Net{ bool guard=false;')
patch('learn(a,g,y,k.age','if(guard && !q.gone && said(a,g,x)!=y) continue; learn(a,g,y,k.age')
Path('net.hpp').write_text(s)
subprocess.run(['g++','-std=c++17','-O3','local.cpp','-o','local'],check=True)

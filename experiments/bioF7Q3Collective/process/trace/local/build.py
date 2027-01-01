"""Build two learners from the same release source. Parent files stay untouched."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import subprocess, sys, shutil

here=Path(__file__).resolve().parent
tr=here.parent
root=tr.parents[1]
release=tr/'release'
out=Path(sys.argv[1]).resolve()
out.mkdir(parents=True,exist_ok=True)

def once(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)

def section(s,a,b):
    pos=s.index(a)
    return s[pos:s.index(b,pos)]

def verify(s,tag):
    expected=dict(line.split()[::-1] for line in (release/'out/test-headers.txt').read_text().splitlines())
    assert sha256(s.encode()).hexdigest()==expected[tag],tag

with TemporaryDirectory() as td:
    p=Path(td)
    for name in ('cells/analog/analog.cpp','process/trace/allocation/test.cpp',
                 'process/trace/abstractA/run.cpp','process/trace/split/build.py',
                 'process/trace/split/test.cpp','process/trace/split/follow.py',
                 'process/trace/capacity/build.py'):
        (p/name).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(root/name,p/name)
    for script in ('split/build.py','split/follow.py','capacity/build.py'):
        script=p/'process/trace'/script
        subprocess.run([sys.executable,script.name],cwd=script.parent,check=True)
    scaled=(p/'process/trace/capacity/scaled.hpp').read_text()
    verify(scaled,'capacity/scaled.hpp')
    scaled=scaled.split('\n',1)[1]
net=(root/'archive/core.hpp').read_text()
net=once(net,'struct Net{','struct Net{ bool guard=false;')
net=once(net,'learn(a,g,y,k.age','if(guard && !q.gone && said(a,g,x)!=y) continue; learn(a,g,y,k.age')
verify(net,'../../net.hpp')
net=net.split('extern "C"')[0]
run=(tr/'capacity/run.cpp').read_text().split('\n',1)[1].split(' void train(Path')[0]+'};\n'
noise=section((tr/'device/device.cpp').read_text(),'struct Noise','struct Block')
src=(release/'release.cpp').read_text()
loop=(release/'loop.cpp').read_text()
task=section(src,'using Four','struct Baseline')+section(src,'struct Twin','void teachOne')+loop.split('void emitRead')[0]
task=once(task,' r.rest();',''' measureBase(r.m,t,0);
 r.rest();
 measureBase(r.m,t,1);
 if(arm=='S')for(auto& q:r.m.base.m)fill_n(q.c,4,0.f);''')
task=once(task,'Run initial(', 'void measureBase(Model&,const Task&,int);\nRun initial(')
(out/'task.hpp').write_text(task)
for local in (False,True):
    if not local:
        original='for(int v=0;v<V;v++) if(e[v]!=0) for(int d=0;d<D;d++) du[d]+=e[v]*w[v*D+d];'
        core=once(net,original,"if(arm=='O') "+original)
        core=once(core,'du[d]=lr*(du[d]-k.ud*ua[d]-k.co);',
                  "du[d]=arm=='K'?0.f:lr*(du[d]-k.ud*ua[d]-k.co);")
        body=scaled+run
    else:
        base,other=(here/'contacts.hpp').read_text().split('// READOUT')
        update,training=other.split('// RUN')
        # Remove the original learning entry points including rest and guards.
        core=net[:net.index('  static void soft')]+section(net,'  int said(','  bool sure(')+net[net.index('  int ask('):]
        body=scaled[:scaled.index('    void rest()')]+base+scaled[scaled.index('};\nusing Vec'):]
        body=body[:body.index('        if(teacher<0')]+'''        int out=max_element(x.begin(),x.end())-x.begin();
'''+update+body[body.index('        return out;'):]
        body+=run[:run.index(' void teach(')]+training+'};\n'
        for forbidden in ('du[','dw[','learn(','event(','night(','soft(','gap(','x[teacher]',
                          'rate=.1f/','teacher?0:1','list_.push_back'):
            assert forbidden not in core+body,forbidden
    name='contacts' if local else 'reference'
    if local:
        body=once(body,"if(teacher>=0 && arm!='Z'){","""if(teacher>=0 && arm!='Z'){
            monitor(f);""")
        body=once(body,'struct Model{','void monitor(const Vec&);\nstruct Model{')
    (out/(name+'_model.hpp')).write_text(core+body+noise)
    subprocess.run(['g++','-std=c++17','-O3','-DDIM=48','-DLOCAL='+str(int(local)),
                    '-I',str(out),'-Wall','-Wextra','-Wno-unused-parameter',str(here/'study.cpp'),
                    '-o',str(out/name)],check=True)

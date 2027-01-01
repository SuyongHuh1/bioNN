"""Trace the existing check runs without changing their inputs or training rules."""
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def patch(path, old, new):
    s = path.read_text()
    assert s.count(old) == 1, (path, old)
    path.write_text(s.replace(old, new))


def trace(tmp):
    # Exact first-seed slices of the two released raw runs (including headers).
    expected = {
        'check': 'a3d04b327961f844354d541257c4637f4b4c4565846fcb101613430ff1c0d14b',
        'loop-check': '056805f7c0bf24f88c8b96c582e9207016d9c10aabdcf472f24cc166283c5b44',
    }
    for pattern in ('*.cpp', '*.hpp', '*.py', 'cuts.txt'):
        for path in ROOT.rglob(pattern):
            dst = tmp / path.relative_to(ROOT)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, dst)
    cwd = tmp / HERE.relative_to(ROOT)
    core = tmp / 'archive/core.hpp'
    src = cwd / 'release.cpp'
    patch(core, 'struct Knob{', '''struct Audit {
  int calls=0, active=0, projected=0;
  void dump() {
    cerr << "," << calls << "," << active << "," << projected;
    calls=active=projected=0;
  }
} audit;
struct Knob{''')
    patch(core, 'passes++; float x[V]', '''++audit.calls;
    assert(!k.race && !k.dev && k.beta==1 && k.act==1 && k.vg==0);
    passes++; float x[V]''')
    # Compare one update to its decay-only value at the same pre-update state.
    # Do not alter du, any weights or the random stream.
    marker = 'for(int d=0;d<D;d++) du[d]=lr*(du[d]-k.ud*ua[d]-k.co);'
    patch(core, marker, '''bool active=false, projected=false;
    for(int d=0; d<D; ++d){
      active |= lr*du[d]!=0;
      float next=max(0.f,ua[d]+lr*(du[d]-k.ud*ua[d]-k.co));
      float decay=max(0.f,ua[d]+lr*(-k.ud*ua[d]-k.co));
      projected |= next!=decay;
    }
    audit.active+=active;
    audit.projected+=projected;
    ''' + marker)
    patch(src, ' r.rest();', ''' cerr<<t.seed<<","<<t.L;
 audit.dump();
 r.rest();
 audit.dump();''')
    patch(src, ' return r;\n}\n// Normalized', ''' audit.dump();
 return r;
}
// Normalized''')
    patch(src, 'study(Task(s,d));', '''{study(Task(s,d));audit.dump();cerr<<",base"<<endl;}''')
    patch(cwd / 'loop.cpp', 'learnLater(r,t,prior,policy);',
          '''learnLater(r,t,prior,policy);
   audit.dump();cerr<<","<<prior<<endl;''')
    print('seed,L,' + ','.join(p+'_'+k for p in ('see','rest','initial_readout','later')
                              for k in ('calls','active','projected')) + ',case')
    for script, name in [('run.sh','check'), ('loop.sh','loop-check')]:
        shutil.copyfile(HERE / script, cwd / script)
        result = subprocess.run(['bash', script, 'check', 'counted'], cwd=cwd,
                                capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(result.stderr)
        output = (cwd / 'counted' / (name+'.csv')).read_bytes()
        assert sha256(output).hexdigest() == expected[name], name
        lines = [s for s in result.stderr.splitlines() if s[:1].isdigit() and s.count(',')==14]
        assert len(lines) == (7 if name=='check' else 3), result.stderr
        for row in lines:
            c = list(map(int, row.split(',')[:-1]))
            assert c[2] == 138 and c[4] > 0 and c[7] > 0 and not any(c[8:])
            print(row)


if __name__ == '__main__':
    with TemporaryDirectory() as d:
        trace(Path(d))

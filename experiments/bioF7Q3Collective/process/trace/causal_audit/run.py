"""Post-hoc paired interventions on frozen L. Only the temporary harness changes."""
from pathlib import Path
import subprocess as sp
import sys, tempfile

here = Path(__file__).resolve().parent
local = here.parent / 'local'
with tempfile.TemporaryDirectory() as work:
    b = Path(work)
    sp.run([sys.executable, local/'build.py', b], check=True)
    task = (b/'task.hpp').read_text()
    # Only switch which past is paired with each observed FORK result during
    # its 40 x 32 training events. Initial base exposure, pulse order and RNG stay fixed.
    src = 'auto p=pass(r.m,t,i,true);'
    assert task.count(src) == 1
    (b/'paired.hpp').write_text(task.replace(src, 'auto p=pass(r.m,t,i^mirror,true);'))
    sp.run(['g++','-O3','-std=c++17','-DDIM=48','-I',b,here/'audit.cpp','-o',b/'audit'],check=True)
    with (here.parent/'forget/cuts.txt').open() as cuts:
        sp.run([b/'audit',local/'out/test-L.csv'],stdin=cuts,check=True)

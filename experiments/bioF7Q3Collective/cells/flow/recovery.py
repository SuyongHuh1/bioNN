import ctypes as c
from pathlib import Path
lib=c.CDLL('libngspice.so.0')
@c.CFUNCTYPE(c.c_int,c.c_char_p,c.c_int,c.c_void_p)
def log(s,i,u):
    if b'stderr' in s: print(s.decode())
    return 0
lib.ngSpice_Init(log,None,None,None,None,None,None)
def cmd(x):
    assert lib.ngSpice_Command(x.encode())==0
text=Path('recovery.cir').read_text()
for case,own,rival,release in [('agrees',1,0,0),('conflict',1,.4,0),('empty',0,0,0),('handoff',0,0,1)]:
    s=text.replace('Vown o 0 1',f'Vown o 0 {own}').replace('Vrival r 0 0',f'Vrival r 0 {rival}').replace('Vrelease f 0 0',f'Vrelease f 0 {release}')
    Path('trial.cir').write_text(s)
    Path('sim.dat').unlink(missing_ok=True)
    cmd('source trial.cir');cmd('run');cmd('wrdata sim.dat v(avail)')
    rows=[list(map(float,l.split())) for l in open('sim.dat')]
    assert rows[-1][0]>1.09e-6
    print(case,rows[-1][-1])
    cmd('destroy all');cmd('remcirc')

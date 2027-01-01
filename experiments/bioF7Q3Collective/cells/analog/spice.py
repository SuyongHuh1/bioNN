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
text=Path('rc.cir').read_text()
print('case ho hn Vwrite Wup Wdown')
for name,count,scale in [('both',3,1),('weak_dest',2,1),('minus10',3,.9),('minus15',3,.85),('plus10',3,1.1)]:
    net=text.replace('area=100u',f'area={100*scale}u')
    if count==2:net=net.replace('Inew 0 hn pulse(0 {area} 1u .1n .1n 9.9n 1u 3)','Inew 0 hn pulse(0 {area} 1u .1n .1n 9.9n 1u 2)')
    Path('trial.cir').write_text(net)
    Path('sim.dat').unlink(missing_ok=True)
    cmd('source trial.cir');cmd('run');cmd('set wr_singlescale')
    cmd('wrdata sim.dat v(ho) v(hn) v(wr) v(wu) v(wd)')
    rows=[list(map(float,l.split())) for l in open('sim.dat')]
    assert rows[-1][0]>=3.099e-6
    r=min(rows,key=lambda v:abs(v[0]-3.035e-6))
    assert (r[3]>.7)==(count==3 and scale>=.9) and 0<rows[-1][4]<1 and 0<rows[-1][5]<1
    print(name,*[round(t,6) for t in r[1:4]+rows[-1][-2:]])
    cmd('destroy all');cmd('remcirc')

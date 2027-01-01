from pathlib import Path
import ctypes as c
lib=c.CDLL('libngspice.so.0')
@c.CFUNCTYPE(c.c_int,c.c_char_p,c.c_int,c.c_void_p)
def log(s,i,u):
    if b'stderr' in s:print(s.decode())
    return 0
lib.ngSpice_Init(log,None,None,None,None,None,None)
def cmd(s):
    assert lib.ngSpice_Command(s.encode())==0
import math
rows=[list(map(float,s.split())) for s in Path('weights.txt').read_text().splitlines()]
p=list(map(int,rows[0]))
U=rows[1:5];R=rows[5:]
for on in [1,0]:
    lines=['Q3 trace fixed F; ideal analog readout, two-phase hold',
      'Vsample ph 0 PULSE(0 1 0.19u 0.1n 0.1n 10n 1u)',
      'Vwrite wr 0 PULSE(0 1 0.35u 0.1n 0.1n 9.9n 1u)',
      'Vhold nh 0 PULSE(0 1 0.65u 0.1n 0.1n 80n 1u)',
      '.model sw sw(ron=10 roff=1e13 vt=.5 vh=.05)']
    for i in range(4):
        lines += [f'Cs{i} s{i} 0 10p ic={int(i==p[0])}',f'Cm{i} m{i} 0 10p ic=0',
        f'Sm{i} win{i} m{i} ph 0 sw',f'Bm{i} buf{i} 0 V=v(m{i})',f'Ss{i} buf{i} s{i} nh 0 sw']
    # RC half life 1 us. Compensate leakage between write and next read.
    for d in range(48):
        lines += [f'Ru{d} u{d} 0 1k',f'Ch{d} h{d} 0 10p ic=0',f'Rh{d} h{d} 0 {1e5/math.log(2):.12g}',
        f'Bch{d} 0 h{d} I={on*.001*2**.845:.12g}*v(wr)*v(u{d})',
        f'Bsum{d} z{d} 0 V=v(u{d})+v(h{d})']
        for i in range(4):
            if U[i][1+d]:lines+=[f'Gu{d}x{i} 0 u{d} s{i} 0 {U[i][1+d]*.001:.12g}']
    for v in range(4):
        lines+=[f'Ro{v} out{v} 0 1k',f'Ib{v} 0 out{v} {R[v][0]*.001:.12g}']
        for i in range(4):
            if int(U[i][0])==v:lines+=[f'Ginit{i} 0 out{v} s{i} 0 1m']
        for d in range(48):
            if R[v][1+d]:lines+=[f'Gr{v}x{d} 0 out{v} z{d} 0 {R[v][1+d]*.001:.12g}']
        cond=' && '.join(f'(v(out{v})>v(out{i}))' for i in range(4) if i!=v)
        lines+=[f'Bw{v} win{v} 0 V=({cond}) ? 1 : 0']
    lines+=['.tran 2n 12.95u 0 2n uic','.end']
    name='on' if on else 'off'
    Path(name+'.cir').write_text('\n'.join(lines)+'\n')
    Path('trace.dat').unlink(missing_ok=True)
    cmd('source '+name+'.cir');cmd('run');cmd('set wr_singlescale');cmd('wrdata trace.dat v(s0) v(s1) v(s2) v(s3)')
    obs=[list(map(float,s.split())) for s in open('trace.dat')]
    assert obs[-1][0]>12.9e-6
    seq=[]
    for t in range(13):
        vals=min(obs,key=lambda r:abs(r[0]-(.1 if not t else t-.1)*1e-6))[1:]
        seq.append(vals.index(max(vals)))
        assert all(abs(z-int(j==seq[-1]))<.01 for j,z in enumerate(vals))
    print(name,seq,'correct',sum(s==p[t%4] for t,s in enumerate(seq[1:],1)))
    cmd('destroy all');cmd('remcirc')

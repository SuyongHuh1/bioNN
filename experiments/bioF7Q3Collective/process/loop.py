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
rows=[list(map(float,l.split())) for l in Path('weights.txt').read_text().splitlines()]
T=[int(r[0]) for r in rows[:4]]
U=[r[1:] for r in rows[:4]]
W=rows[4:]
assert len(W)==4 and all(len(r)==48 for r in U+W)
# Two clock phases. No state or label schedule after the initial charge.
lines=['Learned F readout; behavioural sources and ideal state buffers',
       'Vsample ph 0 PULSE(0 1 0.2u 1n 1n 150n 1u)',
       'Vhold nh 0 PULSE(0 1 0.65u 1n 1n 150n 1u)',
       '.model sw sw(ron=100 roff=1e12 vt=0.5 vh=0.05)']
for i in range(4):
    lines += [f'Cs{i} s{i} 0 10p ic={int(i==0)}',f'Cm{i} m{i} 0 10p ic=0',
              f'Sm{i} win{i} m{i} ph 0 sw',f'Bm{i} buf{i} 0 V=v(m{i})',f'Ss{i} buf{i} s{i} nh 0 sw']
for d in range(48):
    lines += [f'Ru{d} u{d} 0 1k']
    for i in range(4):
        if U[i][d]:lines += [f'Gu{d}x{i} 0 u{d} s{i} 0 {U[i][d]*.001:.12g}']
for v in range(4):
    lines += [f'Rw{v} out{v} 0 1k']
    for d in range(48):
        lines += [f'Gw{v}x{d} 0 out{v} u{d} 0 {W[v][d]*.001:.12g}']
    cond=' && '.join(f'(v(out{v})>v(out{i}))' for i in range(4) if i!=v)
    lines += [f'Bw{v} win{v} 0 V=({cond}) ? 1 : 0']
lines+=['.tran 2n 6.95u 0 2n uic','.end']
Path('loop.cir').write_text('\n'.join(lines)+'\n')
Path('trace.dat').unlink(missing_ok=True)
cmd('source loop.cir');cmd('run');cmd('set wr_singlescale');cmd('wrdata trace.dat v(s0) v(s1) v(s2) v(s3)')
obs=[list(map(float,l.split())) for l in open('trace.dat')]
assert obs[-1][0]>6.9e-6
target=0
print('tick expected measured s0 s1 s2 s3')
for t in range(7):
    y=min(obs,key=lambda r:abs(r[0]-(.1 if not t else t-.1)*1e-6))[1:]
    print(t,target,y.index(max(y)),*y)
    assert all(abs(z-int(j==target))<.01 for j,z in enumerate(y))
    target=T[target]

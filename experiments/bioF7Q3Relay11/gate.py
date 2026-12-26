from run import *
h=(root/'model.hpp').read_text()
h=h.replace('struct State{','struct State{array<float,1056> q;State(){q.fill(1.f);}')
h=h.replace('s.pr[i]=0;', 's.q[i]=.75f*s.q[i]+.25f*min(1.f,mult[i]);s.pr[i]=0;')
h=h.replace('const float er=mult[i];','const float er=mult[i]*s.q[i]*s.q[i];')
h=h.replace('w[q]*=1-PAY;', 'w[q]*=1-PAY*s.q[q]*s.q[q];')
assert h.count('s.q[')==6
Path('gate.hpp').write_text(h)
build('gate',prefix.replace('model.hpp','gate.hpp')+k+Path('tail.inc').read_text())

from pathlib import Path
s=Path('../bioE0/learner.h').read_text().replace('"common.h"','"../bioE0/common.h"')
s=s.replace(' void change(int step){',' int delayTo[M]={};\n void change(int step){')
a=s.index(' if(!b||!okcell')
b=s.index(' float u=',a)
s=s[:a]+''' if(!okcell[i]||age[q])continue;
 int delta=0;
 if(delayTo[q])delta=w*(s.x[t+3-delayTo[q]][e.j]-b);
 else if(b)delta=3*n.sign[e.j]-2*w;
 if(!delta)continue;
'''+s[b:]
Path('timing.h').write_text(s)

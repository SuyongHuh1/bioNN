from pathlib import Path
s=Path('main.cpp').read_text()
base=Path('../forget/forget.cpp').read_text()
h=Path('../competition/model.hpp').read_text().replace('struct Model{','char gate;\nstruct Model{')
h=h.replace('f[d]=u+z[d];','''static const int sign[3][4]={{1,1,-1,-1},{1,-1,1,-1},{1,-1,-1,1}};
            int scale=gate=='O'?1:sign[gate=='B'?0:a/4][d%4];
            f[d]=scale*(u+z[d]);past[d]*=scale;''')
s=s.replace('#include "../forget/forget.cpp"',base.replace('#include "../competition/model.hpp"',h))
s=s.replace('NetRun b(t,mode,cut);',"gate=mode;NetRun b(t,'O',cut);")
Path('code.cpp').write_text(s)

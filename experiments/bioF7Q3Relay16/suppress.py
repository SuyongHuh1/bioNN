from pathlib import Path
import subprocess as sp
s=Path('trace.cpp').read_text()
s=s.replace('auto train=', 'vector<char> mask(C.N);fill(mask.begin()+384,mask.begin()+576,1);auto train=').replace('C.step(s,sig(e,tick,4)','C.mute=tick<21?&mask:nullptr;C.step(s,sig(e,tick,4)')
Path('suppress.cpp').write_text(s)
sp.run(['python3','run.py','suppress'],check=True)

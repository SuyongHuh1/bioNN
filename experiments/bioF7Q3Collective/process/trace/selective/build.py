"""Re-use 05629be's L and T. Do not re-implement the delta update."""
from pathlib import Path
import sys,subprocess
from hashlib import sha256
here=Path(__file__).resolve().parent
old=here.parent/'local'
b=Path(sys.argv[1]).resolve()
if not (b/'contacts_model.hpp').exists():
    subprocess.run([sys.executable,old/'build.py',b],check=True)
# Same header extraction as local/control.py before the verification-specific main.
s=(old/'control.py').read_text()
exec(s[s.index('def patch('):s.index("s=(here/'study.cpp')")],{'b':b})
for name in ['task.hpp','contacts_model.hpp','knockout.hpp']:
    print(name,sha256((b/name).read_bytes()).hexdigest())
subprocess.run(['g++','-std=c++17','-O3','-DDIM=48','-Wall','-Wextra',
                '-Wno-unused-parameter','-I',str(b),here/'select.cpp','-o',b/'select'],check=True)

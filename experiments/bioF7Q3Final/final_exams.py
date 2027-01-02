"""Everything Q3-Join was judged on, through the same library. python3 all.py first [dev]"""
import sys; from pathlib import Path; HERE=Path(__file__).resolve().parent; sys.path[:0]=[str(HERE),str(HERE.parent/'bioF7Q3Shock'),str(HERE.parent/'bioF7Q3Cost')]
from final import *; import importlib.util as iu, inspect
def load(name,path): q=iu.spec_from_file_location(name,path); m=iu.module_from_spec(q); sys.modules[name]=m; q.loader.exec_module(m); return m
explode=load('explode',HERE.parent/'bioF7Q3Cost/explode.py'); bench=load('shockbench',HERE.parent/'bioF7Q3Shock/bench.py')
if __name__=='__main__':
    lo=int(sys.argv[1]); S={'Join':OFF,'Final':FINAL,'Calm':CALM}
    bench.run(S,lo,ne=16,nl=2,nm=2,Fs=(3,))

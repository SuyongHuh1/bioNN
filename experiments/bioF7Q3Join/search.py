import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))
from join import *
def run(sets,devs=DEV,nl=12,ne=20,rhos=(0,.2),l0=1480100,e0=8600,base=None):
    R=pool(life,[(w,l0+i,devs,sets) for w in WORLD for i in range(nl)]); print('-- eight worlds',flush=True); showlife(R,devs,sets,base or list(sets)[0]); E=pool(exam,[(e0+i,devs,sets,rhos) for i in range(ne)]); print('-- exception or change',flush=True); showexam(E,devs,sets,rhos); return R,E
if __name__=='__main__': run(eval(sys.argv[1]),*[eval(x) for x in sys.argv[2:]])

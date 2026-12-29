import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bioF7Q3Bench')); import tests, mem, why; from odds import *; mem.H_ = O_
import strict
from concurrent.futures import ProcessPoolExecutor
def j(a):
    import io, contextlib; o,p,n,s = a; put(o,p) if o >= 0 else strict.strict(-o); why.broad.M_ = O_; f = io.StringIO()
    with contextlib.redirect_stdout(f): why.look(n,s)
    return f"{o:5} {p} "+f.getvalue().replace('모두   {}','').strip()
if __name__ == '__main__':
    J = [(o,p,n,0) for n in sys.argv[1].split(',') for o,p in eval(sys.argv[2])]
    with ProcessPoolExecutor(2) as ex: [print(x,flush=True) for x in ex.map(j,J)]

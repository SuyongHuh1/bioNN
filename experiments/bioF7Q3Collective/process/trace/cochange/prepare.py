"""Generate a disposable build. The sole model edit is before the R contact."""
import sys, hashlib
from pathlib import Path
b=Path(sys.argv[1]).resolve()
out=b/'gated'
out.mkdir(exist_ok=True)
orig=(b/'knockout.hpp').read_bytes()
assert hashlib.sha256(orig).hexdigest()=='25e18d9c66cb58350c9add2ecbd2f1899bb644d1988ea7ecdd21f9217adba81e'
anchor='        for(int v=0;v<4;v++)x[v]+=inner_product(f.begin()'
s=orig.decode()
assert s.count(anchor)==1
(out/'knockout.hpp').write_text(s.replace(anchor,'        if(branchInput)copy_n(branchInput,DIM,f.begin());\n'+anchor))
# Same Euler tour algorithm and checks at rate 1/2, rather than 1/4.
s=Path('history.hpp').read_text()
s=s[s.index('vector<int> history'):s.index('bool controls')]
for k,v in [('history(','fastHistory('),('{11,1,1,3}','{7,1,1,7}'),('*(mask&4?1:3)','*2'),('(j==0||j==3?192:64)','128'),('96:32','224:128')]:
    assert s.count(k)==1
    s=s.replace(k,v)
(out/'fast.hpp').write_text(s)

import sys
from pathlib import Path
sys.path.insert(0,'../bioF7L18N')
from learn import *
for s in seeds:
    X,y,seq=data(s)
    idx,h=schedule(s,seq)
    for f in range(2):
        p=h[:256,f+1]
        assert len(set(zip(p,seq[:256])))==256
        (Path(sys.argv[1])/f'{s}-{f}.in').write_bytes(np.stack([p,seq[:256]],axis=1).astype('u1').tobytes())

import sys
from pathlib import Path
sys.path.insert(0,'../bioF7L18N')
from learn import *
for s in seeds:
    X,y,seq=data(s)
    idx,h=schedule(s,seq)
    for f in range(2):
        order=np.stack([h[:512,f+1],seq[:512]],axis=1).astype('u1')
        assert all(len(set(map(tuple,g)))==256 for g in np.split(order,2))
        (Path(sys.argv[1])/f'{s}-{f}.in').write_bytes(order.tobytes())

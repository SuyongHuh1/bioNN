from pathlib import Path
import sys,base64,lzma
import numpy as np
name=Path('trajectories.xz.b64')
files=[Path('raw')/f'{s}_{a}.csv' for s in range(103000,103064) for a in ['W','C','CR','H']]
if sys.argv[1]=='pack':
    x=np.stack([np.loadtxt(f,delimiter=',',dtype='<i4')[:,1:] for f in files])
    assert x.shape==(256,1025,6)
    delta=np.diff(x,axis=1,prepend=0)
    assert np.max(abs(delta))<32768
    name.write_bytes(base64.encodebytes(lzma.compress(delta.astype('<i2').tobytes())))
else:
    Path('raw').mkdir()
    data=np.frombuffer(lzma.decompress(base64.decodebytes(name.read_bytes())),dtype='<i2').reshape(256,1025,6)
    for f,d in zip(files,data):
        np.savetxt(f,np.column_stack((np.arange(1025),d.cumsum(axis=0))),fmt='%d',delimiter=',')

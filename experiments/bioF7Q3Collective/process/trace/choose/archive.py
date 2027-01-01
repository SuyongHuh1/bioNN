from pathlib import Path
import lzma,base64,sys,numpy as np,json
for name in ['dev','held']:
 p=Path(name+'.bin')
 if 'unpack' in sys.argv:
    p.write_bytes(lzma.decompress(base64.b64decode(b''.join(f.read_bytes() for f in sorted(Path('.').glob(name+'.xz.*'))))))
 else:
    d=np.loadtxt(name+'.csv',delimiter=',')
    settings=json.load(open('freeze.json'))
    b=np.zeros((len(d),6),dtype=np.uint8)
    b[:,:5]=d[:,5:10]
    for j,t,sign in list(settings.values())[:6]:
        b[:,5]|=((d[:,10+j]-t)*sign>0).astype('uint8')<<j
    p.write_bytes(b.tobytes())
    data=base64.encodebytes(lzma.compress(p.read_bytes(),preset=6))
    for j in range(0,len(data),48000):Path(name+'.xz.%03d'%(j//48000)).write_bytes(data[j:j+48000])

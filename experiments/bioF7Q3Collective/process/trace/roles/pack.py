from pathlib import Path
import lzma,base64,sys,hashlib
for name in ['main','switch','exclude','early','restoreW','restoreX','g']:
    p=Path(name+'.csv')
    if 'unpack' in sys.argv:
        p.write_bytes(lzma.decompress(base64.b64decode(b''.join(s.read_bytes() for s in sorted(Path('.').glob(name+'.xz.*'))))))
    else:
        b=base64.encodebytes(lzma.compress(p.read_bytes(),preset=3))
        for i in range(0,len(b),48000):Path(name+'.xz.%03d'%(i//48000)).write_bytes(b[i:i+48000])
        assert lzma.decompress(base64.b64decode(b))==p.read_bytes()

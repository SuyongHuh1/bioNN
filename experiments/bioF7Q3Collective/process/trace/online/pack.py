"""Preserve CSV bytes including the column header as xz/base64 chunks."""
import sys, lzma, hashlib, base64
from pathlib import Path
def digest(data):
    return hashlib.sha256(data).hexdigest()
for name in sys.argv[2:]:
    p=Path(name+'.csv')
    manifest=Path(name+'.sha256')
    if sys.argv[1]=='pack':
        data=p.read_bytes()
        encoded=base64.encodebytes(lzma.compress(data, preset=6))
        for j,k in enumerate(range(0,len(encoded),60000)):
            Path(f'{name}.xz.{j:03d}').write_bytes(encoded[k:k+60000])
        manifest.write_text(digest(data)+'  '+p.name+'\n')
    raw=b''.join(f.read_bytes() for f in sorted(Path('.').glob(name+'.xz.*')))
    data=lzma.decompress(base64.b64decode(raw))
    assert digest(data)==manifest.read_text().split()[0]
    if sys.argv[1]=='unpack':
        p.write_bytes(data)
    assert data==p.read_bytes()
    print(name,len(data),digest(data))

"""Restore only missing experiment files and check every archived byte. Python 3.9+."""
from pathlib import Path
import hashlib, tarfile, tempfile, shutil, os
root=Path(__file__).resolve().parents[1]
def load(path):
    checks={}
    for line in (root/path).read_text(encoding='utf-8').splitlines():
        digest,name=line.split('  ',1)
        if name in checks or not (root/name).resolve().is_relative_to(root):
            raise ValueError(name)
        checks[name]=digest
    return checks
def verify(path,expected):
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
        raise SystemExit(f"Missing or modified file: {path}")
files=load('MANIFEST.sha256')
parts=load('data/PARTS.sha256')
missing=set()
for name,digest in files.items():
    path=root/name
    if path.exists():verify(path,digest)
    else: missing.add(name)
for name,digest in parts.items():verify(root/name,digest)
if missing:
    with tempfile.TemporaryFile() as joined:
        for name in sorted(parts):
            with (root/name).open('rb') as src:shutil.copyfileobj(src,joined)
        joined.seek(0)
        with tarfile.open(fileobj=joined,mode='r|xz') as tar:
            for member in tar:
                name=member.name
                if name not in files or not name.startswith('experiments/') or not member.isfile():
                    raise ValueError(name)
                if name not in missing:continue
                data=tar.extractfile(member).read()
                if hashlib.sha256(data).hexdigest()!=files[name]:raise ValueError(name)
                path=root/name
                path.parent.mkdir(parents=True,exist_ok=True)
                with path.open('xb') as f:f.write(data)
for name,digest in files.items():verify(root/name,digest)
print(f"Restored {len(missing)} files. Verified {len(files)} experiment files and {len(parts)} parts.")

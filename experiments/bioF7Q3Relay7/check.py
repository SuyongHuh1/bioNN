import subprocess,glob
ref={}
for p in sorted(glob.glob('../bioF7Q3Relay6/raw.part.a?')):
    for line in open(p):
        z=line.split()
        if len(z)==3:i,t,k=z
        elif i=='385000' and k in ['Q','QP','R19'] and (k!='R19' or z[0]=='100'):ref.setdefault((k,t),[]).append(line)
assert len(ref)==3
for (k,t),rows in ref.items():
    got=subprocess.check_output(['./'+k[0],'385000',t,k],text=True).splitlines(True)
    if k=='R19':got=got[1:]
    assert got==rows,k
    print(k,len(rows)*16,'matched')

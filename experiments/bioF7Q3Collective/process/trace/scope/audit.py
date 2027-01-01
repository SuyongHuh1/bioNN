"""Post-hoc paired counts and pre-event B/C check. No learner or data changes."""
from pathlib import Path
import os, tempfile, subprocess, hashlib
import pandas as pd

here=Path(__file__).resolve().parent
os.chdir(here)
src=Path("swap.sh").read_text()
target=" cat swap.cpp >> paired.cpp"
assert src.count(target)==1
# Add a passive meter in the temporary copy, leaving all original outputs intact.
meter=""" sed '/Snapshot b0(m,a\\[B\\]);/a\\ cerr<<o.seed<<" "<<o.w<<" "<<t<<" "<<flipped<<" "<<m.ask(a[B],G6)<<" "<<m.ask(a[C],G6)<<endl;' swap.cpp >> paired.cpp"""
src=src.replace(target,meter).replace('./paired > "$out/swap.csv"', './paired > "$out/swap.csv" 2> "$out/before.txt"')
with tempfile.TemporaryDirectory() as td:
    subprocess.run(["bash","-c",src,str(here/"swap.sh"),td],check=True)
    f=Path(td)/"swap.csv"
    assert hashlib.sha256(f.read_bytes()).hexdigest()==Path("out/swap.sha256").read_text().split()[0]
    d=pd.read_csv(f)
    p=pd.read_csv(Path(td)/"before.txt",sep=" ",names="seed w t flip beforeB beforeC".split())
    d=d.merge(p,validate="one_to_one")
assert len(d)==2048
z=d[d.w*d.t==1]
keys=["seed","w","t"]
u=z[z.flip==0].set_index(keys)
v=z[z.flip==1].set_index(keys)
assert u.index.equals(v.index) and len(u)==512
print("Before A, B=C=1 (all), total",sum((d.beforeB==1)&(d.beforeC==1)),len(d))
print("Before A, B=C=1 (match), total",sum((z.beforeB==1)&(z.beforeC==1)),len(z))
old=(u.beforeB==1)&(u.b==2)&(u.c==1)
new=(v.beforeC==1)&(v.c==2)&(v.b==1)
print("Paired transfers on matched histories. Rows original B, columns swapped C")
print(pd.crosstab(old,new).to_string())
q=d[d.flip==0]
print("Active direct A",sum(q.direct),"reopened",sum((q.full==2)&(q.shared!=2)),len(q))
print("B lost, gained after rest",sum((u.b==2)&(u.b5!=2)),sum((u.b!=2)&(u.b5==2)))
m=pd.read_csv("out/test.csv",names=range(26),header=None)
assert len(m)==90112
for arm,k in [("W",32),("W5",32),("R",6)]:
    a=m[(m[3]==arm)&(m[4]==k)]
    print(arm,"joint by sign (-,+)",a.groupby(a[1]*a[2])[7].sum().to_list(),"total",len(a))
    if arm=="R": print("R6 both2",sum((a[12]==2)&(a[13]==2)))


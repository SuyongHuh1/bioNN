"""After the clean-up: is it still the same circuit, contact by contact?"""
import importlib.util, sys
from pathlib import Path
H = Path(__file__).resolve().parent
def load(name, d): s = importlib.util.spec_from_file_location(name,H.parent/d/'net.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
new, old = load('n1','bioF7Q3Whole'), load('n2','bioF7Q3Sag'); sys.path.insert(0,str(H.parent/'bioF7Q3Scale')); from world import world, live
R = dict(fail=.1,shake=.3,spread=.3,lose=.05,off=.01,rho=.001)
for echo in (0,1):
    for kw in ({},R):
        for A,G,K,rule,w,exc in ((512,8,4,'rule',64,.1),(256,8,4,'none',128,0),(64,128,4,'rule',64,0)):
            X = world(1,A,G,K,.6,rule,exc=exc); a = new.Local(A,G,w,1,echo=echo,**kw); b = old.Local(A,G,w,1,echo=echo,wake=0,shed=0,**kw); live([a,b],X,1,lambda i: (a.nap(1),b.nap(1))); x,y = [sorted(map(tuple,np.c_[o,w_].tolist())) for np,(o,w_) in ((new.np,m.look()) for m in (a,b))]; print('군더더기',echo,'거침' if kw else '깨끗함',(A,G,rule),'접점',len(x),'같음' if x == y else '다름')

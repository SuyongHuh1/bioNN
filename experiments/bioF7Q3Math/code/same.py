import sys,os; B=os.environ['B']; sys.path.insert(0,B+'/bioF7Q3Slow'); os.chdir(B+'/bioF7Q3Slow')
from world import *
for s in (1,2):
    for kw in (dict(),dict(name='zoo')):
        W=real(s,**kw) if kw else world(s); m=live(W,fair=1,rest=10); print(s,kw,[m.ask(a,g) for a,g,_ in W['Q']].__hash__ if 0 else hash(str([m.ask(a,g) for a,g,_ in W['Q']])), m.bits())

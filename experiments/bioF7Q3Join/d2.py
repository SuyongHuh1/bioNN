import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))
from join import *; from d1 import dev
j=dict(TAIL,own=2,readb=1); dev({'Vec 8':CIRC,'48 g.2':dict(j,gate=.2),'32 g.2':dict(j,gate=.2,D=32),'24 g.2':dict(j,gate=.2,D=24),'24 g.25':dict(j,gate=.25,D=24),'32 g.25':dict(j,gate=.25,D=32),'24 g.2 softer':dict(j,gate=.2,D=24,beta=.8),'32 g.2 softer':dict(j,gate=.2,D=32,beta=.8),'32 g.25, no chance':dict(j,gate=.25,D=32,pool=1,flush=0)},'Vec 8')

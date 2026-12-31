import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))
from join import *
def dev(S,base,D3=DEV[1:],nl=10,nm=6,ne=20):
    R=pool(life2,[(w,1480100+i,D3,S) for w in WORLD for i in range(nl)]+[(k,100+i,D3,S) for k in ('same','traits','face') for i in range(nm)]); print('-- eight worlds || made: unlived, exception, unheard',flush=True); show2(R,D3,S,base); E=pool(exam,[(8600+i,D3,S,(0,.2)) for i in range(ne)]); print('-- exception or change',flush=True); showexam(E,D3,S,(0,.2))
if __name__=='__main__':
    j=dict(TAIL,own=2); dev({'Vec 8':CIRC,'Join2':j,'24 cells':dict(j,D=24),'free 1.7':dict(j,free=1.7),'free .8':dict(j,free=.8),'lr .14':dict(j,lr=.14),'gate .2':dict(j,gate=.2),'sharper':dict(j,beta=1.5),'softer':dict(j,beta=.7)},'Vec 8')

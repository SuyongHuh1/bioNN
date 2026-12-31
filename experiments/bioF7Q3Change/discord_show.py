import json,sys,numpy as np; from pathlib import Path
def show(R):
    C=[tuple(x[0]) for x in R[0]]; names=list(R[0][0][1]['changed']); S=len(R)
    for rho in sorted({c[2] for c in C}):
        print('== companions differ with chance',rho)
        for x in names:
            I=[i for i,c in enumerate(C) if c[2]==rho]; g=lambda sc: np.array([[np.array(w[i][1][sc][x]) for i in I] for w in R],float); c,e,q=g('changed'),g('exception'),g('quiet'); b=c*e; W=b.mean((1,2)); print(f"  {x:36s} both {100*b.mean():5.1f} ± {196*W.std(ddof=1)/S**.5:4.1f} | changed {100*c.mean():5.1f} exception {100*e.mean():5.1f} quiet {100*q.mean():5.1f} | both by history "+' '.join(f'{C[i][0]}/{C[i][1]}:{100*b[:,j].mean():.0f}' for j,i in enumerate(I)))
if __name__=='__main__': show(json.loads(Path(__file__).with_name('discord.json').read_text()))

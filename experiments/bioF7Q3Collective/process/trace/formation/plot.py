"""Analytic normalized geometry plus independent noBB endpoints for d=0."""
from pathlib import Path
import sys
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle
import pandas as pd
import numpy as np

out=Path(sys.argv[1])
s=pd.read_csv(out/'audit-means.csv').query("mix=='noBB' and d==0").iloc[0]
r=pd.read_csv(out/'audit-rescue.csv').query('d==0')
counts=[s.joint,(r.k24==36).sum(),(r.balanced==36).sum()]
assert len(r)==256
ink='#152f45'
blue='#185a95'
teal='#007760'
orange='#a9471f'
mpl.rcParams.update({'font.size':10,'text.color':ink,'axes.labelcolor':ink,
    'xtick.color':ink,'ytick.color':ink,'axes.edgecolor':'#a7bac8',
    'svg.fonttype':'none','svg.hashsalt':'q3-formation'})
fig,axes=plt.subplots(1,3,figsize=(11.4,5.35))
fig.subplots_adjust(left=.075,right=.975,bottom=.24,top=.74,wspace=.19)
fig.text(.035,.923,'The paths stay put. The thresholds move.',fontsize=18,weight='bold')
fig.text(.035,.854,'Model geometry for repeated AB   /   Dashed lines mark the two running means',fontsize=11)
points=np.array([[0,0],[.25,.75],[1,1]])
mean=points.mean(axis=0)
last=1+(mean-1)*(31/32)**24
avg=[1+(mean-1)*(31/32)**6,last,mean+(last-mean)*(31/32)**96]
titles=['6 observations','24 observations','Then 96 balanced inputs']
for j,(ax,(a,b),title,n) in enumerate(zip(axes,avg,titles,counts)):
    ax.set_aspect('equal')
    ax.set(xlim=(-.11,1.11),ylim=(-.11,1.11),xticks=[0,.5,1],yticks=[0,.5,1])
    ax.set_xlabel('Fast group')
    if j==0:ax.set_ylabel('Slow group')
    ax.set_title(title,loc='left',pad=10,fontsize=11,weight='bold')
    ax.add_patch(Rectangle((-.11,-.11),a+.11,b+.11,color='#fbe9df' if j==1 else '#e6eef8',lw=0))
    ax.add_patch(Rectangle((-.11,b),a+.11,1.11-b,color='#d7f2ea',lw=0))
    ax.axvline(a,color='#506d80',lw=1.25,ls='--')
    ax.axhline(b,color='#506d80',lw=1.25,ls='--')
    colors=[orange,orange,ink] if j==1 else [blue,teal,ink]
    for i,((x,y),name,col) in enumerate(zip(points,['AA','BA','AB'],colors)):
        ax.scatter([x],[y],s=92,edgecolors='white',linewidths=1.3,c=col,zorder=4)
        off=[(10,0),(0,-15) if j==1 else (0,15),(-12,0)][i]
        ax.annotate(name,(x,y),xytext=off,textcoords='offset points',ha=['left','center','right'][i],
                    va='center',fontsize=10,weight='bold',color=col)
    ax.text(.5,-.305,f'{int(n)} / 256 seeds passed',ha='center',transform=ax.transAxes,
            fontsize=12,weight='bold',color=orange if j==1 else teal)
fig.text(.035,.035,'Points use relative coordinates and ideal mean exposure. Counts require all source, role and polarity cases at d=0.',size=9)
fig.savefig(out/'formation.svg',metadata={'Date':None})
if len(sys.argv)>2:fig.savefig(sys.argv[2],dpi=110)


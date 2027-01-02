"""Recreate the timing contrast and the cost of the gate, from aggregate CSV."""
import sys
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
p=Path(sys.argv[1])
t=pd.read_csv(p/'tm-effects.csv')
m=pd.read_csv(p/'tm-means.csv')
ink='#172f44';muted='#455e72';blue='#225390';teal='#007667';rust='#a44224'
mpl.rcParams.update({'font.size':10,'font.family':'DejaVu Sans','text.color':ink,
                     'axes.spines.top':False,'axes.spines.bottom':False,'axes.spines.left':False,
                     'axes.spines.right':False,'xtick.color':muted,'ytick.color':ink,
                     'svg.fonttype':'none','svg.hashsalt':'coupled-q3'})
fig,axs=plt.subplots(1,2,figsize=(12.0,5.6))
fig.subplots_adjust(left=.165,right=.965,bottom=.24,top=.71,wspace=.27)
fig.text(.035,.905,'When does the timing of a local write help?',fontsize=18,fontweight='bold')
fig.text(.035,.837,'Change in mean operation success, percentage points   /   256 matched seeds   /   AB, BA, AA at merge',color=muted,fontsize=11)
labels=['Regular visits','Random visits','Skipped or repeated time','Both irregular']
for j,(control,title) in enumerate([('tag','A   Actual gate vs. no gate'),('strat','B   Actual timing vs. matched shuffle')]):
    ax=axs[j]
    a=t[(t.model=='pulse')&(t.control==control)].set_index('env').loc[['grid','iid','clock','both']]
    ax.set_title(title,loc='left',color=ink,fontweight='bold',fontsize=12,pad=15)
    ax.set_yticks(np.arange(4),labels if j==0 else ['']*4)
    ax.set_ylim(3.57,-.57)
    ax.set_xlim((-68,68) if not j else (-15,18))
    ax.set_xticks([-60,-30,0,30,60] if not j else [-10,-5,0,5,10,15])
    ax.tick_params(length=0,pad=7)
    ax.grid(axis='x',color='#e5ebee',linewidth=.8)
    ax.axvline(0,color=ink,linewidth=1.0)
    for y,row in enumerate(a.itertuples()):
        x,l,h=100*np.array([row.result,row.resultL,row.resultH])
        color=teal if x>0 else rust
        ax.plot([l,h],[y,y],lw=3,color=color,solid_capstyle='round')
        ax.plot(x,y,'o',ms=8,mfc=color,mec='white',mew=1)
        off=2.3 if not j else .52
        ax.text(h+off if x>0 else l-off,y,f'{x:+.1f}',va='center',ha='left' if x>0 else 'right',color=color,fontweight='bold')
fig.text(.035,.101,'Lines show paired 95% bootstrap intervals. The panels use different scales. Positive values favor the actual gate.',fontsize=10,color=muted)
fig.text(.035,.046,'The shuffle preserves the number of admitted writes per branch and change bit. Mean success uses 36 cases per seed.',fontsize=10,color=muted)
fig.savefig(p/'summary.svg',metadata={'Date':None})
if len(sys.argv)>2:fig.savefig(sys.argv[2],dpi=110)

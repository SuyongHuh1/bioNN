"""Rebuild a two-panel plot of measurements, restricted to the prior-arm comparison."""
from pathlib import Path
import sys
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'Q3overlap','font.size':10,
                     'font.family':'DejaVu Sans','axes.edgecolor':'#c6d4dc','text.color':'#182f45',
                     'axes.labelcolor':'#335266','xtick.color':'#335266','ytick.color':'#335266'})
out=Path(sys.argv[1])
fig,axs=plt.subplots(1,2,figsize=(10,4.35))
fig.subplots_adjust(top=.76,bottom=.23,left=.08,right=.975,wspace=.24)
fig.text(.035,.9,'Which memories change after repeated writes to A?',weight='bold',size=16)
fig.text(.035,.836,'Three distinct F outputs  /  A–B–C  /  d = 0  /  256 seeds per panel',color='#52718b')
teal='#00786b';red='#bf432d';navy='#294e8d'
def dots(ax,s,col,label,color,marker):
    ax.plot(s.k,s[col],color=color,lw=2.3,marker=marker,ms=5,label=label)
a=pd.read_csv(out/'means.csv').query('arm=="prior" and d==0 and chain==1').sort_values('k')
dots(axs[0],a,'direct','B changes (direct)',teal,'o')
dots(axs[0],a,'spill','C changes (indirect)',red,'s')
b=pd.read_csv(out/'test2-means.csv').query('d==0 and reps==32 and k<=6')
for mode,label,c,m in [('prior','Shared bias',red,'o'),('off','Bias removed',navy,'s')]:
    dots(axs[1],b[b.arm==mode].sort_values('k'),'spill',label,c,m)
for ax,title in zip(axs,['1   Direct and indirect transfer','2   Indirect transfer in a new sample']):
    ax.set_title(title,loc='left',size=11,weight='bold',pad=10)
    ax.set_ylim(-.055,1.055);ax.set_xticks(range(7));ax.set_yticks([0,.25,.5,.75,1])
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.spines[['top','right']].set_visible(False)
    ax.grid(axis='y',color='#dfe9ef');ax.set_axisbelow(True)
    ax.legend(frameon=False,loc='upper left',bbox_to_anchor=(-.04,-.21),ncol=2,fontsize=9)
    ax.set_xlabel('New observations at A')
fig.text(.035,.018,'Fraction of endpoint trials completing the new answer and all continuations. Lines connect sampled points.',size=8.8,color='#52718b')
fig.savefig(out/'curve.svg',metadata={'Date':None})


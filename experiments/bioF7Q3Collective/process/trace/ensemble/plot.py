"""Render the preregistered chain prediction and observations at k=6."""
from pathlib import Path
import sys
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np
import pandas as pd

out=Path(sys.argv[1])
v=pd.read_csv(out/'width-means.csv').query("chain==1 and arm=='prior' and k==6")
a,b=[v[v.d==d].sort_values('r') for d in [0,1]]
r=np.arange(13)
assert (r==a.r.values).all() and (r==b.r.values).all()
beta=49/64
E=1+beta*(12+r)
M=1+beta*(12+2*r)
D=1+2*beta*r
X=1+beta*r
direct=2*(1-(1-M/32)**6)*D/M-1
safe=1-2*(1-(1-E/32)**6)*X/E
blue='#18568a'
teal='#007663'
red='#b24828'
ink='#172d43'
mpl.rcParams.update({'font.size':10,'text.color':ink,'axes.labelcolor':ink,
    'xtick.color':ink,'ytick.color':ink,'axes.spines.top':False,
    'axes.spines.right':False,'axes.edgecolor':'#b7c5d0',
    'svg.fonttype':'none','svg.hashsalt':'q3-width'})
fig,(l,h)=plt.subplots(1,2,figsize=(11,4.7))
fig.subplots_adjust(left=.07,bottom=.16,right=.975,top=.77,wspace=.26)
fig.text(.035,.924,'How much of each branch can be shared?',size=16,weight='bold')
fig.text(.035,.855,'Three paths distinguished by prior outcomes   /   A–B–C   /   Six observations of one change',size=11)
for ax in (l,h):
    ax.set_xlim(-.35,12.35)
    ax.set_xticks(r)
    ax.set_xlabel('Shared contacts per branch  (out of 12)',labelpad=8)
    ax.set_axisbelow(True)
    ax.grid(axis='y',color='#e0e6eb')
    ax.axvspan(5.5,10.5,alpha=.85,color='#dbf1e9',lw=0,zorder=0)
l.set_title('A    Both predicted margins must be positive',fontsize=11,loc='left',weight='bold',pad=10)
l.axhline(0,lw=1.1,color=ink)
l.plot(r,direct,color=blue,lw=2,label='B changes A and C')
l.plot(r,safe,color=red,lw=2,label='A leaves C unchanged')
l.scatter(r,a.worstMedian,color=ink,s=18,zorder=4,label='Observed worst margin, median (d=0)')
l.set_ylim(-.9,.93)
l.legend(loc='lower right',fontsize=9,framealpha=.96,edgecolor='none')
h.set_title('B    Fraction of seeds passing all 36 cases',fontsize=11,loc='left',weight='bold',pad=10)
h.set_ylim(-.07,1.1)
h.yaxis.set_major_formatter(PercentFormatter(1,decimals=0))
h.axhline(.8,ls='--',lw=1,color='#697d8e')
h.text(.08,.835,'80% criterion',fontsize=9)
for z,c,o,t,m in [(a,blue,-.1,'d=0   At merge','o'),(b,teal,.1,'d=1   One step later','^')]:
    h.errorbar(r+o,z.N/256,yerr=np.maximum([z.N/256-z.lo,z.hi-z.N/256],0),
               color=c,ls='',marker=m,ms=5.5,capsize=2.5,label=t)
h.legend(loc='center left',fontsize=9,edgecolor='none')
h.text(8,.47,'6 to 10',ha='center',weight='bold',color=teal,fontsize=14)
h.text(8,.38,'predicted range',ha='center',fontsize=9,color=teal)
fig.savefig(out/'width.svg',metadata={'Date':None})
if len(sys.argv)>2:
    fig.savefig(sys.argv[2],dpi=110)


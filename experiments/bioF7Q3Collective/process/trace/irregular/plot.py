from pathlib import Path
import sys
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.patches import Patch
import numpy as np
import pandas as pd
p=Path(sys.argv[1])
f=pd.read_csv(p/'means.csv').query("d==0 and mix=='noBB' and k==24").set_index('law')
o=pd.read_csv(p/'or-means.csv').set_index('arm')
ink='#19314a';blue='#245b91';teal='#00745d';red='#be4c2a'
mpl.rcParams.update({'font.size':10,'text.color':ink,'axes.labelcolor':ink,
    'xtick.color':ink,'ytick.color':ink,'axes.spines.top':False,'axes.spines.left':False,
    'axes.spines.right':False,'axes.edgecolor':'#abb9c6',
    'svg.fonttype':'none','svg.hashsalt':'q3-irregular-2027'})
fig,axs=plt.subplots(1,2,figsize=(12.5,5.7))
fig.subplots_adjust(top=.68,bottom=.20,left=.137,right=.963,wspace=.55)
fig.text(.035,.926,'How reliably can a past relation be used?',fontsize=18,weight='bold')
fig.text(.035,.855,'AB, BA, AA at merge    /    256 seeds per condition    /    All roles, histories, edit sources and continuations required',fontsize=11)
def panel(ax,title,names,values,colors,leg):
    y=np.arange(len(names))
    ax.set_title(title,loc='left',fontsize=12,weight='bold',pad=29)
    ax.set_axisbelow(True)
    ax.grid(axis='x',color='#dee5ea')
    ax.set_xticks([0,64,128,192,256])
    ax.set_xlim(0,296)
    ax.set_yticks(y,names);ax.invert_yaxis();ax.tick_params(axis='y',length=0,pad=8)
    ax.set_xlabel('Seeds passing the test',labelpad=8)
    for j,(v,col) in enumerate(zip(values,colors)):
        mid=y+(j-.5)*.34
        ax.barh(mid,v,height=.29,color=col)
        for pos,n in zip(mid,v):
            ax.text(n+5,pos,str(n),color=col,ha='left',va='center',weight='bold',size=9)
    ax.legend(handles=[Patch(color=c,label=s) for c,s in zip(colors,leg)],loc='lower left',bbox_to_anchor=(-.02,1.012),frameon=False,ncol=2,fontsize=9,borderpad=0,columnspacing=1.2,handlelength=1.1)
a=f.loc[['iid','burst','skew','mix','idle']]
panel(axs[0],'A    Recall after 24 edits',['Independent','Clustered','Skewed','Skewed clusters','No input'],[a.ever,a.success],[blue,teal],['At least once','All final 128 steps'])
b=o.loc[['grid','shuffled','iid','burst','mix']]
panel(axs[1],'B    Learning with ideal path labels',['Regular','Counts matched','Independent','Clustered','Skewed clusters'],[b.op,b.fixedOp],[red,blue],['Learn the links','Links supplied'])
fig.text(.035,.053,'A uses input without new G outcomes. B uses evaluator-supplied path labels. Neither panel measures internally generated replay.',fontsize=9)
fig.savefig(p/'summary.svg',metadata={'Date':None})
if len(sys.argv)>2:fig.savefig(sys.argv[2],dpi=110)


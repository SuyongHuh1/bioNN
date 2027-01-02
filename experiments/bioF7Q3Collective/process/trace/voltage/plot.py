"""Only use quartile counts in the public behavior summary."""
from pathlib import Path
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
lines=(root/'behavior.txt').read_text().splitlines()
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Noto Sans CJK KR','Noto Sans CJK JP','DejaVu Sans'],
                     'svg.fonttype':'none','svg.hashsalt':'q3-transfer','font.size':11,
                     'text.color':'#162F43','xtick.color':'#425D71','ytick.color':'#425D71'})
fig,axes=plt.subplots(1,2,figsize=(11,4.8))
fig.subplots_adjust(left=.073,right=.97,bottom=.22,top=.69,wspace=.18)
fig.text(.055,.886,'첫 쓰기 차이가 클 때, 다음 선택은 어느 방향으로 바뀌었나',fontsize=19,weight='bold')
fig.text(.055,.786,'같은 경로에서 경험만 달리 학습한 두 회로의 F 기호를 일치시킨 비교',fontsize=11.5,color='#425D71')
for ax,key,title in zip(axes,('flip','order'),('한 사건 반전','배우지 않은 두 사건 순서')):
    j=lines.index(key)+5
    q=np.array([list(map(int,l.split())) for l in lines[j:j+4]])
    assert np.all(q[:,1]==q[0,1]) and np.all(q[:,2]==q[:,3]+q[:,4])
    ax.set_axisbelow(True)
    for s in ax.spines.values():s.set_visible(False)
    ax.set_title(title+'  ·  구간당 {:,}건'.format(q[0,1]),loc='left',fontsize=12,pad=10)
    ax.grid(axis='y',color='#d9e3ea')
    ax.set_ylim(0,3.05)
    ax.set_yticks([0,1,2,3],['0','1%','2%','3%'])
    ax.set_xticks(range(4),['1 (작음)','2','3','4 (큼)'])
    ax.tick_params(length=0,pad=6)
    for k,(color,label) in enumerate([('#087c77','정답 방향'),('#b65b25','반대 방향')]):
        bars=ax.bar(np.arange(4)+(.36*k-.18),q[:,k+3]/q[:,1]*100,.33,color=color,label=label)
        ax.bar_label(bars,fmt='%.2f',fontsize=9,padding=3,color=color)
fig.legend(*axes[0].get_legend_handles_labels(),loc='upper right',bbox_to_anchor=(.98,.865),ncol=2,frameon=False,handlelength=1)
fig.text(.055,.056,'가로축은 첫 쓰기 차이의 사분위 구간이다. 각 막대는 그 구간 전체 비교 중 해당 방향으로 선택이 바뀐 비율이다.',fontsize=10,color='#425D71')
fig.savefig(root/'direction.svg',metadata={'Date':None})
svg=root/'direction.svg'
svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
if __name__=='__main__':
    import sys
    if len(sys.argv)>1:fig.savefig(sys.argv[1],dpi=95)

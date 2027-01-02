"""Render only the public aggregate. An SVG has selectable labels."""
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import sys

here=Path(__file__).resolve().parent
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Noto Sans CJK KR','Noto Sans CJK JP','DejaVu Sans'],
    'svg.fonttype':'none','svg.hashsalt':'q3rec','font.size':12,'text.color':'#192E40',
    'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
    'axes.edgecolor':'#8495A5','xtick.color':'#40586B','ytick.color':'#40586B'})
d,ok,rev,rest,_,_,df,dg,dz=np.loadtxt(here/'probe.txt',skiprows=2,max_rows=33).T
assert np.array_equal(d,np.arange(33)) and np.all(ok+rev+rest==256)
fig,(upper,lower)=plt.subplots(2,1,figsize=(11.8,6.15),sharex=True,gridspec_kw={'height_ratios':[1,1.6]})
fig.subplots_adjust(top=.82,bottom=.15,left=.09,right=.96,hspace=.52)
fig.text(.088,.935,'남아 있는 이력과 실제로 읽힌 답',weight='bold',fontsize=20)
fig.text(.088,.876,'교차결합 R   /   추가 단계 0에서만 학습한 뒤 판독 고정   /   256개 시드',color='#496477')
for a in [upper,lower]:
    a.set_xlim(-.7,32.7)
    a.tick_params(length=0,pad=6)
    a.grid(axis='y',color='#DAE3EB',lw=.85)
    a.set_axisbelow(True)
    a.axvspan(6.55,9.45,facecolor='#EBF1F6',zorder=-2)
upper.set_title('두 경로 사이의 전하 거리  ·  중앙값',fontsize=13,loc='left',pad=9)
upper.set_yticks([0,1,2,3])
upper.set_ylim(0,3.16)
upper.plot(d,dz,'o-',color='#254C74',markersize=4,lw=2.3)
upper.annotate('8단계에도 거리 1.29 유지',xy=(8,dz[8]),xytext=(11.4,2.2),
               arrowprops={'arrowstyle':'->','color':'#40586B'},fontsize=11)
lower.set_title('연산과 학습 결과가 두 경로에서 모두 일치한 비율',fontsize=13,loc='left',pad=10)
lower.bar(d,ok/2.56,color='#087D79',width=.72,label='정방향')
lower.bar(d,rev/2.56,bottom=ok/2.56,color='#CA582D',width=.72,label='두 답 모두 반전')
lower.set_ylim(0,108)
lower.set_yticks([0,25,50,75,100],['0%','25%','50%','75%','100%'])
lower.legend(loc='upper right',frameon=False,ncol=2,bbox_to_anchor=(1,1.30),handlelength=1.2,handletextpad=.5)
lower.set_xticks(np.arange(0,33,2))
lower.set_xlabel('공통 명령 M의 추가 횟수',labelpad=6)
fig.text(.09,.025,'빈 부분은 두 기준 모두 미충족. 반전은 사후 진단이며 정답으로 세지 않았다.',fontsize=10.5,color='#496477')
dest=Path(sys.argv[1])
fig.savefig(dest,metadata={'Date':None} if dest.suffix=='.svg' else None)
if dest.suffix=='.svg':
    dest.write_text('\n'.join(line.rstrip() for line in dest.read_text().splitlines())+'\n')

"""Public aggregates only. Use fixed font fallback on systems with CJK support."""
import sys
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

root=Path(__file__).resolve().parent
lines=(root/'repeat.txt').read_text().splitlines()
profile={s.split()[0]:np.array(list(map(int,lines[j+5].split()[2:])))/2.56
         for j,s in enumerate(lines) if s.endswith('N 256 percent and success counts')}
assert all(len(a)==33 for a in profile.values())
text=(root/'analysis.txt').read_text().splitlines()
bars=[s.split() for s in text if s.startswith(('moveU ','moveV ')) and 'before' in s]
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Noto Sans CJK KR','Noto Sans CJK JP','DejaVu Sans'],
    'svg.fonttype':'none','svg.hashsalt':'modes','font.size':12,'text.color':'#182E42',
    'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
    'axes.edgecolor':'#91A2AB','xtick.color':'#41546A','ytick.color':'#41546A'})
fig,(ax,b)=plt.subplots(1,2,figsize=(12,5),gridspec_kw={'width_ratios':[1.6,1]})
fig.subplots_adjust(left=.075,right=.97,top=.72,bottom=.24,wspace=.24)
fig.text(.075,.90,'같은 사건이 반복될 때와 중간 사건이 바뀔 때',fontsize=20,weight='bold')
fig.text(.075,.82,'두 이력에서 다음 연산과 새로 배운 답을 모두 맞힌 비율',color='#405E70')
colors={'A':'#B05625','T':'#007471','R':'#7C8B9B'}
for a in [ax,b]:
    a.grid(axis='y',color='#DCE3EA',linewidth=.85)
    a.set_axisbelow(True)
    a.set_ylim(0,108)
    a.set_yticks([0,25,50,75,100],['0%','25%','50%','75%','100%'])
    a.tick_params(length=0,pad=5)
ax.set_title('공통 명령 M의 추가 횟수  ·  별도 검증 256개 시드',loc='left',fontsize=12.3)
ax.set_xlim(-.6,32.6)
ax.set_xticks(range(0,33,4))
for k in 'RAT':
    ax.plot(profile[k],color=colors[k],marker='o',markersize=3.5,lw=2.1,label=k)
ax.legend(ncol=3,loc='upper right',bbox_to_anchor=(1,.96),frameon=True,edgecolor='none',framealpha=1,columnspacing=1.1,handlelength=1.5)
b.set_title('8단계에서 한 번 우회  ·  별도 진단',loc='left',fontsize=12.3)
for i,line in enumerate(bars):
    op,k,n,_,_,_,before,after=line[:8]
    values=np.array([int(before),int(after)])/int(n)*100
    x=(i//2)*3+(i%2)*1.04
    for j,point in enumerate(values):
        xx=x+(.21 if j else -.21)
        b.bar(xx,point,width=.37,color=colors[k],alpha=1 if j else .32)
        b.text(xx,point+2,str(int(round(point))),ha='center',fontsize=10)
b.set_xticks([0,1.04,3,4.04],['A','T','A','T'])
b.set_xlim(-.68,4.69)
for x,s in [(.52,'이동 U  (188개)'),(3.52,'이동 V  (186개)')]:
    b.text(x,-22,s,ha='center',fontsize=11)
fig.text(.073,.065,'오른쪽은 실제로 다른 기호를 거친 시드만 짝지어 비교했다. 연한 막대는 원래 경로, 진한 막대는 우회 경로다.',fontsize=11,color='#41546A')
out=Path(sys.argv[1])
fig.savefig(out,metadata={'Date':None} if out.suffix=='.svg' else None)
if out.suffix=='.svg':
    out.write_text('\n'.join(line.rstrip() for line in out.read_text().splitlines())+'\n')

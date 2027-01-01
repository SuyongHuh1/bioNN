"""전체 회로도. 부품과 값은 ../spice2/real.py의 것. python3 schematic.py ko|en 저장할파일.png"""
import sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.font_manager as fm, schemdraw, schemdraw.elements as e
LANG,OUT=sys.argv[1],sys.argv[2]; T=lambda ko,en: ko if LANG=='ko' else en
plt.rcParams.update({'font.family':'Noto Sans CJK JP' if LANG=='ko' else 'DejaVu Sans','mathtext.fontset':'dejavusans','axes.unicode_minus':False,'svg.fonttype':'none'})
F=plt.rcParams['font.family'][0]; schemdraw.config(fontsize=8,lw=1.0,font=F,unit=1.6)
B,R,G='#0B5FA5','#B3400A','#555555'
fig,ax=plt.subplots(3,2,figsize=(10,12.4)); ax=ax.ravel()
DR=[]; CUR=[0]
def panel(i,t):
    CUR[0]=i; ax[i].set_axis_off(); ax[i].set_title(t,loc='left',fontsize=10); ax[i].text(-.02,1.03,'abcdef'[i],transform=ax[i].transAxes,fontsize=13,fontweight='bold',ha='right',va='bottom'); DR.append(schemdraw.Drawing(canvas=ax[i],show=False)); return DR[-1]
def memr(d,at,to,lab=None,loc='top',c=B): x=d.add(e.Memristor().at(at).to(to).scale(.55).color(c)); (x.label(lab,loc,fontsize=7.5,ofst=.12) if lab else 0); return x
def dot(d,p): d.add(e.Dot(radius=.055).at(p))
def line(d,*P,c='black',ls='-'):
    for a,b in zip(P,P[1:]): d.add(e.Line().at(a).to(b).color(c).linestyle(ls))
def txt(d,p,s,fs=8,c='black',ha='center',va='center'): ax[CUR[0]].text(p[0],p[1],s,fontsize=fs,color=c,ha=ha,va=va,zorder=9,linespacing=1.25)
def box(d,p,w,h,s,fc='#F2F4F7',fs=8):
    d.add(e.Rect(corner1=(0,0),corner2=(w,h),fill=fc,lw=1).at(p).theta(0)); txt(d,(p[0]+w/2,p[1]+h/2),s,fs)
def npn(d,at,flip=False): q=e.BjtNpn(circle=False).theta(0).anchor('base').at(at).scale(.8); return d.add(q.flip() if False else (q.reverse() if flip else q))
def pnp(d,at,flip=False): q=e.BjtPnp(circle=False).theta(0).anchor('base').at(at).scale(.8); return d.add(q.reverse() if flip else q)
def opa(d,at): return d.add(e.Opamp(leads=False).theta(0).anchor('in1').at(at).scale(.55))
def gnd(d,p): d.add(e.Ground().at(p).scale(.6))
def vdd(d,p,s): d.add(e.Vdd().at(p).label(s,fontsize=7).scale(.6))
def isrc(d,a,b,s,loc='top',r=.27):      # 전류는 a에서 b로
    import math; L=math.dist(a,b); u=((b[0]-a[0])/L,(b[1]-a[1])/L); m=((a[0]+b[0])/2,(a[1]+b[1])/2); P=lambda k: (m[0]+u[0]*k,m[1]+u[1]*k); line(d,a,P(-r)); line(d,P(r),b); ax[CUR[0]].add_patch(plt.Circle(m,r,fc='white',ec='black',lw=1,zorder=3)); ax[CUR[0]].annotate('',xy=P(.2),xytext=P(-.2),arrowprops=dict(arrowstyle='-|>',lw=1,color='black',shrinkA=0,shrinkB=0,mutation_scale=7),zorder=4); txt(d,(m[0]+r+.1,m[1]),s,7.5,ha='left')
def g2(d,o,pin='in2'): p=getattr(o,pin); line(d,p,(p[0]-.22,p[1]),(p[0]-.22,p[1]-.25)); gnd(d,(p[0]-.22,p[1]-.25))
# a 전체
d=panel(0,T('읽고, 견주고, 모으고, 쓰는 한 바퀴','One loop: read, compare, gather, write'))
box(d,(0,6.1),2.5,1.3,T('단서 줄 $a$\n(0.1 V)','cue line $a$\n(0.1 V)'),'#E4EEF8'); box(d,(3.7,6.1),2.6,1.3,T('세포 6개\n$u_d$','6 cells\n$u_d$'),'#E4EEF8'); box(d,(7.5,6.1),2.6,1.3,T('답 줄 4개\n$x_v$','4 answer lines\n$x_v$'),'#E4EEF8')
box(d,(3.7,3.9),2.6,1.2,T('직접 접점 $c_{agv}$','own contact $c_{agv}$'),'#FBE9DF'); box(d,(7.5,3.9),2.6,1.2,T('b. 틀린 만큼\n$e_v$','b. error\n$e_v$'),'#FFFFFF'); box(d,(0,3.9),2.5,1.2,T('e. 접점 읽기와\n비우기 판단','e. contact read,\nrelease'),'#FFFFFF')
box(d,(7.5,1.6),2.6,1.2,T('c. 곱셈기 30개\n$e_v\\times u_d$','c. 30 multipliers\n$e_v\\times u_d$'),'#FFFFFF'); box(d,(3.7,1.6),2.6,1.2,T('축전기 $q$\n(0.1 V = 1펄스)','capacitors $q$\n(0.1 V = 1 pulse)'),'#FFFFFF'); box(d,(0,1.6),2.5,1.2,T('f. 쓰기: 두 펄스,\n또는 확률로 하나','f. write 2 pulses,\nor 1 by chance'),'#FFFFFF')
box(d,(0,-.3),10.1,.9,T('코드(FPGA): 켤 줄과 차례, 난수, 논리','FPGA: line select, order, random numbers, logic'),'#EEEEEE')
def arr(a,b,c='black',s=None,p=None,ls='-'):
    d.add(e.Line(arrow='->',arrowwidth=.18,arrowlength=.25).at(a).to(b).color(c).linestyle(ls)); (txt(d,p,s,7.5,c) if s else 0)
arr((2.5,6.75),(3.7,6.75),B,'$u$',(3.1,7.1)); arr((6.3,6.75),(7.5,6.75),B,'$W$',(6.9,7.1)); arr((8.8,6.1),(8.8,5.1)); arr((6.3,4.5),(7.5,4.5),R,T('온 답','came'),(6.9,4.82)); arr((3.7,4.3),(2.5,4.3)); arr((2.5,4.75),(3.7,4.75),R,T('비움','empty'),(3.1,5.03)); arr((8.8,3.9),(8.8,2.8)); arr((7.5,2.2),(6.3,2.2)); arr((3.7,2.2),(2.5,2.2))
line(d,(0,2.2),(-.7,2.2),(-.7,8.1),(6.9,8.1),c=R); arr((6.9,8.1),(6.9,7.35),R); arr((3.1,8.1),(3.1,7.35),R); txt(d,(1.5,8.4),T('접점을 한 펄스씩 바꾼다','change contacts one pulse at a time'),7.5,R)

txt(d,(5.05,1.1),T('$u$를 고칠 양은 $e_v$를 $W$에 거꾸로 걸어 세포 쪽에서 읽는다','to change $u$, drive $W$ backwards with $e_v$ and read at the cells'),7.5,G)

# b 틀린 만큼
d=panel(1,T('틀린 만큼: 트랜지스터 넷이 전류 하나를 나눈다','Error: four transistors share one current'))
xs=[1.2,3.2,5.2,7.2]
for v,x in enumerate(xs):
    q=npn(d,(x,2.0)); txt(d,(x-.18,2.0),f'$x_{v+1}$',8,B,'right'); E_=q.emitter; C_=q.collector; line(d,E_,(E_[0],1.1)); 
    if v<3: line(d,C_,(C_[0],3.0)); txt(d,(C_[0],3.25),T('(같은 거울)','(same mirror)'),6.5,G)
    else: cx=C_[0]
line(d,(xs[0]+.53 if False else E_[0]-6,1.1),(E_[0],1.1)); m=E_[0]-3; dot(d,(m,1.1)); isrc(d,(m,1.1),(m,-.35),'$I_B\\,z$','bottom'); txt(d,(m+.4,.0),T('d에서 온다','from d'),7,G,'left'); txt(d,(m,-.6),'−3.5 V',7)
p1=pnp(d,(cx+.55,4.0),True); p2=pnp(d,(cx+1.15,4.0)); line(d,p1.base,p2.base); line(d,p1.collector,(p1.collector[0],3.0),(cx,3.0),(cx,C_[1])); line(d,(p1.collector[0],3.45),(cx+.85,3.45),(cx+.85,4.0)); dot(d,(p1.collector[0],3.45)); dot(d,(cx+.85,4.0)); vdd(d,p1.emitter,'+5 V'); vdd(d,p2.emitter,'+5 V')
n=(p2.collector[0],2.6); line(d,p2.collector,n); dot(d,n); txt(d,(n[0]-.1,2.95),T('말한 것 $I_Bz\\,p_v$','said $I_Bz\\,p_v$'),6.5,'black','right')
d.add(e.Switch().at(n).to((n[0],1.5)).scale(.6)); isrc(d,(n[0],1.5),(n[0],.2),'$I_B\\,z$','bottom'); txt(d,(n[0]+.25,2.05),T('온 답 $y_v$','came $y_v$'),7,R,'left'); txt(d,(n[0],-.05),'−3.5 V',7)
o=opa(d,(n[0]+1.6,2.6)); line(d,n,o.in1); g2(d,o); line(d,(n[0]+1.3,2.6),(n[0]+1.3,3.6)); dot(d,(n[0]+1.3,2.6)); oy=o.out; d.add(e.Resistor().at((n[0]+1.3,3.6)).to((oy[0]+.25,3.6)).scale(.6).label('10 kΩ',fontsize=7)); line(d,(oy[0]+.25,3.6),(oy[0]+.25,oy[1]),oy); line(d,(oy[0]+.25,oy[1]),(oy[0]+.7,oy[1])); dot(d,(oy[0]+.25,oy[1])); txt(d,(oy[0]+.8,oy[1]),'$e_v$',9,B,'left')
txt(d,(4.6,5.35),T('$p_v=\\mathrm{softmax}(x_v)$,  1 = 26 mV','$p_v=\\mathrm{softmax}(x_v)$,  1 = 26 mV'),8)

# c 곱셈기
d=panel(2,T('곱셈기: 전류의 세기 × 켜진 시간','Multiplier: current × on-time'))
a=npn(d,(1.6,2.6)); b=npn(d,(4.2,2.6),True); t=((a.emitter[0]+b.emitter[0])/2,1.75); line(d,a.emitter,(a.emitter[0],1.75),(b.emitter[0],1.75),b.emitter); dot(d,t)
d.add(e.Resistor().at((0,2.6)).to((1.2,2.6)).scale(.6).label('3 kΩ',fontsize=7)); line(d,(1.2,2.6),a.base); dot(d,(1.2,2.6)); d.add(e.Resistor().at((1.2,2.6)).to((1.2,1.3)).scale(.6).label('1 kΩ','bottom',fontsize=7)); gnd(d,(1.2,1.3)); txt(d,(-.1,2.6),'$e_v$',9,B,'right'); line(d,b.base,(4.6,2.6)); gnd(d,(4.6,2.6))
p=pnp(d,((a.collector[0]+b.collector[0])/2-.35,4.2),True); r=pnp(d,((a.collector[0]+b.collector[0])/2+.35,4.2)); line(d,p.base,r.base); line(d,p.collector,(a.collector[0],p.collector[1]),a.collector); line(d,r.collector,(b.collector[0],r.collector[1]),b.collector); mm=((p.base[0]+r.base[0])/2,4.2); line(d,mm,(mm[0],3.5),(a.collector[0],3.5)); dot(d,mm); dot(d,(a.collector[0],3.5)); vdd(d,p.emitter,'+1.5 V'); vdd(d,r.emitter,'+1.5 V')
d.add(e.Switch().at(t).to((t[0],.85)).scale(.6)); isrc(d,(t[0],.85),(t[0],-.35),'90 nA','bottom'); txt(d,(t[0],-.6),'−5 V',7)
O=(b.collector[0],3.3); dot(d,O); line(d,O,(7.0,3.3)); dot(d,(5.6,3.3)); d.add(e.Capacitor().at((7.0,3.3)).to((7.0,2.0)).scale(.7).label('10 pF','bottom',fontsize=7.5)); gnd(d,(7.0,2.0)); txt(d,(7.0,3.6),'$q$',9,B); 
d.add(e.Switch().at((5.6,3.3)).to((5.6,4.3)).scale(.6)); txt(d,(5.95,3.85),'0.36 µs',7,'black','left'); dot(d,(5.6,4.3)); memr(d,(5.6,4.3),(4.9,5.3)); memr(d,(5.6,4.3),(6.5,5.3)); txt(d,(4.75,5.5),T('P ← $-0.3z$ V','P ← $-0.3z$ V'),7,B); txt(d,(6.9,5.5),T('M ← $+0.3z$ V','M ← $+0.3z$ V'),7,B); txt(d,(7.15,4.75),T('조금씩 줄이기','decay'),7.5,G,'left')
c=d.add(e.Opamp(leads=False).theta(0).anchor('in2').at((7.0,.0)).scale(.55)); 
txt(d,(6.85,.0),T('세포 $u_d$','cell $u_d$'),8,B,'right'); line(d,c.in1,(6.95,c.in1[1])); txt(d,(6.85,c.in1[1]),T('경사 0→0.1 V, 100 µs','ramp 0→0.1 V, 100 µs'),7,'black','right')
line(d,c.out,(c.out[0]+.3,c.out[1]),(c.out[0]+.3,-.9),(4.25,-.9),(4.25,1.25),c=R); d.add(e.Line(arrow='->',arrowwidth=.15,arrowlength=.2).at((4.25,1.25)).to((t[0]+.3,1.25)).color(R)); txt(d,(5.6,-1.15),T('켜진 시간 ∝ $u_d$','on-time ∝ $u_d$'),7.5,R)

# d 흔적의 비
d=panel(3,T('옛 경험의 무게: $z$ = 제 흔적 / 가장 새 흔적','Weight of older experience: $z$ = own trace / newest trace'))
q1=npn(d,(1.5,1.2),True); line(d,q1.collector,(q1.collector[0],2.2)); line(d,(q1.collector[0],1.95),(1.75,1.95),(1.75,1.2),q1.base); dot(d,(q1.collector[0],1.95)); isrc(d,(q1.collector[0],3.6),(q1.collector[0],2.2),T('$I_B\\,t_a$','$I_B\\,t_a$'),'bottom'); vdd(d,(q1.collector[0],3.6),'+5 V')
q2=npn(d,(3.1,1.95)); line(d,(1.75,1.95),q2.base); dot(d,(1.75,1.95)); line(d,q2.collector,(q2.collector[0],3.0)); vdd(d,(q2.collector[0],3.0),'+5 V'); n2=(q2.emitter[0],1.0); line(d,q2.emitter,n2); dot(d,n2); isrc(d,n2,(n2[0],-.5),'$I_B(t_{max}+1)$','bottom'); txt(d,(n2[0],-.75),'−5 V',7)
q3=npn(d,(5.5,1.95),True); line(d,q3.emitter,(q3.emitter[0],1.0),n2); n3=(q3.collector[0],2.7); line(d,q3.collector,n3); line(d,n3,(5.75,2.7),(5.75,1.95),q3.base); dot(d,n3); isrc(d,(n3[0],4.1),n3,'$I_B$','bottom'); vdd(d,(n3[0],4.1),'+5 V')
q4=npn(d,(7.3,1.95)); line(d,(5.75,2.7),(6.9,2.7),(6.9,1.95),q4.base); dot(d,(5.75,2.7)); line(d,q4.emitter,(q4.emitter[0],.75)); txt(d,(q4.emitter[0],.5),'−3.5 V',7); txt(d,(q1.emitter[0],q1.emitter[1]-.25),'−3.5 V',7); d.add(e.Line(arrow='<-',arrowwidth=.15,arrowlength=.2).at(q4.collector).to((q4.collector[0],3.4))); txt(d,(q4.collector[0],3.75),'$I_B\\,z=I_B\\,t_a/t_{max}$',8,B)
for k,x in enumerate((1.0,3.7)):
    o=d.add(e.Opamp(leads=False).theta(0).anchor('in2').at((x,5.3)).scale(.5)); txt(d,(x-.1,5.3),('$t_1$','$t_6$')[k],8,B,'right'); D_=d.add(e.Diode().at(o.out).to((o.out[0]+.8,o.out[1])).scale(.5)); line(d,D_.end,(D_.end[0],6.35)); dot(d,(D_.end[0],6.35)); line(d,o.in1,(x-.0,6.35),(D_.end[0],6.35)) if k==9 else line(d,o.in1,(o.in1[0],6.35),(D_.end[0],6.35)); last=D_.end[0]
line(d,(1.0,6.35),(7.0,6.35)); txt(d,(7.1,6.35),'$t_{max}$',9,B,'left'); txt(d,(3.05,5.3),'···',10); txt(d,(5.75,5.5),T('흔적 $t$: 100 pF,\n쉴 때마다 10% 샌다','trace $t$: 100 pF,\nleaks 10% per rest'),7.5,G,'left')

# e 접점 읽기와 비우기
d=panel(4,T('직접 접점: 읽기, 그리고 비울지 정하기','Own contact: read it, decide whether to empty it'))
memr(d,(.2,5.1),(1.9,5.1),'$c_{agv}$'); txt(d,(.05,5.1),'−0.1 V',7.5,'black','right'); o=opa(d,(2.4,5.1)); line(d,(1.9,5.1),o.in1); g2(d,o); dot(d,(2.1,5.1)); line(d,(2.1,5.1),(2.1,6.0)); d.add(e.Resistor().at((2.1,6.0)).to((o.out[0]+.25,6.0)).scale(.6).label('559 kΩ',fontsize=7)); line(d,(o.out[0]+.25,6.0),(o.out[0]+.25,o.out[1]),o.out); dot(d,(o.out[0]+.25,o.out[1]))
k=d.add(e.Opamp(leads=False).theta(0).anchor('in2').at((5.0,o.out[1])).scale(.55)); line(d,(o.out[0]+.25,o.out[1]),k.in2); txt(d,(4.9,k.in1[1]),'10 mV',7.5,'black','right'); line(d,k.out,(k.out[0]+.3,k.out[1])); txt(d,(k.out[0]+.4,k.out[1]),T('접점이 남아 있다\n→ 접점이 답한다','contact is there\n→ it answers'),7.5,'black','left')
txt(d,(.05,1.9),'$x_y$',9,B,'right'); d.add(e.Resistor().at((.2,1.9)).to((2.1,1.9)).scale(.6).label('3.1 kΩ',fontsize=7)); dot(d,(2.1,1.9)); isrc(d,(2.1,1.9),(2.1,.5),'10 µA','bottom'); txt(d,(2.1,.25),'−5 V',7); txt(d,(2.85,2.15),T('31 mV 낮춘 값','31 mV lower'),7,G)
for j,yy in enumerate((3.15,1.9,.65)):
    k=d.add(e.Opamp(leads=False).theta(0).anchor('in2').at((4.4,yy)).scale(.42)); line(d,(3.7,yy),k.in2); dot(d,(3.7,yy)) if j==1 else None; txt(d,(4.3,k.in1[1]),'$x_{v}$',7.5,B,'right'); line(d,k.out,(5.6,k.out[1]))
line(d,(2.1,1.9),(3.7,1.9)); line(d,(3.7,3.15),(3.7,.65)); box(d,(5.6,.7),.9,3.2,T('모두\n참','all\ntrue')); d.add(e.Line(arrow='->',arrowwidth=.18,arrowlength=.25).at((6.5,2.3)).to((7.3,2.3)).color(R)); txt(d,(7.4,2.3),T('접점을 비운다','empty the contact'),8,R,'left')
txt(d,(4.4,-.45),T('$x_y$: 접점의 답을 세포들이 말한 전압,  $x_v$: 다른 답 셋',"$x_y$: cells' voltage for the contact's answer,  $x_v$: the other three"),7.5,G)

# f 쓰기와 비교기
d=panel(5,T('비교기, 그리고 확률로 쓰기','Comparator, and writing by chance'))
def nm(at,flip=False): q=e.NFet().theta(0).anchor('gate').at(at).scale(.75); return d.add(q if flip else q.reverse())
def pmf(at,flip=False): q=e.PFet().theta(0).anchor('gate').at(at).scale(.75); return d.add(q if flip else q.reverse())
m1=nm((1.2,2.4)); m2=nm((3.8,2.4),True); 
yS,yD=m1.source[1],m1.drain[1]; tx=(m1.source[0]+m2.source[0])/2; line(d,m1.source,(m1.source[0],yS-.25),(m2.source[0],yS-.25),m2.source); dot(d,(tx,yS-.25)); isrc(d,(tx,yS-.25),(tx,yS-1.6),'20 µA','bottom'); txt(d,(tx,yS-1.85),'−5 V',7); txt(d,(1.1,m1.gate[1]),'−',10,'black','right'); txt(d,(3.9,m2.gate[1]),'+',10,'black','left')
m3=pmf((tx-.35,4.3),True); m4=pmf((tx+.35,4.3)); g3,g4=m3.gate,m4.gate; line(d,g3,g4); lo3=m3.drain if m3.drain[1]<m3.source[1] else m3.source; hi3=m3.source if lo3 is m3.drain else m3.drain; lo4=m4.drain if m4.drain[1]<m4.source[1] else m4.source; hi4=m4.source if lo4 is m4.drain else m4.drain
line(d,lo3,(m1.drain[0],lo3[1]),m1.drain); line(d,lo4,(m2.drain[0],lo4[1]),m2.drain); gm=((g3[0]+g4[0])/2,g3[1]); line(d,gm,(gm[0],3.45),(m1.drain[0],3.45)); dot(d,gm); dot(d,(m1.drain[0],3.45)); vdd(d,hi3,'+5 V'); vdd(d,hi4,'+5 V')
m5=pmf((5.3,3.45)); lo5=m5.drain if m5.drain[1]<m5.source[1] else m5.source; hi5=m5.source if lo5 is m5.drain else m5.drain; line(d,(m2.drain[0],3.45),m5.gate); dot(d,(m2.drain[0],3.45)); vdd(d,hi5,'+5 V'); line(d,lo5,(lo5[0],2.5)); dot(d,(lo5[0],2.5)); isrc(d,(lo5[0],2.5),(lo5[0],1.1),'20 µA','bottom'); txt(d,(lo5[0],.85),'−5 V',7); line(d,(lo5[0],2.5),(lo5[0]+.6,2.5)); txt(d,(lo5[0]+.7,2.5),T('출력','out'),8,'black','left')
yb=-2.0; k=d.add(e.Opamp(leads=False).theta(0).anchor('in2').at((1.6,yb)).scale(.55)); line(d,(1.35,yb),k.in2); line(d,(1.35,k.in1[1]),k.in1); txt(d,(1.25,yb),T('축전기 $|q|$','capacitor $|q|$'),8,B,'right'); txt(d,(1.25,k.in1[1]),T('문턱 전압','threshold'),8,'black','right'); line(d,k.out,(3.3,k.out[1])); box(d,(3.3,k.out[1]-.45),1.5,.9,T('펄스 하나','one pulse')); d.add(e.Line(arrow='->',arrowwidth=.18,arrowlength=.25).at((4.8,k.out[1])).to((5.5,k.out[1])).color(R)); memr(d,(5.5,k.out[1]),(7.0,k.out[1]),c=R); txt(d,(3.5,yb-1.0),T('배울 때 문턱: 0.2 V (두 펄스)     쉴 때 문턱: 0~0.1 V의 난수 전압 (적어도 0.03 V)','while learning: 0.2 V (two pulses)     at rest: random 0–0.1 V (at least 0.03 V)'),7.5,G)
for d_ in DR: d_.draw(show=False)
LIM=[(-1,8.9,11.5),(.3,7.3,13.2),(-.7,6.0,9.6),(.2,7.0,10.0),(-1,6.7,10.6),(-.9,5.6,11.2)]; fig.subplots_adjust(left=.035,right=.995,top=.97,bottom=.005,hspace=.09,wspace=.07)
for a_,(x0,y1,w) in zip(ax,LIM): bb=a_.get_position(); h=w*(bb.height*fig.get_figheight())/(bb.width*fig.get_figwidth()); a_.set_aspect('equal',adjustable='box'); a_.set_xlim(x0,x0+w); a_.set_ylim(y1-h,y1)
fig.savefig(OUT,dpi=220,facecolor='white'); print('saved')

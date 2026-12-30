"""회로 전체를 한 장에. 한 행만 그리고 나머지는 글로 적는다."""
import schemdraw, schemdraw.elements as e, schemdraw.flow as fl, matplotlib; matplotlib.use('Agg'); from matplotlib import font_manager as fm
matplotlib.rcParams['font.family'] = 'Noto Sans CJK JP'; matplotlib.rcParams['axes.unicode_minus'] = False
B,Rd,Gr = '#1f5fa8','#b3372f','#666666'
with schemdraw.Drawing(show=False) as d:
    d.config(fontsize=11,font='Noto Sans CJK JP',lw=1.5,unit=2.4); T = lambda x,y,s,c='black',z=11,h='left': d.add(e.Label().at((x,y)).label(s,color=c,fontsize=z,halign=h))
    W = lambda *p,c='black': [d.add(e.Line().at(a).to(b).color(c)) for a,b in zip(p,p[1:])]; dot = lambda *p: d.add(e.Dot().at(p))
    def amp(x, y, name, plus='1.5V'):      # - 가 위. 나가는 자리를 돌려준다
        o = d.add(e.Opamp(leads=False).at((x,y)).anchor('in1').right()); W(o.in2,(x-.5,o.in2[1])); T(x-.6,o.in2[1]-.12,plus,Gr,10,'right'); T(o.center[0]-.25,o.center[1]+(.12 if '\n' in name else 0)-.1,name,'black',10,'center'); return o
    # 왼쪽: 전압
    T(-5.2,9.7,'① 전압',B,14); d.add(fl.RoundBox(w=2.6,h=1.5).at((-5.2,7.2)).anchor('W').label('DAC\nMCP4728',fontsize=11)); W((-2.6,7.2),(-2.1,7.2)); b = d.add(fl.RoundBox(w=1.5,h=1.1).at((-2.1,7.2)).anchor('W').label('버퍼',fontsize=11)); W((-.6,7.2),(0,7.2),(0,4.2)); T(-5.2,5.9,'읽기  0.1V 낮게\n굵게  0.6V 낮게\n가늘게 0.5V 높게\n(기준 1.5V와의 차이)','black',10)
    # 소자
    T(.7,9.7,'② 멤리스터 16개',B,14)
    for y,t in ((7.2,'소자 1'),(5.7,'소자 2'),(4.2,'소자 8')):
        W((0,y),(.5,y)); dot(0,y); d.add(e.Switch().at((.5,y)).to((2.3,y))); d.add(e.Memristor().at((2.3,y)).to((4.7,y)).color(Rd)); T(3.5,y+.42,t,Rd,10,'center'); W((4.7,y),(5.3,y)); dot(5.3,y)
    W((5.3,7.2),(5.3,2.0)); T(1.4,4.75,'· · ·',z=14,h='center'); T(.4,3.15,'스위치: FPGA가 켜는 길이로\n곱할 값을 정함',Gr,10); T(5.4,7.5,'행 0',B,11); W((5.3,2.0),(6.2,2.0)); T(.4,1.75,'행 1도 똑같이 소자 9~16',Gr,10)
    m = d.add(fl.RoundBox(w=1.7,h=9.6).at((6.2,2.0)).anchor('W').label('갈림길\nTMUX\n1104',fontsize=11)); T(6.2,9.7,'③ 갈림길',B,14)
    # 세포
    y = 6.1; W((7.9,y),(9.6,y)); o = amp(9.6,y,'적분'); dot(9,y); W((9,y),(9,y+1)); d.add(e.Capacitor().at((9,y+1)).to((o.out[0]+.5,y+1)).label('470pF',fontsize=10)); W((o.out[0]+.5,y+1),(o.out[0]+.5,o.out[1])); W((9,y+1),(9,y+2)); d.add(e.Switch().at((9,y+2)).to((o.out[0]+.5,y+2)).label('비우기',fontsize=10)); W((o.out[0]+.5,y+2),(o.out[0]+.5,y+1)); W(o.out,(13.4,o.out[1])); dot(o.out[0]+.5,o.out[1]); c1 = o.out[1]
    # 쓰기
    y = 2.6; W((7.9,y),(9.6,y)); o = amp(9.6,y,'전류를\n전압으로'); dot(9,y); W((9,y),(9,y+1)); d.add(e.Resistor().at((9,y+1)).to((o.out[0]+.5,y+1)).label('51k',fontsize=10)); W((o.out[0]+.5,y+1),(o.out[0]+.5,o.out[1])); W(o.out,(13.4,o.out[1])); dot(o.out[0]+.5,o.out[1]); c2 = o.out[1]
    # 답
    y = -2.1; W((7.9,y),(9.6,y)); o = amp(9.6,y,'적분'); dot(9,y); W((9,y),(9,y+1)); d.add(e.Capacitor().at((9,y+1)).to((o.out[0]+.5,y+1)).label('15nF',fontsize=10,loc='bottom')); W((9,y+1),(9,y+1.8)); d.add(e.Resistor().at((9,y+1.8)).to((o.out[0]+.5,y+1.8)).label('430k',fontsize=10)); W((o.out[0]+.5,y+1.8),(o.out[0]+.5,o.out[1])); dot(o.out[0]+.5,o.out[1]); W(o.out,(12.45,o.out[1])); d.add(fl.RoundBox(w=.95,h=1).at((12.45,o.out[1])).anchor('W').label('×101',fontsize=11)); c3 = o.out[1]
    # 비교기
    T(8.3,9.7,'④ 모으고 재기',B,14); T(13.6,9.7,'⑤ 비교기',B,14)
    for y,n,s,t in ((c1,'세포가 찼다','세포 (2개)','먼저 차는 세포가 이긴다'),(c2,'목표에 닿았다 → 쓰기 끝','쓰며 재기 (1개)','굵기를 실제로 재면서 멈춘다'),(c3,'답이 켜져 있다','답의 줄 (2개)','켜져 있는 길이가 답의 점수')):
        o = d.add(fl.RoundBox(w=1.5,h=1.1).at((13.9,y)).anchor('W').label('비교',fontsize=11)); W((13.4,y),(13.9,y)); W((15.4,y),(16.1,y)); T(16.2,y+.25,n,'black',11); T(16.2,y-.3,s+': '+t,Gr,10)
        W((14.65,y-.55),(14.65,y-.85)); T(14.65,y-1.2,'문턱 (DAC)',Gr,9,'center')
    d.add(fl.RoundBox(w=26.6,h=1.3).at((-5.2,-5.3)).anchor('W').label('DE10-Nano(FPGA): 스위치 16개·갈림길·비우기·DAC를 움직이고, 비교기 5개의 신호를 받고, 제 ADC로 전압 8곳을 잰다',fontsize=12).color(B))
    d.save('overview.png',dpi=170); d.save('overview.svg')

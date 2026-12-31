"""design.py -> 기판. 1) place: 부품을 놓고 dsn을 낸다  2) freerouting이 잇는다  3) finish: 접지 면을 채우고 검사하고 거버를 낸다. python3 layout.py place | finish | make"""
import sys, math, re, subprocess; from pathlib import Path; import pcbnew as P; from design import PARTS, nets
Z=Path(__file__).resolve().parent; O=Z/'pcb'; O.mkdir(exist_ok=True); mm=P.FromMM; V=lambda x,y:P.VECTOR2I(mm(x),mm(y)); SW,SH=100,100; FP='/usr/share/kicad/footprints'; U17X,U17Y=map(float,(__import__('os').environ.get('U17') or '92.5,64').split(',')); Y0=30.95      # 기판 100 x 100 mm. Y0: 소자 16번의 높이
FIX={'J3':(8,26,0),'J4':(91,76.5,0),'D1':(66.5,19,0),'R1':(35.5,13,0),'C4':(35.5,7.6,0),'C5':(35.5,10.6,0),'J2':(48,Y0+15*2.54,180),'J1':(63.24,Y0+15*2.54,180),'U1':(22,9,0),'U2':(42,10,0),'U3':(60,11,0),'U10':(73,40,0),'U11':(73,62,0),'U12':(83,34,0),'U9':(83,20,0),'U4':(83,50,0),'U13':(83,66,0),'U14':(83,79,0),'U15':(94,34,0),'U16':(94,50,0),'U17':(U17X,U17Y,0)}
FIX|={f'U{5+u}':(28,Y0+(3-u)*4*2.54+3.8,180) for u in range(4)}; FIX|={f'TP{i}':(14+(i-1)*6.2,95,0) for i in range(1,13)}
NAMES={'TP1':'GND'}
def pour(b,l,n): z=P.ZONE(b); z.SetLayer(l); z.SetNet(b.FindNet(n)); z.SetLocalClearance(mm(.2)); z.SetMinThickness(mm(.2)); z.SetThermalReliefGap(mm(.25)); z.SetThermalReliefSpokeWidth(mm(.3)); z.SetIslandRemovalMode(P.ISLAND_REMOVAL_MODE_ALWAYS); z.AddPolygon(P.VECTOR_VECTOR2I([V(.5,.5),V(SW-.5,.5),V(SW-.5,SH-.5),V(.5,SH-.5)])); b.Add(z)
MISS=[]
def fan(b):      # 표면의 접지와 4.5V 핀마다 바로 옆에 비아를 박아 안쪽 면에 닿게 한다
    R=[]
    for f in b.GetFootprints():
        for p in f.Pads(): q=p.GetBoundingBox(); R.append((q.GetX()/1e6,q.GetY()/1e6,(q.GetX()+q.GetWidth())/1e6,(q.GetY()+q.GetHeight())/1e6,p))
    far=lambda x,y,r:math.hypot(max(r[0]-x,0,x-r[2]),max(r[1]-y,0,y-r[3])); done=[]; n=0
    for r in R:
        p=r[4]
        if p.IsOnLayer(P.In1_Cu) or p.GetNetname() not in ('GND','AVDD'): continue
        cx,cy=p.GetPosition().x/1e6,p.GetPosition().y/1e6; best=None
        for d in [x*.1 for x in range(5,40)]:
            for a in range(0,360,15):
                x,y=cx+d*math.cos(math.radians(a)),cy+d*math.sin(math.radians(a))
                if not(1<x<SW-1 and 1<y<SH-1) or far(x,y,r)<.32: continue
                if any(far(x,y,q)<(.32 if q[4].GetNetname()==p.GetNetname() else .5) for q in R if q is not r) or any(math.hypot(x-u,y-v)<.75 for u,v in done): continue
                if any(far(cx+(x-cx)*t/12,cy+(y-cy)*t/12,q)<.3 for q in R if q[4].GetNetname()!=p.GetNetname() for t in range(13)): continue
                best=(x,y); break
            if best: break
        if not best: MISS.append((p.GetParent().GetReference(),p.GetNumber())); continue
        done.append(best); t=P.PCB_TRACK(b); t.SetStart(p.GetPosition()); t.SetEnd(V(*best)); t.SetWidth(mm(.2)); t.SetLayer(P.F_Cu); t.SetNet(p.GetNet()); t.SetLocked(True); b.Add(t); v=P.PCB_VIA(b); v.SetPosition(V(*best)); v.SetWidth(mm(.6)); v.SetDrill(mm(.3)); v.SetNet(p.GetNet()); v.SetLocked(True); b.Add(v); n+=1
    return n
def place():
    b=P.BOARD(); b.SetCopperLayerCount(4); b.SetLayerType(P.In1_Cu,P.LT_POWER); b.SetLayerType(P.In2_Cu,P.LT_POWER); ds=b.GetDesignSettings(); ds.m_TrackMinWidth=mm(.127); ds.m_MinClearance=mm(.127); ds.m_ViasMinSize=mm(.5); ds.m_MinThroughDrill=mm(.3); ds.m_CopperEdgeClearance=mm(.4); nc=ds.m_NetSettings.m_DefaultNetClass; nc.SetClearance(mm(.14)); nc.SetTrackWidth(mm(.18)); nc.SetViaDiameter(mm(.6)); nc.SetViaDrill(mm(.3))
    N={}; 
    for n in nets(): i=P.NETINFO_ITEM(b,n); b.Add(i); N[n]=i
    F={}
    for ref,kind,val,fp,key,page,pins in PARTS:
        a,c=fp.split(':'); f=P.FootprintLoad(f'{FP}/{a}.pretty',c); f.SetReference(ref); f.SetValue(val); F[ref]=f; b.Add(f)
        for p in f.Pads():
            q=pins.get(int(p.GetNumber())) if p.GetNumber().isdigit() else None
            if q and q[1]: p.SetNet(N[q[1]])
        f.SetLocalClearance(0); f.Value().SetVisible(False); f.Reference().SetTextSize(P.VECTOR2I(mm(.8),mm(.8))); f.Reference().SetTextThickness(mm(.12))
    for r,(x,y,t) in FIX.items(): F[r].SetOrientationDegrees(t); F[r].SetPosition(V(x,y))
    for i in range(1,17): f=F[f'R{RS+i-1}']; f.SetOrientationDegrees(0); f.SetPosition(V(41,Y0+(16-i)*2.54)); FIX[f'R{RS+i-1}']=1
    box=lambda f,g=.12:(lambda q:(q.GetX()/1e6-g,q.GetY()/1e6-g,(q.GetX()+q.GetWidth())/1e6+g,(q.GetY()+q.GetHeight())/1e6+g))(f.GetCourtyard(P.F_CrtYd).BBox() if f.GetCourtyard(P.F_CrtYd).OutlineCount() else f.GetBoundingBox(False,False)); taken=[box(F[r]) for r in FIX]+[(x-3.3,y-3.3,x+3.3,y+3.3) for x,y in HOLES]; last=None; todo=[]
    for ref,kind,*_ in PARTS:
        if kind not in 'RC' : last=ref
        elif ref not in FIX: todo.append((ref,last))
    pad={}; [pad.setdefault(p.GetNetname(),[]).append((p.GetPosition().x/1e6,p.GetPosition().y/1e6,r)) for r in FIX if r[0]!='T' for p in F[r].Pads()]
    big={'GND','AVDD','P3V3','P5V'}; todo.sort(key=lambda t:0 if {q[1] for q in next(p[6] for p in PARTS if p[0]==t[0]).values()}<=big else 1)
    for ref,own in todo:      # 이어진 핀에 가장 가까운 빈자리
        f=F[ref]; T=[]; ns=[p.GetNetname() for p in f.Pads()]
        for n in ns:
            c=pad.get(n,[]); o=[q for q in c if q[2]==own]
            if n in big and n!='GND': T.append((o or c)[:1])
            elif n not in big and c: T.append(c)
        best=None
        for t in (0,90):
            f.SetOrientationDegrees(t); f.SetPosition(V(0,0)); w=box(f)
            for gx in range(8,194):
                for gy in range(8,180):
                    x,y=gx*.5,gy*.5; q=(w[0]+x,w[1]+y,w[2]+x,w[3]+y)
                    c=sum(min(abs(x-u[0])+abs(y-u[1]) for u in S) for S in T if S)
                    if best and c>=best[0]: continue
                    if q[0]<1 or q[1]<1 or q[2]>SW-1 or q[3]>SH-1 or any(q[0]<k[2] and k[0]<q[2] and q[1]<k[3] and k[1]<q[3] for k in taken): continue
                    best=(c,x,y,t)
        _,x,y,t=best; f.SetOrientationDegrees(t); f.SetPosition(V(x,y)); taken.append(box(f)); [pad.setdefault(p.GetNetname(),[]).append((p.GetPosition().x/1e6,p.GetPosition().y/1e6,ref)) for p in f.Pads()]
    for (x1,y1),(x2,y2) in zip(((0,0),(SW,0),(SW,SH),(0,SH)),((SW,0),(SW,SH),(0,SH),(0,0))): s=P.PCB_SHAPE(b); s.SetShape(P.SHAPE_T_SEGMENT); s.SetStart(V(x1,y1)); s.SetEnd(V(x2,y2)); s.SetLayer(P.Edge_Cuts); s.SetWidth(mm(.1)); b.Add(s)
    for i,(x,y) in enumerate(HOLES): f=P.FootprintLoad(f'{FP}/MountingHole.pretty','MountingHole_3.2mm_M3'); f.SetReference(f'H{i+1}'); f.SetPosition(V(x,y)); f.Reference().SetVisible(False); f.Value().SetVisible(False); b.Add(f)
    say=lambda t,x,y,s=1.,a=0:(lambda q:(q.SetText(t),q.SetPosition(V(x,y)),q.SetLayer(P.F_SilkS),q.SetTextSize(P.VECTOR2I(mm(s),mm(s))),q.SetTextThickness(mm(s*.15)),q.SetTextAngleDegrees(a),b.Add(q)))(P.PCB_TEXT(b))
    say('Q3 BOARD A  rev 0.1',78,5.5,1.3); say('MEMRISTOR 32-DIP',56.5,Y0-5.2,1.); say('pin 32',47,Y0+15*2.54+3.4,.9); say('pin 1',64,Y0+15*2.54+3.4,.9); say('pin 17',47,Y0-3,.9); say('pin 16',64,Y0-3,.9); say('BAR SIDE',44.6,Y0+19,.8,90); say('NO MULTIMETER. ESD.',56.5,Y0+15*2.54+6,.9); say('DE10-NANO GPIO_0',4,50,1.,90)
    for i in range(1,13): v=next(p[2] for p in PARTS if p[0]==f'TP{i}'); say(v,14+(i-1)*6.2,97.8,.8); F[f'TP{i}'].Reference().SetVisible(False)
    print('미리 박은 비아',fan(b),'못 박은 핀',MISS)
    for l,n in ((P.In1_Cu,'GND'),(P.In2_Cu,'AVDD')): pour(b,l,n)      # 안쪽 두 겹: 접지 한 장, 4.5V 한 장
    P.SaveBoard(str(O/'placed.kicad_pcb'),b); b=P.LoadBoard(str(O/'placed.kicad_pcb')); print('부품',len(PARTS),'내보냄',P.ExportSpecctraDSN(b,str(O/'a.dsn')))
HOLES=((4,4),(96,4),(4,96),(96,96)); RS=int(next(p[0] for p in PARTS if p[1]=='R' and p[6][1][1]=='COL1')[1:])
def wires(b):      # KiCad 7의 파이썬에는 ses를 읽는 함수가 화면 없이는 안 되어, 직접 읽어 선과 비아를 놓는다
    t=(O/'a.ses').read_text(); t=t[t.index('(routes'):]; k=re.search(r'\(resolution (\w+) (\d+)\)',t); u={'um':1000,'mm':1000000}[k[1]]/int(k[2]); t=t[t.index('(network_out'):]; at=lambda x,y:P.VECTOR2I(round(float(x)*u),-round(float(y)*u)); n=0
    for part in re.split(r'\n\s*\(net ',t)[1:]:
        net=b.FindNet(re.match(r'"?([^"\s)]+)"?',part)[1]); assert net
        for l,w,q in re.findall(r'\(path (\S+) ([\d.]+)\s+([-\d.\s]+)\)',part):
            q=q.split(); q=list(zip(q[::2],q[1::2]))
            for c,d in zip(q,q[1:]): x=P.PCB_TRACK(b); x.SetStart(at(*c)); x.SetEnd(at(*d)); x.SetWidth(round(float(w)*u)); x.SetLayer(b.GetLayerID(l)); x.SetNet(net); b.Add(x); n+=1
        for x_,y_ in re.findall(r'\(via \S+ (-?[\d.]+) (-?[\d.]+)',part): x=P.PCB_VIA(b); x.SetPosition(at(x_,y_)); x.SetWidth(mm(.6)); x.SetDrill(mm(.3)); x.SetNet(net); b.Add(x); n+=1
    return n
def finish():
    b=P.LoadBoard(str(O/'placed.kicad_pcb')); print('들여옴',wires(b)); b.GetDesignSettings().m_NetSettings.m_DefaultNetClass.SetClearance(mm(.127)); [pour(b,l,'GND') for l in (P.F_Cu,P.B_Cu)]; P.ZONE_FILLER(b).Fill(b.Zones()); b.BuildConnectivity(); print('안 이어진 곳',b.GetConnectivity().GetUnconnectedCount(False)); T=b.GetTracks(); v=[t for t in T if t.GetClass()=='PCB_VIA']; print('선',len(T)-len(v),'비아',len(v),'길이 mm',round(sum(t.GetLength() for t in T if t.GetClass()!='PCB_VIA')/1e6))
    f=str(O/'board-a.kicad_pcb'); P.SaveBoard(f,b); P.WriteDRCReport(b,str(O/'drc.txt'),P.EDA_UNITS_MILLIMETRES,True); t=(O/'drc.txt').read_text(); from collections import Counter; print(Counter(re.findall(r'^\[(\w+)\]',t,re.M)))
def make():      # 거버, 구멍, 자리표, 그림
    f=str(O/'board-a.kicad_pcb'); g=O/'gerber'; g.mkdir(exist_ok=True); [x.unlink() for x in g.iterdir()]; k=lambda *a:subprocess.run(['kicad-cli','pcb','export',*a],check=True,capture_output=True)
    k('gerbers','--layers','F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts','-o',str(g)+'/',f); k('drill','-o',str(g)+'/',f); k('pos','--format','csv','--units','mm','--side','front','-o',str(O/'place.csv'),f); import shutil; shutil.make_archive(str(O/'board-a-gerber'),'zip',g)
    for n,l in (('top','F.Cu,F.Mask,F.SilkS,Edge.Cuts'),('bottom','B.Cu,B.Mask,B.SilkS,Edge.Cuts')): k('svg','--layers',l,'--page-size-mode','2','--exclude-drawing-sheet','-o',f'/tmp/{n}.svg',f); subprocess.run(['rsvg-convert','-w','1500','-b','white','-o',str(O/f'{n}.png'),f'/tmp/{n}.svg'],check=True)
    b=P.LoadBoard(f); N={}; [N.__setitem__(t.GetNetname(),N.get(t.GetNetname(),0)+t.GetLength()/1e6) for t in b.GetTracks() if t.GetClass()!='PCB_VIA']; print('민감한 선의 길이 mm',{n:round(N[n]) for n in ('ANS0_IN','ANS1_IN','CELL0_IN','CELL1_IN','TIA_IN','ROW0','ROW1','FB0','FB1')})
    have={(p.GetParent().GetReference(),p.GetNumber()):p.GetNetname() for p in b.GetPads() if p.GetNumber()}; want={(q[0],str(n)):(v[1] or '') for q in PARTS for n,v in q[6].items()}; print('핀',len(want),'기판의 핀과 design.py가 다른 곳',[k for k in want if have.get(k)!=want[k]][:5],'남는 핀',[k for k in have if k not in want])
if __name__=='__main__': {'place':place,'finish':finish,'make':make}[sys.argv[1]]()

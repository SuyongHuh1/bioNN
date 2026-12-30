"""보드 A의 회로를 글로 적은 원본. 부품과 핀마다 이어진 선의 이름이 전부 여기 있다. 회로도, 부품표, 핀 표는 모두 이 파일에서 만든다.
PARTS = [(이름, 종류, 값, 발자국, 살 물건, 장, {핀: (핀 이름, 선)})]. 종류: R C OPA BOX.  NC = 비워 둠"""
PARTS = []; NC = None
def add(ref, kind, val, fp, key, page, pins): PARTS.append((ref,kind,val,fp,key,page,pins))
_r = _c = 0
def R(val, a, b, page, key=None):
    global _r; _r += 1; add(f'R{_r}','R',val,'Resistor_SMD:R_0603_1608Metric',key or f'R_{val}',page,{1:('1',a),2:('2',b)})
def C(val, a, b, page, key=None, fp='Capacitor_SMD:C_0603_1608Metric'):
    global _c; _c += 1; add(f'C{_c}','C',val,fp,key or f'C_{val}',page,{1:('1',a),2:('2',b)})
def dual(ref, val, key, page, a, b, vdd='AVDD'):      # 증폭기 둘: a = (나감, -, +)
    add(ref,'OPA',val,'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',key,page,{1:('OUTA',a[0]),2:('-A',a[1]),3:('+A',a[2]),4:('V-','GND'),5:('+B',b[2]),6:('-B',b[1]),7:('OUTB',b[0]),8:('V+',vdd)}); C('100nF',vdd,'GND',page)
def comp(ref, page, a, b):      # 비교기 둘. 열린 컬렉터
    add(ref,'OPA','TLV1702AIDGKR','Package_SO:VSSOP-8_3.0x3.0mm_P0.65mm','TLV1702',page,{1:('OUTA',a[0]),2:('-A',a[1]),3:('+A',a[2]),4:('V-','GND'),5:('+B',b[2]),6:('-B',b[1]),7:('OUTB',b[0]),8:('V+','AVDD')}); C('100nF','AVDD','GND',page)
def quad(ref, page, sw):      # 스위치 넷: (문, 소스, 드레인). TMUX1112: 문이 1이면 켜짐
    p = {4:('NC',NC),5:('GND','GND'),12:('NC',NC),13:('VDD','AVDD')}
    for i,(sel,s,d) in enumerate(sw): a,b,c = [(1,3,2),(16,14,15),(9,11,10),(8,6,7)][i]; p[a] = (f'SEL{i+1}',sel); p[b] = (f'S{i+1}',s); p[c] = (f'D{i+1}',d)
    add(ref,'BOX','TMUX1112PWR','Package_SO:TSSOP-16_4.4x5mm_P0.65mm','TMUX1112',page,p); C('100nF','AVDD','GND',page)

# 1장. 전원과 기준 전압
P = 1
add('U1','BOX','LP5907MFX-4.5','Package_TO_SOT_SMD:SOT-23-5','LP5907',P,{1:('IN','P5V'),2:('GND','GND'),3:('EN','P5V'),4:('NC',NC),5:('OUT','AVDD')}); C('1uF','P5V','GND',P); C('1uF','AVDD','GND',P); C('10uF','AVDD','GND',P,fp='Capacitor_SMD:C_0805_2012Metric')
R('10','P3V3','VDAC',P); C('10uF','VDAC','GND',P,fp='Capacitor_SMD:C_0805_2012Metric'); C('100nF','VDAC','GND',P)
add('U2','BOX','MCP4728-E/UN','Package_SO:MSOP-10_3x3mm_P0.5mm','MCP4728',P,{1:('VDD','VDAC'),2:('SCL','SCL'),3:('SDA','SDA'),4:('LDAC','GND'),5:('RDY',NC),6:('VOUTA','DAC_VREF'),7:('VOUTB','DAC_VDRV'),8:('VOUTC','VTH_CELL'),9:('VOUTD','VTH_ANS'),10:('VSS','GND')})
R('2.2k','P3V3','SCL',P); R('2.2k','P3V3','SDA',P); C('10nF','VTH_CELL','GND',P); C('10nF','VTH_ANS','GND',P)
R('1k','DAC_VREF','VREF_F',P); C('1uF','VREF_F','GND',P); R('1k','DAC_VDRV','VDRV_F',P); C('10nF','VDRV_F','GND',P)
dual('U3','MCP6022-I/SN','MCP6022',P,('VREF','VREF','VREF_F'),('VDRV','VDRV','VDRV_F'))
add('D1','BOX','BAV99 (optional)','Package_TO_SOT_SMD:SOT-23','BAV99',P,{1:('A1','VREF'),2:('K2','VREF'),3:('K1A2','VDRV')})      # 두 전압이 0.7V 넘게 벌어지지 않게

# 2장. 소자 16개와 스위치
P = 2
add('J1','BOX','Memristor pins 1-16','Connector_PinSocket_2.54mm:PinSocket_1x16_P2.54mm_Vertical','SOCK1x16',P,{i:(f'M{i}',f'ROW{(i-1)//8}') for i in range(1,17)})
add('J2','BOX','Memristor pins 32-17 (a,b tied: 0.5 or 0.6 inch)','Connector_PinSocket_2.54mm:PinSocket_2x16_P2.54mm_Vertical','SOCK2x16',P,{2*i-1+k:(f'M{33-i}{"ab"[k]}',f'BAR{i}') for i in range(1,17) for k in (0,1)})
for i in range(1,17): R('0','COL%d'%i,'BAR%d'%i,P)
for u in range(4): quad(f'U{5+u}',P,[(f'SEL{4*u+j}','VDRV',f'COL{4*u+j}') for j in range(1,5)])

# 3장. 행의 갈림길, 세포 둘, 쓰며 재는 증폭기
P = 3
for r in (0,1): add(f'U{10+r}','BOX','TMUX1104DGSR','Package_SO:VSSOP-10_3x3mm_P0.5mm','TMUX1104',P,{1:('A0',f'MUX{r}_A0'),2:('S1',f'CELL{r}_IN'),3:('GND','GND'),4:('S3','ANS0_IN'),5:('EN',f'MUX{r}_EN'),6:('VDD','AVDD'),7:('S4','ANS1_IN'),8:('D',f'ROW{r}'),9:('S2','TIA_IN'),10:('A1',f'MUX{r}_A1')}); C('100nF','AVDD','GND',P); R('4.7k',f'MUX{r}_EN','GND',P)
dual('U12','MCP6022-I/SN','MCP6022',P,('CELL0','CELL0_IN','VREF'),('CELL1','CELL1_IN','VREF'))
for r in (0,1): C('470pF C0G',f'CELL{r}_IN',f'CELL{r}',P); R('1k',f'CELL{r}',f'RSTN{r}',P)
quad('U9',P,[('RST0','RSTN0','CELL0_IN'),('RST1','RSTN1','CELL1_IN'),('OWN0','VDRV','OWNR0'),('OWN1','VDRV','OWNR1')])
dual('U4','MCP6022-I/SN','MCP6022',P,('TIA','TIA_IN','VREF'),('SPARE','SPARE','VREF')); R('51k','TIA_IN','TIA',P); C('22pF C0G','TIA_IN','TIA',P)

# 4장. 답의 줄 둘과 비교기
P = 4
dual('U13','OPA2333AIDR','OPA2333',P,('ANS0','ANS0_IN','VREF'),('ANS1','ANS1_IN','VREF'))
for r in (0,1): C('15nF C0G',f'ANS{r}_IN',f'ANS{r}',P,fp='Capacitor_SMD:C_0805_2012Metric'); R('430k',f'ANS{r}_IN',f'ANS{r}',P); R('21.5k',f'OWNR{r}',f'ANS{r}_IN',P)
dual('U14','OPA2333AIDR','OPA2333',P,('AMP0','FB0','ANS0'),('AMP1','FB1','ANS1'))
for r in (0,1): R('1k','VREF',f'FB{r}',P); R('100k',f'FB{r}',f'AMP{r}',P)
comp('U15',P,('HIT0','VTH_CELL','CELL0'),('HIT1','VTH_CELL','CELL1')); comp('U16',P,('STOP','VTH_CELL','TIA'),('SAY0','VTH_ANS','AMP0')); comp('U17',P,('SAY1','VTH_ANS','AMP1'),('CSPARE','VREF','GND'))
for n in ('HIT0','HIT1','STOP','SAY0','SAY1'): R('4.7k','P3V3',n,P)

# 5장. FPGA와 이어지는 자리
P = 5
GPIO = 'V12 E8 W12 D11 D8 AH13 AF7 AH14 AF4 AH3 +5V GND AD5 AG14 AE23 AE6 AD23 AE24 D12 AD20 C12 AD17 AC23 AC22 Y19 AB23 AA19 W11 +3.3V GND AA18 W14 Y18 Y17 AB25 AB26 Y11 AA26 AA13 AA11'.split()      # DE10-Nano GPIO_0(JP1)의 핀 1-40
USE = [f'SEL{i}' for i in range(1,17)]+['MUX0_A0','MUX0_A1','MUX0_EN','MUX1_A0','MUX1_A1','MUX1_EN','RST0','RST1','OWN0','OWN1','SCL','SDA','HIT0','HIT1','STOP','SAY0','SAY1']; k = iter(USE); J3 = {}
for i,g in enumerate(GPIO,1): J3[i] = (g,'P5V' if g == '+5V' else 'P3V3' if g == '+3.3V' else 'GND' if g == 'GND' else next(k,NC))
add('J3','BOX','DE10-Nano GPIO_0 (2x20)','Connector_IDC:IDC-Header_2x20_P2.54mm_Vertical','BOX2x20',P,J3)
SEE = ['CELL0','CELL1','TIA','ANS0','ANS1','VDRV','VREF','AMP0']; J4 = {1:('VCC5',NC),10:('GND','GND')}
for i,n in enumerate(SEE): J4[2+i] = (f'ADC{i}',f'ADC_{n}'); R('100',n,f'ADC_{n}',P)
add('J4','BOX','DE10-Nano ADC (2x5)','Connector_IDC:IDC-Header_2x05_P2.54mm_Vertical','BOX2x05',P,J4)
for i,n in enumerate(('GND','AVDD','VREF','VDRV','ROW0','ROW1','CELL0','TIA','ANS0','AMP0','CSPARE','SPARE'),1): add(f'TP{i}','BOX',n,'TestPoint:TestPoint_Pad_D1.5mm','PAD',P,{1:('TP',n)})
PAGES = {1:'전원과 기준 전압',2:'소자 16개와 스위치',3:'행의 갈림길, 세포 둘, 쓰며 재는 증폭기',4:'답의 줄 둘과 비교기',5:'FPGA와 이어지는 자리'}
def nets():
    N = {}
    for ref,_,_,_,_,_,pins in PARTS:
        for n,(name,net) in pins.items():
            if net: N.setdefault(net,[]).append((ref,str(n)))
    return N
if __name__ == '__main__':
    N = nets(); refs = [p[0] for p in PARTS]; assert len(refs) == len(set(refs)); one = [n for n,v in N.items() if len(v) < 2]; print('부품',len(PARTS),'선',len(N),'한 곳에만 닿은 선',one,'남는 FPGA 핀',[i for i,(g,n) in J3.items() if n is None])

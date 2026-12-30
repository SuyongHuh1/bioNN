"""design.py의 부품을 세고 값을 붙여 bom.csv를 만든다. 값은 2026-12-30에 본 것. '추정'은 값을 찾지 못해 어림한 것."""
import csv; from collections import Counter; from design import *
L = 'https://www.lcsc.com/product-detail/'
BUY = {      # 열쇠: (이름, 살 개수, 단가 USD, 판매처, 링크, 비고)
 'TMUX1112':('TMUX1112PWR 스위치 넷',7,2.43,'LCSC C2877031',L+'C2877031.html','DigiKey·Mouser 3.32'),
 'TMUX1104':('TMUX1104DGSR 갈림길',3,3.38,'JLCPCB/LCSC C2879206',L+'C2879206.html','LCSC 2.06부터. DigiKey 3.50'),
 'OPA2333':('OPA2333AIDR 어긋남이 작은 증폭기(TI 정품)',3,.76,'LCSC C38732',L+'Low-Noise-Amplifiers-LNA-RF_Texas-Instruments-OPA2333AIDR_C38732.html','DigiKey 3.66(2년 전 값). 싼 호환품은 피함'),
 'MCP6022':('MCP6022T-I/SN 빠른 증폭기',4,1.14,'LCSC C57639',L+'C57639.html','튜브 포장 C34047은 1.37'),
 'TLV1702':('TLV1702AIDGKR 비교기 둘',4,1.09,'LCSC C2870937',L+'C2870937.html','Mouser 2.19'),
 'MCP4728':('MCP4728-E/UN DAC 넷',2,2.36,'LCSC C108207',L+'C108207.html','DigiKey 2.50'),
 'LP5907':('LP5907MFX-4.5 전원',5,.26,'LCSC C529554',L+'Linear-Voltage-Regulators-LDO_Texas-Instruments-LP5907MFX-4-5-NOPB_C529554.html','DigiKey 0.59'),
 'C_15nF C0G':('15nF C0G 0805',10,.0533,'LCSC C97907',L+'Multilayer-Ceramic-Capacitors-MLCC-SMD-SMT_muRata_GRM2195C1H153JA01D_15nF-153-5-50V_C97907.html','C0G여야 함'),
 'C_470pF C0G':('470pF C0G 0603',50,.0151,'LCSC C85979',L+'Multilayer-Ceramic-Capacitors-MLCC-SMD-SMT_Murata-Electronics_C85979.html','C0G여야 함. 50개부터')}
KRW = {'SOCK1x16':('소켓 1x16',1,210,'https://www.devicemart.co.kr/goods/view?no=12498'),'SOCK2x16':('소켓 2x16',1,420,'https://www.devicemart.co.kr/goods/catalog?code=00090009'),'BOX2x20':('핀헤더 2x20',1,220,'https://www.devicemart.co.kr/goods/catalog?code=00090009'),'BOX2x05':('핀헤더 2x5 (추정)',1,100,'')}
n = Counter(p[4] for p in PARTS); refs = {}; [refs.setdefault(p[4],[]).append(p[0]) for p in PARTS]; rows = []; usd = 0
for k,(name,q,u,s,l,m) in BUY.items(): assert q >= n[k]; usd += q*u; rows.append([name,n[k],q,u,'USD',round(q*u,2),s,l,m,' '.join(refs[k])])
rest = [k for k in n if k[:2] in ('R_','C_') and k not in BUY]; usd += .5*len(rest)
for k in sorted(rest): rows.append([k[2:]+(' 저항 1% 0603' if k[0] == 'R' else ' 축전기'),n[k],'한 줄',.5,'USD',.5,'LCSC','','추정',' '.join(refs[k])])
won = 0
for k,(name,q,u,l) in KRW.items(): won += q*u; rows.append([name,n[k],q,u,'KRW',q*u,'디바이스마트',l,'부가세 별도',' '.join(refs[k])])
rows.append(['리본 케이블 40핀 10cm',1,1,2100,'KRW',2100,'디바이스마트','https://www.devicemart.co.kr/goods/view?no=33280','부가세 별도','J3']); rows.append(['리본 케이블 10핀 (추정)',1,1,1500,'KRW',1500,'디바이스마트','','추정','J4'])
rows.append(['BAV99 다이오드',1,0,'','','','','','꽂지 않아도 됨','D1']); rows.append(['멤리스터 16개 32-DIP (W)',1,1,400,'USD',400,'Knowm','https://knowm.com/products/m-sdc-memristor-16-discrete-32-dip','8개짜리는 300',''])
with open('bom.csv','w',newline='',encoding='utf-8-sig') as f: w = csv.writer(f); w.writerow('부품,보드당 개수,살 개수,단가,돈,합계,판매처,링크,비고,자리'.split(',')); w.writerows(rows)
print(f'LCSC {usd:.2f} USD, 나머지 저항·축전기 {len(rest)}종, 디바이스마트 {won+3600}원'); print(n); print('납땜 자리',sum(len(p[6]) for p in PARTS if p[4] not in ('PAD','SOCK1x16','SOCK2x16','BOX2x20','BOX2x05')))
with open('fpga-pins.csv','w',newline='',encoding='utf-8-sig') as f: w = csv.writer(f); w.writerow(['자리','핀','FPGA','신호']); [w.writerow(['J3 GPIO_0',i,g,n or '']) for i,(g,n) in J3.items()]; [w.writerow(['J4 ADC',i,g,(n or '').replace('ADC_','')]) for i,(g,n) in sorted(J4.items())]

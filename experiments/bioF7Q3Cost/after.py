"""사후 확인: 증폭기가 더 싸지면 어디서 뒤집히나. python3 after.py counts_1670000.json"""
import sys; from bill import *
c=json.load(open(sys.argv[1]))['단서 1536|지금 (쉼 28)']; A=(2*D+2*V)*amp*settle*3; B=4*D*amp*settle*3
print('물음에서 증폭기의 몫',q(A/ours_q),'| 증폭기 하나가 물음 하나에 쓰는 것',q(amp*settle*3/pJ),'pJ')
for f in (1,.3,.1,.03,0):
    o=ours_q-A*(1-f); e=ours_e(c)-c[6]*(A+B)*(1-f); print(f'증폭기가 {f}배: 물음 {q(o/pJ)} pJ | 우리 디지털판/우리: 물음 {q(dig_q/o)}, 경험 {q(dig_e(c)/e)} | 무리 세 곳/우리 물음 {q(group(1536)[0]/o)}')

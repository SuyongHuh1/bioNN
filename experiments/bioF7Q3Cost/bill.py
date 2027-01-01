"""물음 하나, 경험 하나의 에너지와 시간. 값은 모두 범위이고 2만 번 뽑는다. 근거는 plan.md. python3 bill.py counts_첫시드.json"""
import json,sys,numpy as np
N=20000; r=np.random.default_rng(0); U=lambda a,b: np.exp(r.uniform(np.log(a),np.log(b),N)); fJ,pJ,ns=1e-15,1e-12,1e-9; D,V,G=32,4,16
rd=U(8.4,68)*fJ; mul=U(.03,.2)*pJ; add=U(5,30)*fJ; cmp_=U(14,40)*fJ; line=U(10,200)*fJ; adc=U(.5,5)*pJ; amp=U(1,20)*1e-6; settle=U(50,500)*ns; R=81e3; pulse=U(.01,10)*pJ; gm=U(10,1000)*fJ; cell=.52*fJ*U(1,10); sense=U(20,200)*fJ; cyc=U(.5,2)*ns; on=U(.3,1)
q=lambda x: '%.3g [%.2g, %.2g]'%tuple(np.percentile(x,[50,5,95]))
ask_=(2*D+2*V)*amp*settle*3+(D+2*D*V)*.01/R*settle*.5+(D+3*V)*line+24*cmp_; ours_q=ask_+V*adc; t_ours=3*settle
def ours_e(c): return c[6]*(ask_+(4*D)*amp*settle*3+D*(V+1)*gm+2*D*line)+(c[8]+2*c[9])*(pulse+line)
dig_q=on*(D*8*rd+2*D*V*8*rd*.5+D*V*(mul+add)); dig_pass=dig_q+on*D*(V+1)*(2*mul+2*add+2*16*rd)
def dig_e(c): return c[6]*dig_pass+c[9]*8*rd
row=G*3*rd+G*add
def find(A): return A*row+20*(11*rd+mul), A*cyc
def group(A): k=1031/6690; return A*k*row+20*(11*rd+mul),A*k*cyc,209/6690*A*row      # Q3-Work의 비율(단서 1536)
def cam(A): return A*(G*cell+sense)+20*(11*rd+mul)+A*.05*line
if __name__=='__main__':
    K=json.load(open(sys.argv[1])); out={}
    for z in ('단서 96','단서 384','단서 1536'):
        A=int(z.split()[1]); c=K[z+'|지금 (쉼 28)']; e=ours_e(c); fq,ft=find(A); gq,gt,ge=group(A); cq=cam(A); de=dig_e(c); w=11*rd
        print(f'\n== {z}. 우리: 물음 {q(ours_q/pJ)} pJ, {q(t_ours/ns)} ns | 경험 {q(e/pJ)} pJ (펄스의 몫 {np.median((c[8]+2*c[9])*(pulse+line)/e):.2f})')
        for n,a,x,t in (('모두 훑는 디지털 검색',w,fq,ft),('무리 세 곳 검색',w+ge,gq,gt),('메모리 안 검색(CAM)',w*3,cq,None),('우리 규칙을 디지털로',de,dig_q,D*cyc)):
            be=(e-a)/(x-ours_q); pos=x>ours_q; print(f'  {n:14s} 물음 {q(x/pJ)} pJ'+(f', {q(t/ns)} ns' if t is not None else '')+f' | 상대/우리: 물음만 {q(x/ours_q)}, 경험 하나에 물음 1번 {q((a+x)/(e+ours_q))}, 100번 {q((a+100*x)/(e+100*ours_q))} | 본전까지 물음 {np.median(np.where(pos,np.maximum(be,0),np.inf)):.3g}번')
    for A in (1e4,1e5,1e6): fq,ft=find(A); print(f'단서 {A:.0e}: 물음만, 모두 훑는 검색/우리 {q(fq/ours_q)}, 우리 디지털판/우리 {q(dig_q/ours_q)} (세포 32개로 충분하다고 놓음. 재지 않음)')
    am=U(.5,2)*1e-3*10; T=U(3e-5,1e-4); pcb=20*am*T; mcu=U(100,400)*pJ*(8*5*U(3,10)+200); print(f'\n== 보드(단서 8, 세포 6, 시중 증폭기 20개) 물음 {q(pcb*1e6)} µJ | 마이크로컨트롤러가 기록을 훑으면 {q(mcu*1e6)} µJ | 보드/마이크로컨트롤러 {q(pcb/mcu)}')

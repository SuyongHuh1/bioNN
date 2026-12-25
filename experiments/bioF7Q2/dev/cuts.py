import subprocess,os,sys,math
from concurrent.futures import ThreadPoolExecutor
B=sys.argv[1];BEST=sys.argv[2];S=range(101,125)
def go(j):
    p=subprocess.run([B,str(j[1]),'WD','3']+BEST.split()+j[0].split(),capture_output=True,text=True,env={**os.environ,'DIAG':'1'})
    return p.stdout.splitlines()[-1].split(','),[l for l in p.stderr.splitlines() if l[:3] in('SEL','DG ')]
C={'그대로':'','A->B 끊음':'CUT 1','A->결과 끊음':'CUT 2','B->결과 끊음':'CUT 3','결과끼리 끊음':'CUT 4','B끼리 끊음':'CUT 5','남는 세포에서 나가는 것 끊음':'CUT 6','A끼리 끊음':'CUT 7','배우지 않음':'LEARN 0'}
if len(sys.argv)>3:C={'':sys.argv[3]}
with ThreadPoolExecutor(2) as e:
    for k,c in C.items():
        Z=list(e.map(go,[(c,s) for s in S]));x=[100*float(z[0][4]) for z in Z];n=len(x);a=sum(x)/n;h=4.5*math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n)
        d=[[float(v) for v in z[1][0].split()[1:]] for z in Z if z[1]];print(f'{k:16s} {a:5.1f} [{a-h:.1f}, {a+h:.1f}] 침묵 {100*sum(float(z[0][5]) for z in Z)/n:.0f} 폭주 {sum(z[0][2]=="99999" for z in Z)}'+(f' | 짝에 따라 갈리는 세포: A {100*sum(q[0] for q in d)/len(d):.0f}%, B {100*sum(q[1] for q in d)/len(d):.0f}%' if d and not c.startswith('CUT') else ''),flush=True)

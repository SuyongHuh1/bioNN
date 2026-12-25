import subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
A={'가장 나은 회로':"PC 1 W0 0.0433 TH 1.742 GI 0.1055 ETA 0.01403 TX 2.214 FA 0.351 HP 0.007111 HR 0.03 TB 6 CAP 200",
'조합 세포가 많은 회로':"PC 1 W0 0.2049 TH 3.24 GI 0.4438 ETA 0.01812 TX 11.68 FA 1.888 HP 0.005661 HR 0.01 TB 12 CAP 600",
'억제가 가까이':"PC 0.5 W0 0.3242 TH 3.587 ETA 0.05018 TX 10.82 FA 0.6307 HP 0.01042 HR 0.01 TB 25 CAP 600 GI 0.09502 RI 0.4539 IE 0.7968"}
def go(j):
    p=subprocess.run(['/tmp/q2',str(j[1]),'WD','3']+A[j[0]].split(),capture_output=True,text=True,env={**os.environ,'DIAG':'1'})
    a=p.stdout.splitlines()[-1].split(',');d=[l for l in p.stderr.splitlines() if l.startswith('DG')]
    return None if not d else [float(a[4])]+[float(x) for x in d[-1].split()[1:]]
with ThreadPoolExecutor(2) as e:
    for k in A:
        Z=[z for z in e.map(go,[(k,s) for s in range(101,113)]) if z];m=[sum(c)/len(c) for c in zip(*Z)]
        print(f'{k}: 맞힘 {100*m[0]:.0f}  조합 하나 세포 {m[1]:.0f} (결과 전에 켜짐 {m[2]:.0f}), 둘 이상 {m[3]:.0f}, 조합 세포→맞는-틀린 결과 세기차 {m[4]:.3f}')
        for i,nm in enumerate(['A','B','결과끼리','조합 하나','둘 이상','드문']):print(f'   {nm:6s} 맞는 쪽 {m[5+2*i]:.3f}  틀린 쪽 {m[6+2*i]:.3f}')

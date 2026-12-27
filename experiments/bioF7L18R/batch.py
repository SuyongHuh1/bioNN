from concurrent.futures import ThreadPoolExecutor
import subprocess as sp,os,time,sys
args=dict(B='',K='PRT 1 CH 2',U='QP 4',KU='PRT 1 CH 2 QP 4',F='FW 32 SPN 1',FU='FW 32 SPN 1 QP 4',R='NOIN 1')
def work(job):
 d,s,m=job
 path=f'{d}/{m}-{s}.txt'
 if os.path.exists(path) and not sys.argv[1:]:return
 t=time.time()
 sp.run(['bash','test.sh',d,str(s),m,'PG','.003' if 'U' in m else '.001',*args[m].split()],check=True,stderr=sp.DEVNULL)
 print(path,round(time.time()-t,2),flush=True)
if __name__=='__main__':
 jobs=[(d,s+i,m) for i in range(4) for m in args for d,s in [('teacher',88000),('noteacher',89030)] if not (d=='teacher' and m=='R')]
 with ThreadPoolExecutor(8) as e:list(e.map(work,jobs))

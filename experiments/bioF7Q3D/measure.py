import json,subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
phase=sys.argv[1]
base=json.load(open('Q3_arms.json'))['old']
arms={
'A':dict(full='',hr='HR 0',dp='DP 0',gl='GL 0',delay='DLY 0',noise='NOI 0',hrdp='HR 0 DP 0',gldelay='GL 0 DLY 0'),
'B':dict(xor='',y2='Y 2',y4='Y 4',y8='Y 8',short2='Y 2 CAP 30',short4='Y 4 CAP 60'),
'C':dict(seq='SEQ 1',mix='',newseq='SEQ 1 NEWR 1',newmix='NEWR 1'),
'D':{t+k:s+v for t,s in [('xor',''),('fork','FORK 1 ')] for k,v in [('base',''),('h','HS 1'),('e','EP .8'),('he','HS 1 EP .8')]}
}[phase]
start=361000+1000*'ABCD'.index(phase)
def go(job):
 a,seed=job
 ne={'B':1060,'D':672}.get(phase,580)
 cmd=f"./run {seed} WD {4 if phase=='C' else 3} NA {8 if phase=='B' else 4} NB 4 SZ 48 NE {ne} CAP 120 KN 1 {base} {arms[a]}"
 lines=subprocess.check_output(cmd.split(),text=True).splitlines()
 out=[]
 for l in lines:
  if l=='dead':
   stages=[0,1] if phase=='C' and a.endswith('seq') else [0]
   for i in stages:
    for g in ([0,1] if phase=='C' else [-1]):
     if not any(x.startswith(f'{i},{g},') for x in lines):out.append(f'{a},{seed},{i},{g},0,,,,,,,,1')
  else:out.append(f'{a},{seed},{l},0')
 return out
with open(phase+'.csv','x') as f,ThreadPoolExecutor(int(os.getenv('JOBS','8'))) as ex:
 print('arm,seed,stage,group,acc,silent,tie,rate,active,own,other,bits,dead',file=f)
 for rows in ex.map(go,[(a,s) for s in range(start,start+12) for a in arms]):
  print(*rows,sep='\n',file=f,flush=True)

import sys,subprocess,json
from concurrent.futures import ThreadPoolExecutor
J=json.load(open('/home/claude/bionn_src/experiments/bioF7R9/arms.json'));P=J['base']+' '+J['pass']+' '
def f(j):
    n,x,w,s=j;o=subprocess.run(['/tmp/r9f',str(s)]+(w+' '+P+x).split(),capture_output=True,text=True).stdout.splitlines();L=[l.split(',') for l in o];return [round(100*float(l[4])) for l in L if l[1]=='all' and l[2] in('200','99999')],any(l[2]=='99999' for l in L)
V={"base":"","DM15":"DM 15","DM20":"DM 20","DM30":"DM 30","DM20 GE9":"DM 20 GE 9","DM20 GE12":"DM 20 GE 12","DM30 GE12":"DM 30 GE 12","GE9":"GE 9","EP.5":"EP .5","DM20 EP.5":"DM 20 EP .5"}
Q=[(n,x,'WD 2 NE 1104',s) for n,x in V.items() for s in(1,2,3)]+[(n,V[n],'WD 3 NA 8 NB 2 NE 576',s) for n in V for s in(1,2,3)]
with ThreadPoolExecutor(2) as e:R=dict(zip(Q,e.map(f,Q)))
for n,x in V.items():
    c=[R[n,x,'WD 2 NE 1104',s] for s in(1,2,3)];print(f"{n:10s} chain",[round(sum(q[0][i] for q in c)/3) for i in range(6)],'폭주',sum(q[1] for q in c),'| A8',[R[n,x,'WD 3 NA 8 NB 2 NE 576',s][0][-1] for s in(1,2,3)],flush=True)

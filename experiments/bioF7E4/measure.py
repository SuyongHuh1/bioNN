import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
# python3 measure.py 실행파일폴더 [저장할 파일]. 폴더에 e4(여기), n1(F7-N1/u6), e1(F7-E1)
K=json.load(open('arms.json'));D=sys.argv[1]+'/';S=K['seeds']
def go(j):
    s,c,w=j;b='e4' if c!='N1' else 'e1' if 'XW' in K['worlds'][w] else 'n1'
    o=subprocess.run([D+b,str(s)]+f"{K['worlds'][w]} {K['circuits'][c]} CAP 256".split(),capture_output=True,text=True,check=True).stdout
    return [f'{c},{w},'+','.join(l.split(',')[:7])+','+(l.split(',')[7] if c!='N1' else l.split(',')[9])+','+(l.split(',')[-1] if c!='N1' else str(int(l.split(',')[8])+int(l.split(',')[10]))) for l in o.splitlines() if l.split(',')[3] in('64','256')]
J=[(s,c,w) for s in range(S[0],S[1]+1) for c in K['circuits'] for w in(K['worlds'] if c in('N1','N2','time') else K['ablation_worlds'])]
with ThreadPoolExecutor(os.cpu_count()) as e:R=list(e.map(go,J))
with open(sys.argv[2] if len(sys.argv)>2 else 'cases.csv','w') as f:f.write('circuit,world,seed,wiring,task,limit,part,a,b,cells,links\n'+''.join(l+'\n' for z in R for l in z))

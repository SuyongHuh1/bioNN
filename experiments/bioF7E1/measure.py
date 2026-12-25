import csv,json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
# python3 measure.py 실행파일 [첫 시드 끝 시드 [저장할 파일 [과제를 읽을 json]]]
K=json.load(open(sys.argv[5] if len(sys.argv)>5 else 'arms.json'));S=[int(x) for x in sys.argv[2:4]] or K['seeds'];out=sys.argv[4] if len(sys.argv)>4 else 'cases.csv'
def go(j):
    s,w,a=j;o=subprocess.run([sys.argv[1],str(s)]+('WD 9 '+K['worlds'][w][0]+' '+K['arms'][a]).split(),capture_output=True,text=True,check=True).stdout
    return [[w,a]+l.split(',') for l in o.splitlines()]
J=[(s,w,a) for s in range(S[0],S[1]+1) for w in K['worlds'] for a in K['worlds'][w][1]]
with ThreadPoolExecutor(os.cpu_count()) as e:Z=list(e.map(go,J))
with open(out,'w',newline='') as g:c=csv.writer(g,lineterminator='\n');c.writerow('world arm seed wiring task limit part seen new same same_links meet meet_links sure'.split());c.writerows(r for z in Z for r in z)

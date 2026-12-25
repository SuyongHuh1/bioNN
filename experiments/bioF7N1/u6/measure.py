import csv,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
W={"xor":"WD 44","both":"WD 45"};A={"split":"DUO 1","memo":"EXT 0"}
def go(j):
    w,s,a=j;o=subprocess.run([sys.argv[1],str(s)]+(W[w]+' CAP 1024 '+A[a]).split(),capture_output=True,text=True,check=True).stdout
    return [[w,a]+l.split(',') for l in o.splitlines()]
with ThreadPoolExecutor(os.cpu_count()) as e:Z=list(e.map(go,[(w,s,a) for w in W for s in range(187000,187012) for a in A]))
with open('cases.csv','w',newline='') as g:c=csv.writer(g,lineterminator='\n');c.writerow('world arm seed wiring task limit part a b same same_links meet meet_links sure'.split());c.writerows(r for z in Z for r in z)

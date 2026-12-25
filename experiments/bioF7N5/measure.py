import csv,json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
K=json.load(open('arms.json'));S=range(K['seeds'][0],K['seeds'][1]+1)
def go(j):
    w,s,a=j;o=subprocess.run([sys.argv[1],str(s)]+(K['worlds'][w]+' '+K['arms'][a]).split(),capture_output=True,text=True,check=True).stdout
    return [[w,a]+l.split(',') for l in o.splitlines()]
with ThreadPoolExecutor(os.cpu_count()) as e:Z=list(e.map(go,[(w,s,a) for a in K['arms'] for w in K['worlds'] if w in('xor','both') or a in K['all_worlds'] for s in S]))
with open('cases.csv','w',newline='') as g:c=csv.writer(g,lineterminator='\n');c.writerow('world arm seed wiring task limit part a b used right_n right_change right_fired wrong_n wrong_change wrong_fired link_same link_other threshold recalled'.split());c.writerows(r for z in Z for r in z)

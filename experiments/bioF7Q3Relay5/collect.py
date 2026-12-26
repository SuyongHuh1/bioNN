import csv,subprocess,concurrent.futures
rows=[r for r in csv.DictReader(open('../bioF7Q3Relay4/repeat.csv')) if r['arm']=='F11']
def run(r):
    return subprocess.check_output(['./run',r['seed'],r['table']],text=True)
with open('raw.txt','x') as f,concurrent.futures.ThreadPoolExecutor(8) as pool:
    for s in pool.map(run,rows):print(s,end='',file=f,flush=True)

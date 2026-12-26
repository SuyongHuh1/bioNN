import csv,statistics as st,math
def report(v):
 m=st.mean(v);d=4.5*st.stdev(v)/math.sqrt(len(v))
 print('%.2f [%.2f, %.2f]'%(m,m-d,m+d))
b={};c={}
for r in csv.DictReader(open('B.csv')):
 b[r['arm'],r['seed']]=float(r['acc'])
for r in csv.DictReader(open('C.csv')):
 c[r['arm']+r['stage']+r['group'],r['seed']]=float(r['acc'])
for a in ('y2','short2'):
 report([b[a,str(i)]-50-(b['y8',str(i)]-12.5) for i in range(362000,362012)])
report([.5*(c['mix00',str(i)]+c['mix01',str(i)]-c['seq10',str(i)]-c['seq11',str(i)]) for i in range(363000,363012)])

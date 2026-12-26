import csv
with open('cases.csv') as f:
    a=list(csv.reader(f))
for k in '01':
    with open('cases'+k+'.csv','x') as g:
        w=csv.writer(g,lineterminator='\n');w.writerow(a[0]);w.writerows(r for r in a[1:] if r[3]==k)

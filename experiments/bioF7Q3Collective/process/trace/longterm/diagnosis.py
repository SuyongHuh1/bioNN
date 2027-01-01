import csv
rows=list(csv.DictReader(open('diagnosis.csv')))
assert len(rows)==500
n=sum(int(r['cases']) for r in rows)
with open('restore.txt','w') as f:
    for key in list(rows[0])[2:]:
        a=sum(int(r[key]) for r in rows);b=n*(3 if key=='other' else 1)
        print(key,a,b,round(a*100/b,3),file=f)

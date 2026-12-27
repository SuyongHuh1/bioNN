import csv,statistics as st
rows=list(csv.reader(open('probe.csv')))
for seed in range(89030,89034):
    es=[r for r in rows if int(r[1])==seed and r[0]=='edge']
    ps=[r for r in rows if int(r[1])==seed and r[0]=='pair']
    assert len(es)==32
    a,b=([r for r in es if int(r[4])==g] for g in range(2))
    pairs=sorted((abs(float(i[9])-float(j[9])),i,j) for i in a for j in b)
    used=set();res=[]
    for delta,i,j in pairs:
        if delta<=.02 and not used.intersection([i[6],j[6]]):
            used.update([i[6],j[6]])
            res.append((float(i[10]),float(j[10])))
    print(seed,'flips(pass),silent(block)',sum(int(i[8])>0 for i in a),sum(int(i[8])==0 for i in b),
          'matched',len(res),'R',*[st.mean(r) for r in zip(*res)],
          'pairs,zero,conflict',len(ps),sum(int(r[4])==0 for r in ps),sum(int(r[4])==0 and int(r[5])>0 for r in ps))

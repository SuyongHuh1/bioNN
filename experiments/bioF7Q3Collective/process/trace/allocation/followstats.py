from pathlib import Path
s=Path('stats.py').read_text()
s=s[:s.index("p=read(")].replace('==3500','==1000').replace("'OKASTXF'","'CEVO'").replace("(['K','X','A','S'] if m=='T' else ['K'])","(['C','V','O'] if m=='E' else ['C'])")+s[s.index('def n('):s.index('for key,(a,b,c)')]
exec(s)
d=read('follow');out={};freq=[]
for i in range(22501,23001):
    a,b,e,v=d['K',i];o,=d['O',i]
    assert [r['arm'] for r in [a,b,e,v,o]]==[0,1,3,4,3]
    assert a['freq3']^b['freq3']^a['mid']==(1<<21)-1
    for t,r in [('E',e),('V',v),('O',o)]:out[t,i]=metrics(r)
    ma,mb=metrics(a),metrics(b)
    out['C',i]={k:(ma[k]+mb[k])/2 for k in ma}
    high=(a['final']&a['freq3'])|(b['final']&b['freq3'])
    low=(a['final']&b['freq3'])|(b['final']&a['freq3'])
    freq.append((5*n(high),5*n(low),5*(n(high)-n(low))))
table('repeat',out)
with open('replicate.txt','w') as f:
    print('three one diff low high',file=f)
    a,b,c=zip(*freq);w=1.96*st.stdev(c)/math.sqrt(500);v=st.mean(c)
    print(st.mean(a),st.mean(b),v,round(v-w,3),round(v+w,3),file=f)

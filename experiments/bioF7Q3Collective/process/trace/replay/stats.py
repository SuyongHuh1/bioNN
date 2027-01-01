import csv,statistics as st,math
def ci(xs):
 x=list(xs)
 return '%.2f±%.2f'%(st.mean(x),1.96*st.stdev(x)/len(x)**.5)
for name in ['2','M','3','4']:
 data={}
 for row in csv.reader(open(name+'.csv')):
    seed,k,e,r,f,y,g,u,*more=map(int,row)
    if name=='M':v=[e/84,r/28,f/2592,y/2592,g/8,u/more[0]]
    else:v=[e/126,r/21,f/21,y.bit_count()/21,(y&127).bit_count()/7,(y>>14).bit_count()/7,g/21,u/21]
    assert seed not in data.setdefault(k,{})
    data[k][seed]=[100*x for x in v]
 print(name)
 for k,d in data.items():
    assert len(d)==500 and d.keys()==data[-1].keys()
    print(k,*['%.2f'%st.mean(xs) for xs in zip(*d.values())],'diff',*[ci(d[i][j]-data[-1][i][j] for i in d) for j in range(4)])

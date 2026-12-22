import numpy as np,os
w=os.environ.get('RAW','raw');pc=lambda x:bin(int(x)).count('1')*25
nm={0:'none',2:'full',4:'side',5:'anycell'};an={1:'same',2:'split'}
L=[l.strip().split(',') for q in range(97000,97096) if os.path.exists(f'{w}/{q}.csv') for l in open(f'{w}/{q}.csv')]
A=[l for l in L if l[0]=='A'];V={(l[1],l[2],int(l[3])):(int(l[4]),int(l[5])) for l in L if l[0]=='V'};g={}
for l in L:
    if l[0]=='R': g.setdefault((l[1],l[2]),{})[(int(l[3]),int(l[4]))]=l
g={k:v for k,v in g.items() if len(v)==8};sd=sorted({k[0] for k in g})
def ci(d): d=np.array(d,float);d=d[~np.isnan(d)];return '%.1f +- %.1f (n%d)'%(d.mean(),3.5*d.std(ddof=1)/len(d)**.5,len(d))
m=lambda fn:np.array([np.mean([fn(v) for k,v in g.items() if k[0]==s]) for s in sd])
print('starts',len(A),'A perfect',sum(l[3]=='15' for l in A),'paired',len(g),'seeds',len(sd))
for a in (1,2):
    for h in nm:
        x=[v[(a,h)] for v in g.values()];fa=np.array([pc(l[6]) for l in x]);mb=np.array([pc(l[7]) for l in x]);same=np.array([l[13]=='1' for l in x])
        print(an[a],nm[h],'A %.1f B %.1f both %d A100 %d B100 %d'%(fa.mean(),mb.mean(),((fa==100)&(mb==100)).sum(),(fa==100).sum(),(mb==100).sum()),'ep %.0f W %.0f blk %.0f moved %.0f hard1 %.3f'%tuple(np.mean([float(l[i]) for l in x]) for i in (8,9,10,11,12)),'| A when rule same %.1f(n%d) opposite %.1f'%(fa[same].mean(),same.sum(),fa[~same].mean()),'| curve',[round(np.mean([pc(l[18+i]) for l in x]),1) for i in range(6)])
F={'A':lambda l:pc(l[6]),'B':lambda l:pc(l[7]),'both%':lambda l:100*(l[6]=='15'==l[7])}
for p,q in ((4,2),(4,0),(4,5),(5,0)):
    for a in (1,2): print(nm[p],'-',nm[q],an[a],*[k+' '+ci(m(lambda v:f(v[(a,p)])-f(v[(a,q)]))) for k,f in F.items()])
for h in nm: print('site effect split-same A',nm[h],ci(m(lambda v:pc(v[(2,h)][6])-pc(v[(1,h)][6]))))
for h in nm:
  for a in (1,2):
    d=[]
    for s in sd:
        x=[pc(v[(a,h)][6]) for k,v in g.items() if k[0]==s and v[(a,h)][13]=='1'];y=[pc(v[(a,h)][6]) for k,v in g.items() if k[0]==s and v[(a,h)][13]=='0']
        d.append((np.mean(x),np.mean(y)) if x and y else (np.nan,np.nan))
    d=np.array(d);print('rule same-opposite A (paired seeds)',an[a],nm[h],ci(d[:,0]-d[:,1]))
for h in (0,4,5):
  for a in (1,2):
    x=[(k[0],int(v[(a,h)][14]),int(v[(a,h)][15]),v[(a,h)][16]=='15',v[(a,h)][17]=='15') for k,v in g.items() if int(v[(a,h)][15])>=0]
    d=[np.mean([np.log2(b/c) for s_,b,c,_,_ in x if s_==s]) for s in {q[0] for q in x}]
    print('relearn',an[a],nm[h],'lost',len(x),'first median',np.median([q[1] for q in x]),'relearn median',np.median([q[2] for q in x]),'reached',np.mean([q[3] for q in x]).round(2),'B still ok after',np.mean([q[4] for q in x]).round(2),'log2(first/relearn)',ci(d))
for a in (1,2):
  for h in nm:
    d=m(lambda v:np.log2(int(v[(a,h)][8])/V[(v[(a,h)][1],v[(a,h)][2],a)][0]))
    print('proactive',an[a],nm[h],'naive B median ep',np.median([V[(k[0],k[1],a)][0] for k in g]),'naive reached',np.mean([V[(k[0],k[1],a)][1]==15 for k in g]).round(2),'after A',np.median([int(v[(a,h)][8]) for v in g.values()]),'log2(after/naive)',ci(d))

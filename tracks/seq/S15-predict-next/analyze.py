import numpy as np,os
w=os.environ.get('RAW','raw')
def ci(d): d=np.array(d,float);d=d[~np.isnan(d)];return '%.2f +- %.2f (n%d)'%(d.mean(),3.5*d.std(ddof=1)/len(d)**.5,len(d))
L=[l.strip().split(',') for q in range(99000,99064) if os.path.exists(f'{w}/f_{q}.csv') for l in open(f'{w}/f_{q}.csv')]
for h in '01':
    A={l[1]:l for l in L if l[0]=='A' and l[2]==h};B={(l[1],l[3]):l for l in L if l[0]=='B' and l[2]==h};S=sorted(A);f=lambda k:np.array([float(A[s][k]) for s in S])
    print('HID',h,'n',len(S),'| item before %.3f after %.3f gain'%(f(3).mean(),f(4).mean()),ci(f(4)-f(3)),'| both seqs full',int((f(5)==2).sum()),'| crit epoch med',np.median(f(6)[f(6)>0]),'| spont A-next before %.2f after %.2f'%(f(7).mean(),f(8).mean()),ci(f(8)-f(7)),'W %.0f act %.2f'%(f(9).mean(),f(10).mean()))
    g=[s for s in S if A[s][5]=='2']
    for m,nm in (('1','same items/other order'),('2','new items')):
        b=lambda k:np.array([float(B[s,m][k]) for s in g])
        print('  B',nm,'n',len(g),'A item %.2f A full %d B item %.2f B full %d both %d'%(b(4).mean(),(b(5)==2).sum(),b(6).mean(),(b(7)==2).sum(),((b(5)==2)&(b(7)==2)).sum()),'| mixed both',sum(B[s,m][11]==B[s,m][12]=='2' for s in S),'of',len(S),'| curve',[round(np.mean([float(B[s,m][14+i]) for s in g]),2) for i in range(6)],'W',b(13).mean().round(0))
        e=np.array([[float(A[s][6]),float(B[s,m][8]),float(B[s,m][9]),float(B[s,m][10])] for s in g]);k=e[:,2]>0;lost=b(5)<2
        q=k&lost;print('     relearn: lost',lost.sum(),'reached',q.sum(),'first med',np.median(e[q,0]),'again med',np.median(e[q,2]),'log2(first/again)',ci(np.log2(e[q,0]/e[q,2])))
        q=(e[:,1]>0)&(e[:,3]>0);print('     B epochs: naive med',np.median(e[q,3]),'after A med',np.median(e[q,1]),'log2(after/naive)',ci(np.log2(e[q,1]/e[q,3])),'reached after A',(e[:,1]>0).sum(),'naive',(e[:,3]>0).sum())
    print('  new-same A item',ci([float(B[s,'2'][4])-float(B[s,'1'][4]) for s in g]))

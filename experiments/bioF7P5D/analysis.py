import csv,glob
import numpy as np
N=['0 매 틱','1 바뀔 때','2 아무 틱','3 천천히 매 틱']
R=[l.strip().split(',') for f in sorted(glob.glob('raw/*.csv')) for l in open(f)]
def g(k,c,s=None):
    v=sorted((int(r[1]),[float(x) for x in r[4 if s is not None else 3:]]) for r in R if r[0]==k and r[2]==str(c) and (s is None or r[3]==str(s)));return np.array([x for _,x in v])
def ci(d,t,s=100,u='%p'):
    d=np.array(d)*s;m=d.mean();e=3.5*d.std(ddof=1)/len(d)**.5
    print('   %s %+.2f [%.2f, %.2f]%s (n%d)'%(t,m,m-e,m+e,u,len(d)))
S={(c,s):g('S',c,s) for c in range(4) for s in range(4)};M=[g('M',c) for c in range(4)];Q=[g('Q',c) for c in range(4)];X=[g('R',c) for c in range(4)]
tot=lambda a:a[:,:4].sum(1)
print('차례로 배운 뒤 경험 1·2·3·4의 다음 하나 %, 담긴 양(0~4), 만점인 경험 수, 그때 수정 수')
for c in range(4):
    print(' ',N[c])
    for s in range(4): v=S[c,s];print('    경험 %d 뒤 %s | %.2f | %.2f | %.0f'%(s+1,' '.join('%5.1f'%x for x in 100*v[:,:4].mean(0)),tot(v).mean(),(v[:,:s+1]==1).sum(1).mean(),v[:,4].mean()))
    print('    섞어 배움 %s | %.2f | %.2f | %.0f'%(' '.join('%5.1f'%x for x in 100*M[c][:,:4].mean(0)),tot(M[c]).mean(),(M[c][:,:4]==1).sum(1).mean(),M[c][:,4].mean()))
    print('    처음부터 따로: 경험 2·3·4·다른 순서 %s'%' '.join('%.1f'%(100*g('N',c,m)[:,0].mean()) for m in (1,2,3,4)))
    print('    경험 2 뒤 둘 다 만점 %d/128 | 다른 순서: 차례 옛 %.1f 새 %.1f 둘 다 만점 %d, 섞어 옛 %.1f 새 %.1f 둘 다 만점 %d'%((S[c,1][:,:2]==1).all(1).sum(),100*X[c][:,0].mean(),100*X[c][:,1].mean(),(X[c][:,:2]==1).all(1).sum(),100*Q[c][:,0].mean(),100*Q[c][:,1].mean(),(Q[c][:,:2]==1).all(1).sum()))
print('판정 1 둘의 공존')
for c in (0,2,3): ci(S[1,1][:,0]-S[c,1][:,0],'경험 2 뒤 경험 1: 바뀔 때 - '+N[c])
ci(S[1,1][:,1]-S[0,1][:,1],'경험 2: 바뀔 때 - 매 틱')
print('판정 2 넷 뒤 담긴 양')
for c in (0,2,3): ci(tot(S[1,3])-tot(S[c,3]),'바뀔 때 - '+N[c],1,'')
print('판정 3 계속 쌓이는가');ci(tot(S[1,3])-tot(S[1,1]),'담긴 양: 경험 4 뒤 - 경험 2 뒤',1,'');ci(S[1,3][:,0]-.5,'경험 4 뒤 경험 1 - 50%')
print('판정 4 자리');ci(tot(M[1])-3,'섞어 배운 양 - 3',1,'');ci(tot(M[1])-tot(S[1,3]),'섞어 - 차례',1,'')
print('판정 5 다른 순서');ci(Q[1][:,0]-X[1][:,0],'경험 1: 섞어 - 차례')
print('보조');ci(S[1,0][:,0]-S[0,0][:,0],'경험 1 직후: 바뀔 때 - 매 틱')
for s in (1,2,3): ci(tot(S[1,s])-tot(S[1,s-1]),'바뀔 때 담긴 양: 경험 %d 뒤 - %d 뒤'%(s+1,s),1,'');ci(tot(S[0,s])-tot(S[0,s-1]),'매 틱 담긴 양: 경험 %d 뒤 - %d 뒤'%(s+1,s),1,'')
ci(tot(M[1])-tot(M[0]),'섞어 배운 양: 바뀔 때 - 매 틱',1,'')
ci(X[1][:,0]-S[1,1][:,0],'바뀔 때, 옛 기억: 다른 순서 뒤 - 새 자극 뒤');ci(X[1][:,0]-X[0][:,0],'다른 순서 뒤 옛 기억: 바뀔 때 - 매 틱')
print('새 경험을 하나 더 겪을 때 남는 비율 (바뀔 때 / 매 틱)')
for m in range(3):
    for s in range(m+1,4): print('    경험 %d: 경험 %d 뒤/%d 뒤 = %.2f / %.2f'%(m+1,s+1,s,S[1,s][:,m].mean()/S[1,s-1][:,m].mean(),S[0,s][:,m].mean()/S[0,s-1][:,m].mean()))
with open('cases.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('kind seed method v1 v2 v3 v4 v5 v6'.split());[w.writerow(r+['']*(9-len(r))) for r in R]

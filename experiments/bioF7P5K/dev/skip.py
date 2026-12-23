exec(open('/tmp/k5/h.py').read().replace('range(80500,80516)','range(80516,80548)'))
for ne in (64,128):
  print('경험',ne)
  for m,g in ((1,.5),(2,.3)):
    R={}
    for sk in (0,1,4):
        X,T,N,I,H=go('방식 %d 뺌 %d'%(m,sk),'MO',m,'GA',g,'DEL',.02,'SK',sk,NE=ne,hist=False)
        a=np.arange(ne)>=ne-ne//4;R[sk]=(X,N,I)
        c=lambda Y,lo,hi:np.array([y[(n>=lo)&(n<hi)&a].mean() if ((n>=lo)&(n<hi)&a).any() else np.nan for y,n in zip(Y,N)])
        print('   마지막 1/4의 직후: 스친 %.2f 중간 %.2f 자주 %.2f'%tuple(np.nanmean(c(I,*q)) for q in ((2,12),(12,80),(80,257))),flush=True)
# 처음 1/4의 직후(빈 회로)

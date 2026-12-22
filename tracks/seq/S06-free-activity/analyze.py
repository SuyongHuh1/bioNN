import numpy as np,os
W=os.environ.get('RAW','raw')+'/';pc=lambda x:bin(int(x)).count('1')*25
L=[l.strip().split(',') for l in open(W+'out.csv')];q=np.array([[float(x) for x in l[4:]] for l in L if l[0]=='S']);print('자유 활동 지속,A닮음,B닮음,발화율 | 학습 전 4열, 후 4열',q.mean(0).round(3),len(q))
for m,t in (('0','A 입력 반복'),('1','자유 활동')):
    for p in ('0.0003','0.003','0.03'):
        v=[l for l in L if l[0]=='U' and l[4]==p and l[5]==m];print(t,'강화율',p,'A 정확도(32/256/1024)',[round(np.mean([pc(l[6+i]) for l in v]),1) for i in range(3)])
C=[l.strip().split(',') for l in open(W+'cont.csv')]
for k,t in (('pre','학습 전'),('post','학습 후')):
    x=np.array([float(l[7]) for l in C if l[4]==k]);print(t,len(x),'꺼짐%% %.1f 80%%초과 발화%% %.1f 중간%% %.1f'%(100*(x==0).mean(),100*(x>.8).mean(),100*((x>0)&(x<=.8)).mean()))

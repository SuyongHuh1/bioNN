# 기준 회로 model.hpp에 부품을 끄는 스위치만 끼워 넣는다. 모두 켜 두면 같은 계산이다
t=open('../bioF7Q3Base1/model.hpp').read()
def r(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a);t=t.replace(a,b)
r('struct Burst{};','struct Burst{};\nstruct Off{bool adapt=0,fatigue=0,slow=0,fast=0,pay=0,noise=0,leak=0,sparse=0,spare=0,direct=0;}; inline Off off;')
r('pow(6.68/6.,uniform(g))','pow(6.68/6.,off.leak?(uniform(g),.5f):uniform(g))')
r('for(int j=0;j<N*N;j++)if(uniform(mask)>=.7865f){','for(int j=0;j<N*N;j++){int p=j/N,q=j%N;bool in=p<384,out=q>=384&&q<480;if((uniform(mask)>=.7865f&&!off.sparse)||(off.direct&&!(in&&out))||(off.spare&&(p>=480||q>=480))){')
r('connected[j]=0;initial.w[j]=0;\n        }','connected[j]=0;initial.w[j]=0;\n        }}')
r('fast+=1.156f;','fast+=off.fast?0:1.156f;')
r('.02f*(2*uniform(s.rng)-1)*2','(off.noise?0:.02f)*(2*uniform(s.rng)-1)*2')
r('s.adapt[i]=max(.2f-threshold,s.adapt[i]-.02848f*.004726f);','if(!off.adapt)s.adapt[i]=max(.2f-threshold,s.adapt[i]-.02848f*.004726f);')
r('s.v[i]=0;s.fatigue[i]+=.2f;','s.v[i]=0;if(!off.fatigue)s.fatigue[i]+=.2f;')
r('s.adapt[i]=min(2.f,s.adapt[i]+.02848f);','if(!off.adapt)s.adapt[i]=min(2.f,s.adapt[i]+.02848f);')
r('s.slow+=.01503f*','s.slow+=(off.slow?0:.01503f)*')
r('if(learn)for(int q=0;q<N;q++)w[q]*=1-.02291f;','if(learn&&!off.pay)for(int q=0;q<N;q++)w[q]*=1-.02291f;')
open('model.hpp','w').write(t)
k=open('../bioF7Q3Base1/tasks.hpp').read();open('tasks.hpp','w').write(k)

#include "base.h"
void train(State &z,const Net&n,int gap,int a,int rev,int task,int d,int duration){
 int h=a/2,b=a%2,y=rev^b^(task*h);
 prime(z,n,h,gap,true);
 for(int l=0;l<duration;l++){
 bool cue=l<6,target=l>=d&&l<d+6;
 z.step(n,3,0,b,target?y:-1,cue||target,true,-2,!cue&&target);
 }}
struct Score{double acc=0,win=0,both=1;};
Score test(const State& z,const Net&n,const V&t,int gap,int rev,int task){
 Score s;
 for(int h:{0,1}){auto p=probe(z,n,t,rev^(task*h),h,gap);
 s.acc+=p.acc*.5;s.win+=p.win*.5;s.both*=p.sim>0;}
 return s;
}

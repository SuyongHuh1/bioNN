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
int main(int argc,char**argv){
 int id=atoi(argv[1]);ofstream f("runs"+to_string(id)+".csv");f<<setprecision(12);
 f<<"seed,gap,rev,xor_task,fixed,d,acc,win,both,first\n";
 for(int start:{13000,15000})for(int seed=start+id;seed<start+512;seed+=8){
 Net n(seed,0);State blank;V t=response(blank,n,0,0,true);
 mt19937 g(seed+4182);int order[16][4];
 for(auto &a:order){iota(a,a+4,0);shuffle(a,a+4,g);}
 for(int gap:{0,8})for(int rev:{0,1})for(int task:{1,0})for(int fixed:{0,1})for(int d:{0,1,2,4,8,16}){
 int duration=fixed?28:12+d;
 State z,c;double first=0;
 for(int j=0;j<16;j++)for(int k=0;k<4;k++){
 int a=order[j][k];train(z,n,gap,a,rev,task,d,duration);
 if(j+k==0){
 train(c,n,gap,a,1-rev,task,d,duration);
 first=test(z,n,t,gap,rev,task).acc-test(c,n,t,gap,rev,task).acc;
 }}
 auto s=test(z,n,t,gap,rev,task);
 f<<seed<<','<<gap<<','<<rev<<','<<task<<','<<fixed<<','<<d<<','<<s.acc<<','<<s.win<<','<<s.both<<','<<first<<'\n';
 }}}

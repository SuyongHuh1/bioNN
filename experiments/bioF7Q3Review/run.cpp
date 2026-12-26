// 부품을 하나씩 빼고 배우게 한 뒤 재는 검토용 코드. ./run 시드 과제 표 끌것,끌것
#include "tasks.hpp"
int shiftB=0,late=0; // 시험할 때만 둘째 자극을 옮김 / 배움과 시험 모두 결과를 늦춤
struct Ep:Episode{};
unsigned sig(const Episode& e,int t,bool train,bool test){int st[3]={0,7+(test?shiftB:0),16+late};for(int k=0;k<(train?3:2);k++)if(t>=st[k]&&t<st[k]+3)return 1u<<e.channels[k];return 0;}
int main(int c,char**v){int seed=stoi(v[1]);string task=v[2],table=v[3],o=c>4?v[4]:"";
 auto has=[&](string s){return (","+o+",").find(","+s+",")!=string::npos;};
 off.adapt=has("adapt");off.fatigue=has("fatigue");off.slow=has("slow");off.fast=has("fast");off.pay=has("pay");off.noise=has("noise");off.leak=has("leak");off.sparse=has("sparse");off.spare=has("spare");off.direct=has("direct");
 if(has("late8"))late=8;if(has("late16"))late=16;
 Circuit C(seed,has("rdelay")?0:37);State s=C.initial;Set W=pairs(table,false),R=pairs(table,true),T=W;vector<Episode> held;
 if(task=="joint")W.insert(W.end(),R.begin(),R.end());
 if(task=="hold"){ // A마다 하나씩, B마다 하나씩, 두 결과에서 둘씩 빼 둔다
  mt19937 q(seed+55);vector<int> p{0,1,2,3};int n;do{shuffle(p.begin(),p.end(),q);n=0;for(int a=0;a<4;a++)n+=table[4*a+p[a]]=='1';}while(n!=2);Set K;for(int a=0;a<4;a++)for(int b=0;b<4;b++)(p[a]==b?held:K).push_back(W[4*a+b]);W=T=K;}
 mt19937 order(seed+714);vector<int> f,ids(W.size());iota(ids.begin(),ids.end(),0);double act=0,tk=0;
 try{for(int j=0;j<200;j++)C.step(s,0,true,f);
  for(int r=0;r<120;r++){shuffle(ids.begin(),ids.end(),order);for(int b:ids){int L=16+late+30+order()%60;for(int t=0;t<L;t++){C.step(s,sig(W[b],t,true,false),true,f);act+=f.size();tk++;}}}
 }catch(Burst&){printf("%d,%s,%s,all,0,0,1\n",seed,task.c_str(),o.c_str());return 0;}
 auto test=[&](const Set& Q,const char*nm){mt19937 g(seed+991);int ok=0,sil=0,m=0;for(int r=0;r<5;r++)for(auto&e:Q){State z=s;z.rng.seed(g());int n[2]={};for(int t=0;t<50;t++)C.step(z,0,false,f);for(int t=0;t<22+late;t++){C.step(z,sig(e,t,false,true),false,f);if(t>=12+late)for(int i:f)if(i/48==8||i/48==9)n[i/48-8]++;}int y=e.channels[2]-8;ok+=n[y]>n[1-y];sil+=n[0]+n[1]==0;m++;}printf("%d,%s,%s,%s,%.4f,%.4f,0\n",seed,task.c_str(),o.c_str(),nm,ok/(double)m,sil/(double)m);};
 test(T,"seen");if(task=="hold")test(held,"new");if(task=="joint")test(R,"reverse");
 if(has("shift"))for(int d:{-3,-2,-1,1,2,3}){shiftB=d;test(T,("shift"+to_string(d)).c_str());}
}

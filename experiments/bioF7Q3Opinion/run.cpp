// 의견을 위한 점검. ./run 시드 끌것 흔들림 사이자극수 자극간격  (결과는 늘 B가 시작한 지 9틱 뒤)
// A 넷(채널 0~3) x B 둘(4, 5)의 xor. 방해 자극은 채널 6, 7, 10, 11에서 매번 아무렇게나
#include "model.hpp"
using namespace base1;
int main(int c,char**v){int seed=stoi(v[1]);string o=v[2];int jit=stoi(v[3]),nd=stoi(v[4]),gap=stoi(v[5]);const bool blank=c>6&&stoi(v[6]); // blank: 방해 자극 자리를 비워 둠
 auto has=[&](string s){return (","+o+",").find(","+s+",")!=string::npos;};off.fatigue=has("fatigue");off.slow=has("slow");off.noise=has("noise");off.leak=has("leak");off.sparse=has("sparse");off.direct=has("direct");
 Circuit C(seed,37);State s=C.initial;mt19937 h(seed+7);vector<int> ga{0,0,1,1},gb{0,1};shuffle(ga.begin(),ga.end(),h);shuffle(gb.begin(),gb.end(),h);
 mt19937 od(seed+714);const int D[4]={6,7,10,11};vector<int> f;struct E{int t[8],ch[8],n,end,y;};
 auto make=[&](int b,mt19937&g){E e;e.n=0;auto put=[&](int t,int ch){e.t[e.n]=t;e.ch[e.n++]=ch;};put(0,b/2);int t=0;for(int k=0;k<nd;k++){t+=gap;int ch=D[g()%4];if(!blank)put(t,ch);}t+=gap;if(jit)t+=(int)(g()%(2*jit+1))-jit;put(t,4+b%2);e.end=t+9;e.y=ga[b/2]^gb[b%2];return e;};
 auto sig=[&](const E&e,int t,bool tr){for(int k=0;k<e.n;k++)if(t>=e.t[k]&&t<e.t[k]+3)return 1u<<e.ch[k];return tr&&t>=e.end&&t<e.end+3?1u<<(8+e.y):0u;};
 vector<int> ids(8);iota(ids.begin(),ids.end(),0);
 try{for(int j=0;j<200;j++)C.step(s,0,true,f);for(int r=0;r<240;r++){shuffle(ids.begin(),ids.end(),od);for(int b:ids){E e=make(b,od);int L=e.end+30+od()%60;for(int t=0;t<L;t++)C.step(s,sig(e,t,true),true,f);}}}catch(Burst&){printf("%d,%s,%d,%d,%d,%d,0,0,1\n",seed,o==""?"base":"simple",jit,nd,gap,blank);return 0;}
 mt19937 g(seed+991);int ok=0,sil=0,m=0;for(int r=0;r<10;r++)for(int b=0;b<8;b++){E e=make(b,g);State z=s;z.rng.seed(g());int n[2]={};for(int t=0;t<50;t++)C.step(z,0,false,f);for(int t=0;t<e.end+6;t++){C.step(z,sig(e,t,false),false,f);if(t>=e.end-4)for(int i:f)if(i/48==8||i/48==9)n[i/48-8]++;}ok+=n[e.y]>n[1-e.y];sil+=n[0]+n[1]==0;m++;}
 printf("%d,%s,%d,%d,%d,%d,%.4f,%.4f,0\n",seed,o==""?"base":"simple",jit,nd,gap,blank,ok/(double)m,sil/(double)m);}

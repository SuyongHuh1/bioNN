// 개발용: xor를 배우는 동안 무리마다 얼마나 켜지고 억제가 언제 터지나. ./peek 시드 [값]
#include "model.hpp"
int main(int c,char**v){int seed=atoi(v[1]);for(int i=2;i+1<c;i+=2){if(!P.count(v[i])){puts(v[i]);return 1;}P[v[i]]=atof(v[i+1]);}
 vector<int> role(10,0);role[8]=role[9]=1;Net C(seed,10,role);State s=C.s0;vector<int> f;mt19937 q(seed);const int N0=10*C.SZ;
 for(int r=0;r<960;r++){int a=q()%4,b=q()%4,y=(a/2)^(b/2),L=46+q()%60;double st=0,in=0,o=0,bg=0,vol=0;double e0=s.e;double inq=0;for(int t=0;t<L;t++){u64 x=0;if(t<3)x|=1ull<<a;if(t>=7&&t<10)x|=1ull<<(4+b);if(t>=16&&t<19)x|=1ull<<(8+y);C.step(s,x,true,f);for(int i:f){if(i>=N0){in++;if(t>40)inq++;}else if(i/C.SZ>=8)(t>=14&&t<22?o:bg)++;else (t<12?st:bg)++;}}
  double w=0,wy=0,ws=0;if(r==0||r==3||r==10||r==30||r==100||r==300||r==959){for(int i=N0;i<C.N;i++)for(int j=N0;j<C.N;j++)w+=s.w[i*C.N+j];for(int i=N0;i<C.N;i++)for(int j=8*C.SZ;j<N0;j++)wy+=s.w[i*C.N+j];double fa=0,vm=0;for(int j=0;j<N0;j++)fa+=s.fa[j];
   printf("경험 %d: 자극 %.0f 결과 %.0f 딴때 %.0f 안쪽 %.0f(조용할 때 틱마다 %.1f) 억제 %.1f번 | 안쪽끼리 %.1f 안쪽->결과 %.1f(세포마다) 자극·결과 세포의 지침 %.2f\n",r,st,o,bg,in,inq/(L-41),s.e-e0,w/(C.N-N0),wy/96,fa/N0);}}
}

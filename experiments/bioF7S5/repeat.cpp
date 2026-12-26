// 안쪽 활동이 되풀이해서 같은 길을 가나. ./repeat 시드 [값]. xor(결과를 48틱 늦춤)를 배운 뒤 첫 자극만 주고 8틱마다,
// 켜진 안쪽 세포의 닮음(코사인)을 같은 자극끼리와 다른 자극끼리 견준다. 배우기 전 것도 함께
#include "model.hpp"
int main(int c,char**v){int seed=atoi(v[1]);for(int i=2;i+1<c;i+=2){if(!P.count(v[i])){puts(v[i]);return 1;}P[v[i]]=atof(v[i+1]);}
 vector<int> role(10,0);role[8]=role[9]=1;Net C(seed,10,role);State s=C.s0,s0=s;vector<int> f;mt19937 q(seed);const int N0=10*C.SZ,NI2=C.N-N0;
 auto show=[&](State&b,const char*nm){const int A=4,T=12;vector<vector<vector<float>>> M(A*T,vector<vector<float>>(9,vector<float>(NI2,0)));mt19937 g(seed+3);double rest=0;for(int a=0;a<A;a++)for(int r=0;r<T;r++){State z=b;z.g.seed(g());for(int t=0;t<60;t++){C.step(z,0,false,f);if(t>=52)rest+=f.size();}for(int t=0;t<72;t++){C.step(z,t<3?1ull<<a:0,false,f);for(int i:f)if(i>=N0)M[a*T+r][t/8][i-N0]++;}}
  printf("%s 쉴 때 %.1f |",nm,rest/A/T);for(int w=0;w<9;w++){double S[2]={},n[2]={},cnt=0;for(int x=0;x<A*T;x++){for(float k:M[x][w])cnt+=k;for(int y=0;y<x;y++){double xy=0,xx=0,yy=0;for(int k=0;k<NI2;k++){xy+=M[x][w][k]*M[y][w][k];xx+=M[x][w][k]*M[x][w][k];yy+=M[y][w][k]*M[y][w][k];}if(xx*yy>0){int d=x/T!=y/T;S[d]+=xy/sqrt(xx*yy);n[d]++;}}}printf(" %d틱 %.0f개 %.0f/%.0f",w*8,cnt/A/T,n[0]?100*S[0]/n[0]:0,n[1]?100*S[1]/n[1]:0);}puts("");};
 try{if(!getenv("SHORT"))show(s0,"배우기 전");for(int r=0;r<16*120;r++){int a=q()%4,b=q()%4,y=(a/2)^(b/2),L=64+30+q()%60;for(int t=0;t<L;t++){u64 x=0;if(t<3)x|=1ull<<a;if(t>=7&&t<10)x|=1ull<<(4+b);if(t>=64&&t<67)x|=1ull<<(8+y);C.step(s,x,true,f);}}show(s,"배운 뒤");}catch(Burst&){puts("폭주");}
}

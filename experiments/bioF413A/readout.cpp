#include "base.h"
struct Stats{double any=0,xor1=0,fit=0,test=0,perfect=0;};
void score(Stats &s,int X[20][112],int d){
 double M[4][5]={},avg[112]={};int y[]={1,-1,-1,1};bool any=false,xor1=false;
 for(int j=0;j<d;j++){
 int code=0;for(int i=0;i<4;i++){avg[j]+=.25*X[i][j];code+=X[i][j]<<i;}
 any|=__builtin_popcount(code)%2;xor1|=code==6||code==9;
 }
 s.any+=any;s.xor1+=xor1;
 for(int i=0;i<4;i++){
 M[i][4]=y[i];M[i][i]=.01;
 for(int k=0;k<4;k++)for(int j=0;j<d;j++)M[i][k]+=(X[i][j]-avg[j])*(X[k][j]-avg[j]);
 }
 for(int i=0;i<4;i++){
 double p=M[i][i];for(int j=i;j<5;j++)M[i][j]/=p;
 for(int k=0;k<4;k++)if(i!=k){double r=M[k][i];for(int j=i;j<5;j++)M[k][j]-=r*M[i][j];}
 }
 double w[112]={};
 for(int k=0;k<4;k++)for(int j=0;j<d;j++)w[j]+=M[k][4]*(X[k][j]-avg[j]);
 double fit=0;
 for(int i=0;i<20;i++){
 double a=0;for(int j=0;j<d;j++)a+=w[j]*(X[i][j]-avg[j]);
 a*=y[i%4];double hit=abs(a)<1e-7?.5:a>0;
 if(i<4)fit+=hit/4;else s.test+=hit/16;
 }
 s.fit+=fit;s.perfect+=fit==1;
}
int main(int argc,char**argv){
 int id=atoi(argv[1]);ofstream f("read"+to_string(id)+".csv");
 f<<"seed,gap,kind,single,xor,fit,test,perfect,everXor,everSingle\n";
 for(int start:{12000,13000})for(int seed=start+id;seed<start+512;seed+=8)for(int gap:{0,8}){
 Net n(seed,0);State u[20];vector<Net> nets(20,n);
 for(int i=0;i<20;i++){
 prime(u[i],n,(i%4)/2,gap,false);nets[i]=n;
 int k=i/4;if(k)for(int j=0;j<8;j++)if((n.pat[0][0][j]^(i%2))&&!--k){nets[i].pat[0][0][j]^=1;break;}
 }
 int rand8[112];iota(rand8,rand8+112,16);mt19937 rng(seed+76100);shuffle(rand8,rand8+112,rng);
 Stats s[10];
 for(int l=0;l<10;l++){
 for(int i=0;i<20;i++)u[i].step(nets[i],3,0,i%2,-1,l<6,false,-2);
 if(l<2)continue;
 for(int m=0;m<10;m++){
 int X[20][112],d=m==0?112:8;
 for(int i=0;i<20;i++)for(int j=0;j<d;j++){
 auto &a=u[i];
 if(m<2)X[i][j]=a.x[(a.t-1)%4][m?rand8[j]:16+j];
 else{assert(j<8);auto e=n.e[2*(m-2)+1][j];X[i][j]=a.x[(a.t+3-e.d)%4][e.j];}
 }
 score(s[m],X,d);
 }}
 for(int m=0;m<10;m++){
 auto a=s[m];f<<seed<<','<<gap<<','<<m<<','<<a.any/8<<','<<a.xor1/8<<','<<a.fit/8<<','<<a.test/8<<','<<a.perfect/8<<','<<(a.xor1>0)<<','<<(a.any>0)<<'\n';
 }
 }}

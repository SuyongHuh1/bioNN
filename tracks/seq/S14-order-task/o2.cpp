
#include "common2.h"
const int U=48;double LAM=0,INC=1,DEC=exp(-1/16.),rate0=.0625;int VER=0,NL=1;double LP[12];
int PT[8][4][3][8];int nseg,SB[3];// memory,row,segment,bit
bool okc[N];int dO[N];
struct G{Net*n;int src[N][8],del[N][8],w[N][8];float th[N];int TH[N];int x[31][N];float I[31][N],v[31][N],te[31][N];mt19937 g,ord;int W=0;
 void setTH(){for(int i=0;i<N;i++)TH[i]=(int)ceil(th[i]-1e-4)*U;}
 int run(int m,int r,int end){auto&n=*this->n;memset(x,0,sizeof(int)*3*N);static float z[N],p[N];memset(z,0,sizeof z);memset(p,0,sizeof p);
  for(int t=0;t<end;t++){int sg=0;while(sg<nseg-1&&t>=SB[sg])sg++;for(int i=0;i<N;i++){int y=0;for(int k=0;k<8;k++)y+=w[i][k]*x[t+3-del[i][k]][src[i][k]];
    float V=y+LAM*p[i];v[t+3][i]=V;te[t+3][i]=LAM>0?TH[i]+z[i]:(int)ceil((TH[i]+z[i])/U-1e-4)*U;
    int o=n.in[i]>=0&&t<10?PT[m][r][sg][n.in[i]]:n.out[i]>=0&&t<4?0:V>=te[t+3][i];x[t+3][i]=o;p[i]=o?0:V;z[i]=z[i]*DEC+INC*U*o;}}
  int s=0;for(int t=14;t<22&&end==22;t++)for(int j=0;j<8;j++)s+=(2*x[t+3][n.idx[j]]-1)*(1-2*n.pat[0][1][j]);return s>0;}
 bool tg(int y,int r){return VER?y^(r/2)^(r%2):y^(r%2);}
 int check(int m,int y){int k=0;for(int r=0;r<4;r++)k|=(run(m,r,22)==tg(y,r))<<r;return k;}
 bool upd(int m,int r,int y){if(run(m,r,22)==tg(y,r))return true;auto&n=*this->n;static float back[25][N],sc[N*8];memset(back,0,sizeof back);memset(sc,0,sizeof sc);auto mg=[](float a,float b){return a+(1.f-a)*b;};
  for(int t=14;t<22;t++)for(int j=0;j<8;j++)back[t+3][n.idx[j]]=1;
  for(int t=21;t>=0;t--)for(int i=0;i<N;i++){float a=back[t+3][i];if(!a||(t<10&&n.in[i]>=0)||(t<4&&n.out[i]>=0))continue;float V=v[t+3][i],T_=te[t+3][i];int y=x[t+3][i];
   float mr=y?(V-T_)/U:max(0.f,(T_-U-V)/U);float soft=a/((1+mr)*(1+mr));
   for(int L=0;L<NL&&t-L>=0;L++){if(L&&(x[t+3-L][i]))break;float f=LP[L];
    for(int k=0;k<8;k++){int j=src[i][k],p=t-L+3-del[i][k],b=x[p][j],ww=w[i][k];
     if(p>=3){bool hit=(V+(1-2*b)*ww*f>=T_)!=y;back[p][j]=mg(back[p][j],hit?a:soft*.25f*f);}
     if(!b||!okc[i])continue;float d=(abs(ww)==U?U:-U)*n.sign[j]*f;float u=(V+d>=T_)!=y?a:soft*.25f*f;sc[i*8+k]=mg(sc[i*8+k],u);}}}
  for(int q=0;q<N*8;q++)if(sc[q]>0&&double(g())/4294967296.<-expm1(-rate0*sc[q])){int&u=w[q/8][q%8];int s=u>0?1:-1;u=s*(abs(u)==U?2*U:U);W++;}return false;}
 bool stop=false;int learn(vector<pair<int,int>>ms,int cap){vector<int>o(4*ms.size());stop=false;int e=0;while(!stop&&e<cap){iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),ord);stop=true;for(int q:o)stop&=upd(ms[q/4].first,q%4,ms[q/4].second);e++;}return e;}
};
int main(int ac,char**av){int seed=atoi(av[1]);LAM=atof(av[2]);VER=atoi(av[3]);LP[0]=1;rate0*=1-LAM;while(NL<12&&LAM>0&&(LP[NL]=LP[NL-1]*LAM)>.1)NL++;
 Net n(seed,N,16);if(!ports(n,seed,4)){cout<<"S,"<<seed<<endl;return 0;}static G a,z,b;a.n=&n;
 for(int i=0;i<N;i++){a.th[i]=n.th[i]-.5;for(int k=0;k<8;k++){a.src[i][k]=n.e[i][k].j;a.del[i][k]=n.e[i][k].d;a.w[i][k]=U*n.sign[n.e[i][k].j];}}
 for(int j=0;j<N;j++)dO[j]=n.out[j]>=0?0:999;bool ch=true;while(ch){ch=false;for(int j=0;j<N;j++)for(int k=0;k<8;k++){int s=a.src[j][k];if(dO[s]>dO[j]+1){dO[s]=dO[j]+1;ch=true;}}}
 for(int i=0;i<N;i++)okc[i]=n.in[i]<0&&n.out[i]<0&&dO[i]>=3&&dO[i]<999;
 int nt=1;mt19937 gen(seed+578654);
 if(VER){nseg=2;SB[0]=4;for(int r=0;r<4;r++)for(int i=0;i<8;i++)PT[0][r][0][i]=n.pat[1][0][i]^(r/2),PT[0][r][1][i]=n.pat[0][0][i]^(r%2);
  int A[2][8];for(int t=0;t<2;t++){array<int,8>p;copy(n.pat[t][0],n.pat[t][0]+8,p.begin());int ip;do{shuffle(p.begin(),p.end(),gen);ip=0;for(int i=0;i<8;i++)ip+=p[i]&&n.pat[t][0][i];}while(ip!=2);copy(p.begin(),p.end(),A[t]);}
  for(int r=0;r<4;r++)for(int i=0;i<8;i++)PT[1][r][0][i]=A[1][i]^(r/2),PT[1][r][1][i]=A[0][i]^(r%2);}
 else{nseg=3;SB[0]=3;SB[1]=6;nt=3;int S[2][3][8];for(int s=0;s<2;s++)for(int q=0;q<3;q++){array<int,8>p;for(int i=0;i<8;i++)p[i]=i%2;bool good;do{shuffle(p.begin(),p.end(),gen);good=true;for(int l=0;l<q;l++){int ip=0;for(int i=0;i<8;i++)ip+=p[i]&&S[s][l][i];good&=ip==2;}
     if(s)for(int l=0;l<3;l++){int ip=0;for(int i=0;i<8;i++)ip+=p[i]&&S[0][l][i];good&=ip!=0&&ip!=4;}}while(!good);copy(p.begin(),p.end(),S[s][q]);}
  int O[3][2][3]={{{0,1,2},{1,0,2}},{{1,2,0},{2,1,0}},{{0,1,2},{1,0,2}}};for(int m=0;m<3;m++)for(int r=0;r<4;r++)for(int g=0;g<3;g++)for(int i=0;i<8;i++)PT[m][r][g][i]=S[m==2][O[m][r%2][g]][i]^(r/2);}
 {mt19937 g(seed+88800);vector<int>o(4*nt);iota(o.begin(),o.end(),0);for(int bl=0;bl<(VER?8:4);bl++){shuffle(o.begin(),o.end(),g);for(int q:o){a.setTH();a.run(q/4,q%4,T);for(int i=0;i<N;i++){int s=0;for(int t=4;t<T;t++)s+=a.x[t+3][i];if(n.in[i]<0)a.th[i]=clamp(a.th[i]+.5f*(s/24.f-.15f),1.f,6.f);}}}a.setTH();}
 for(int rev:{0,1}){int yb=seed%2;z=a;z.g.seed(seed+6666);z.ord.seed(seed+2222);int m0=z.check(0,rev);int e0=z.learn({{0,rev}},32),m1=z.check(0,rev),e=e0;if(!z.stop)e+=z.learn({{0,rev}},992);int ma=z.check(0,rev);double act=0;for(int t=4;t<22;t++)for(int i=0;i<N;i++)act+=z.x[t+3][i];
  cout<<"A,"<<seed<<','<<rev<<','<<m0<<','<<m1<<','<<ma<<','<<e<<','<<z.W<<','<<act/(18.*N)<<endl;
  if(ma==15)for(int m=1;m<(VER?2:3);m++){b=z;b.W=0;b.ord.seed(seed+102222);b.g.seed(seed+106666);int b0=b.check(m,yb);int eb=b.learn({{m,yb}},1024);cout<<"R,"<<seed<<','<<rev<<','<<m<<','<<b0<<','<<b.check(0,rev)<<','<<b.check(m,yb)<<','<<eb<<','<<b.W<<endl;}
  if(!VER)for(int m=1;m<3;m++){b=a;b.g.seed(seed+6666);b.ord.seed(seed+2222);int eb=b.learn({{0,rev},{m,yb}},512);cout<<"M,"<<seed<<','<<rev<<','<<m<<','<<b.check(0,rev)<<','<<b.check(m,yb)<<','<<eb<<endl;}
 }
}

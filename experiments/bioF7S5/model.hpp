// 부품 넷짜리 회로와 Q3Base1을 한 코드로. extra를 켜면 Q3Base1의 부품(피로, 느린 억제, 잡음, 새는 빠르기의 차이, 성긴 연결)이 모두 돌아온다
#pragma once
#include <bits/stdc++.h>
using namespace std;typedef unsigned long long u64;
struct Burst{};
inline map<string,double> P{{"PN",3},{"IL",.6},{"LOC",0},{"AG2",0},{"SC2",.6},{"VT2",10},{"GI2",.3},{"EO",0},{"EPI",-1},{"PAYI",-1},{"BR",0},{"TB",20},{"BT",3},{"PT",20},{"PR",40},{"PG",.15},{"DLR",0},{"CONT",-1},{"REST",50},{"FA0",0},{"AGE",0},{"AGT",0},{"AGD",1},{"AGL",1},{"CX",0},{"DT",0},{"PL",0},{"RD",120},{"LOOK",0},{"INW",0},{"INP",.1},{"INR",-1},{"IND",0},{"SP",1},{"SPE",1},{"EVEN",0},{"SEND",0},{"NEAR",0},{"DN",8},{"OV",0},{"JT",0},{"extra",0},{"spare",0},{"NEWR",0},{"EP",0},{"FA",0},{"TF",31.53},{"NOI",0},{"SCI",.5},{"CUTA",0},{"GT",7},{"DLY",1},{"direct",0},{"SZ",48},{"TH",1.351},{"W0",.03523},{"ETA",.09667},{"TX",1.815},{"PAY",.02291},{"HR",.02848},{"HP",.004726},{"HX",2},{"GI",1.156},{"VT",6},{"ES",.9},{"DM",19},{"TA",6.33},{"SC",.5}};
constexpr int NI=120,R=128;
struct State{vector<float> b2;double G2=1;/*AG2: 안쪽이 스스로 낸 신호는 따로 낡음*/vector<float> bi2,vi2;/*안쪽의 억제*/vector<float> br,df;vector<short> pl;vector<unsigned char> du;/*가지에 모인 것, 배운 전달 시간, 가지가 열린 채 남은 틱(음수면 쉬는 중), 지금 쓰는 전달 시간*/double G=1,e=0;/*AGE: 가는 중인 신호의 배율과 지금까지 터진 억제의 합*/vector<float> eh;vector<float> pr,w,v,fa,ad,buf,vi,bi;vector<__uint128_t> h;mt19937 g;int t=0;float S=0;double ema=0;};
inline float U(mt19937&g){return g()/4294967296.f;}
struct Net{
 int N,SZ,DM;vector<unsigned char> d,on;vector<float> lk,wi;float X[128];State s0;bool extra;vector<u64> mem;vector<int> rch;const vector<char>*mute=nullptr;/*시험 때만 끄는 세포*/
 // role: 0 자극, 1 결과, 2 남는 세포
 Net(int seed,int ch,const vector<int>& role){SZ=P["SZ"];DM=P["DM"];extra=P["extra"];N=ch*SZ+(int)P["spare"];const float W0=P["W0"];
  auto&g=s0.g;g.seed(seed*977+5);for(int k=0;k<128;k++)X[k]=exp(-k/P["TX"]);
  s0.w.resize(N*N);d.resize(N*N);on.assign(N*N,1);lk.resize(N);wi.resize(N*NI);s0.v.assign(N,0);s0.fa.assign(N,0);s0.pr.assign(N,0);s0.ad.assign(N,0);s0.buf.assign(R*N,0);s0.vi.assign(NI,0);s0.bi.assign(R*NI,0);s0.h.assign(N,0);s0.eh.assign(256,0);if(P["AG2"]>0)s0.b2.assign(R*N,0);if(P["LOC"]>0)s0.vi2.assign(NI,0),s0.bi2.assign(R*NI,0);s0.br.assign(N,0);s0.pl.assign(N,0);
  for(auto&w:s0.w)w=W0*2*U(g);for(auto&x:d)x=1+g()%19;
  mt19937 q0(seed+31337);for(int i=0;i<N;i++){s0.w[i*N+i]=0;float u=U(g);lk[i]=extra?exp(-1/(6.*pow(6.68/6.,u))):exp(-1/P["TA"]);int m=P["DLY"];if(m==1)fill_n(d.begin()+i*N,N,1+(int)(fmod(i*.6180339887,1.)*DM));if(m==2)fill_n(d.begin()+i*N,N,1+((37*i)%580)%DM);if(m==3)fill_n(d.begin()+i*N,N,1+q0()%DM);if(m==4)fill_n(d.begin()+i*N,N,1+((37*i)%N)%DM);if(m==0)for(int j=0;j<N;j++)d[i*N+j]=1+q0()%DM;}
  // 먼 연결일수록 드묾. DT: 걸리는 시간이 지수로 드물어지는 빠르기, PL: 거듭제곱(1/d^PL). 끝은 DM
  if(P["DT"]>0||P["PL"]>0){vector<double> cu(DM+1,0);for(int k=1;k<=DM;k++)cu[k]=cu[k-1]+(P["DT"]>0?exp(-(k-1)/P["DT"]):pow(k,-P["PL"]));mt19937 qd(seed*41+11);for(auto&x:d){double u=qd()/4294967296.*cu[DM];int k=1;while(k<DM&&cu[k]<=u)k++;x=k;}}
  rch.assign(N,DM);mt19937 qn(seed*13+77);if(P["NEAR"]>0)for(int j=0;j<N;j++)if(U(qn)<P["NEAR"]){rch[j]=P["DN"];for(int i=0;i<N;i++)d[i*N+j]=1+qn()%(int)P["DN"];}
  if(P["EVEN"]>0)for(int j=0;j<N;j++){const int m=max(1,(int)(P["EVEN"]+U(qn)*(DM+1-P["EVEN"])));rch[j]=m;for(int i=0;i<N;i++)(P["SEND"]?d[j*N+i]:d[i*N+j])=1+qn()%m;}
  mem.assign(N,0);for(int i=0;i<N;i++)if(i/SZ<min(ch,64))mem[i]=1ull<<(i/SZ);if(P["OV"]>0){int nS=0;for(int r:role)nS+=r==0;for(int i=0;i<nS*SZ;i++)mem[i]=0;for(int c=0;c<nS;c++)for(int k=0;k<SZ;k++){int i=c*SZ+k;if(U(qn)<P["OV"])do i=qn()%(nS*SZ);while(i/SZ==c||mem[i]>>c&1);mem[i]|=1ull<<c;}} // 겹치는 자극: 세포의 일부를 다른 자극과 나눔
  for(float&w:wi)w=2*U(g);mt19937 q(seed*31+7);mt19937 qs(seed*17+3);auto kind=[&](int i){return i/SZ<ch?role[i/SZ]:2;};
  for(int j=0;j<N*N;j++){bool cut=U(q)>=.7865f&&extra;if(P["SP"]<1&&U(qs)>=P["SP"])cut=1;if(P["CUTA"]>0&&j/N<P["CUTA"]*SZ)cut=1;if(P["direct"]&&!(kind(j/N)==0&&kind(j%N)==1))cut=1;if(cut)on[j]=0,s0.w[j]=0;}
  // 진단: A에서 나가는 연결을 어디로 가느냐로 나눠 처음부터 끊음. 1 A->g, 2 A->B, 4 A->결과, 8 A끼리, 16 g->결과, 32 P->k
  if(int m=P["CX"])for(int j=0;j<N*N;j++){int a=j/N/SZ,b=j%N/SZ;bool A=a<8;if((m&1&&A&&(b==12||b==13))||(m&2&&A&&b>=8&&b<12)||(m&4&&A&&b>=18)||(m&8&&A&&b<8)||(m&16&&(a==12||a==13)&&b>=18)||(m&32&&(a==14||a==15)&&b==17))on[j]=0,s0.w[j]=0;}
  // 태어날 때부터 이어진 안쪽: 자극과 안쪽 세포가 안쪽 세포에 성기게, 세게 이어져 있다. 그 뒤로는 같은 규칙으로 바뀐다
  if(P["INW"]>0){mt19937 qi(seed*23+9);const double rw=P["INR"]<0?P["INW"]:P["INR"];for(int j=0;j<N*N;j++){int a=j/N,b=j%N;if(a==b||kind(b)!=2||kind(a)==1)continue;if(U(qi)<P["INP"])s0.w[j]=(kind(a)==2?rw:P["INW"])*2*U(qi),on[j]=1;}if(P["IND"]>0)for(int j=0;j<N*N;j++)if(kind(j/N)==2&&kind(j%N)==2)d[j]=1+qi()%(int)P["IND"];}  s0.du=d;if(P["DLR"]>0)s0.df.assign(d.begin(),d.end());}
 void step(State&s,u64 ext,bool learn,vector<int>&f)const{
  static const float IL=P["IL"];// 억제 세포가 틱마다 남기는 몫. 작을수록 한꺼번에 온 것에만 터진다
  static const float TH=P["TH"],ETA=P["ETA"],PAY=P["PAY"],HR=P["HR"],HP=P["HP"],HX=P["HX"],GI=P["GI"],VT=P["VT"],ES=P["ES"],SC=P["SC"]*pow(P["SP"],-P["SPE"]),EP=P["EP"],FA=P["FA"],kF=exp(-1/P["TF"]),SCI=P["SCI"],NOI=P["NOI"],AGE=P["AGE"],BR=P["BR"],kB=exp(-1/P["TB"]),BT=P["BT"],PG=P["PG"],DLR=P["DLR"],AGT=P["AGT"]/*대조: 사건 대신 틱마다 이만큼 낡음*/;static const float EO=P["EO"]/*문턱의 이만큼까지는 예상으로 치지 않음*/,EPI=P["EPI"],PAYI=P["PAYI"]/*진단: 안쪽 세포만 다른 값*/;static const int IN0=P["EPI"]>=0||P["PAYI"]>=0?N-(int)P["spare"]:N;static const int PT=P["PT"],PR=P["PR"],DMX=P["DM"];static const bool AGD=P["AGD"],AGL=P["AGL"];/*대조: 보내는 신호만, 배움의 흔적만*/static const bool NEWR=P["NEWR"];
  int sl=s.t%R;float ih=0;for(int k=0;k<NI;k++){float&a=s.bi[sl*NI+k];s.vi[k]=s.vi[k]*IL+a;a=0;if(s.vi[k]>=VT)s.vi[k]=0,ih+=GI;}
  // LOC: 안쪽 세포에는 안쪽만의 억제가 따로 있다. 바깥 사건이 터뜨린 억제는 모두에게, 안쪽이 터뜨린 억제는 안쪽에만 닿는다
  static const bool LOC=P["LOC"]>0;static const int INN=LOC?N-(int)P["spare"]:N;static const float SC2=P["SC2"],VT2=P["VT2"],GI2=P["GI2"];float ih2=0;if(LOC)for(int k=0;k<NI;k++){float&a=s.bi2[sl*NI+k];s.vi2[k]=s.vi2[k]*IL+a;a=0;if(s.vi2[k]>=VT2)s.vi2[k]=0,ih2+=GI2;}
  // 신호는 시간이 아니라 사건으로 낡는다. 억제 세포가 터진 만큼 가는 중이던 신호가 모두 같은 비율로 옅어진다. 지금 닿는 신호는 이번 틱의 억제를 겪지 않는다
  static const float AG2=P["AG2"];static const int N2=AG2>0?N-(int)P["spare"]:N;float inv=1,inv2=1,fac[256],fac2[256];if(AGE>0){const double e0=s.e;inv=AGD?1/s.G:1;inv2=1/s.G2;const double fr=AGT>0?AGT:ih/GI/NI;s.e+=fr;s.G*=exp(AGE*fr);if(AG2>0)s.G2*=exp(AG2*fr);s.eh[s.t&255]=s.e;if(learn)for(int a=0;a<256;a++){const double q=max(0.,e0-s.eh[(s.t-a)&255]);fac[a]=a?exp(-AGE*q):1;if(AG2>0)fac2[a]=a?exp(-AG2*q):1;}}
  f.clear();s.S*=float(exp(-1./65.49));const float noise=extra?.02f:NOI;
  for(int i=0;i<N;i++){s.h[i]<<=1;float in=s.buf[sl*N+i]*inv;if(AG2>0)in+=s.b2[sl*N+i]*inv2,s.b2[sl*N+i]=0;s.buf[sl*N+i]=0;if(EP>0)s.pr[i]=s.pr[i]*lk[i]+in;s.v[i]=s.v[i]*lk[i]+in-ih-(i>=INN?ih2:0)+noise*(2*U(s.g)-1)*2;if(s.v[i]<-TH)s.v[i]=-TH;if(BR>0){ // 가지: 몸통의 억제를 받지 않고 천천히 모은다. 문턱을 넘으면 PT틱 동안 열려 몸통을 밀고, 그 뒤 PR틱은 쉰다
    s.br[i]=s.br[i]*kB+in;short&l=s.pl[i];if(l>0){s.v[i]+=TH*PG;if(--l==0)l=-PR,s.br[i]=0;}else if(l<0)l++;else if(s.br[i]>=BT)l=PT;}
   if(ext&mem[i])s.v[i]+=TH*ES*(.5f+U(s.g));s.fa[i]*=kF;s.ad[i]=max(.2f-TH,s.ad[i]-HR*HP);if(s.v[i]>=TH+s.fa[i]+s.ad[i]+s.S){if(mute&&(*mute)[i])s.v[i]=0;else f.push_back(i);}}
  for(int i:f){s.v[i]=0;s.fa[i]+=extra?.2f:FA;s.ad[i]=min(HX,s.ad[i]+HR);s.h[i]|=1;}if(extra)s.S+=.01503f*f.size()/580*10;
  if(learn)for(int i:f){const float er=EP>0?max(0.f,1-(i>=IN0&&EPI>=0?EPI:EP)*max(0.f,s.pr[i]/max(.2f,TH+s.ad[i]-HR+s.S)-EO)):1;s.pr[i]=0;for(int p=0;p<N;p++){int j=p*N+i;if(i==p||!on[j])continue;__uint128_t m=s.h[p]>>s.du[j];float x=0;if((u64)m){const int k=__builtin_ctzll((u64)m);x=X[k];if(AGE>0&&AGL)x*=(p>=N2?fac2[min(255,k+s.du[j])]:fac[min(255,k+s.du[j])]);}if(DLR>0){ // 일찍 닿은 연결은 느려지고, 켜진 뒤에야 닿을 연결은 빨라진다
     const __uint128_t g=s.h[p]&((((__uint128_t)1)<<s.du[j])-1);const int k=(u64)m?__builtin_ctzll((u64)m):99;float q=0;if(k<8)q=k;else if(g){const int a=g>>64?127-__builtin_clzll((u64)(g>>64)):63-__builtin_clzll((u64)g);const int late=s.du[j]-a;if(late<8)q=-late;}
     if(q!=0){s.df[j]=min((float)DMX,max(1.f,s.df[j]+DLR*q));s.du[j]=(unsigned char)(s.df[j]+.5f);}}
    s.w[j]+=NEWR?ETA*er*x*(1-s.w[j]):ETA*er*(x-s.w[j]);}}
  const float sg=SC*(AGE>0&&AGD?s.G:1);
  for(int i:f){float*w=&s.w[i*N];{const bool z=i>=N2;float*bf=z?s.b2.data():s.buf.data();const float g=z?SC*s.G2:sg;for(int q=0;q<N;q++)bf[((s.t+s.du[i*N+q])%R)*N+q]+=w[q]*g;}if(i>=INN)for(int k=0;k<NI;k++)s.bi2[(s.t+1)%R*NI+k]+=wi[i*NI+k]*SC2;else for(int k=0;k<NI;k++)s.bi[(s.t+1)%R*NI+k]+=wi[i*NI+k]*SCI;if(learn)for(int q=0;q<N;q++)w[q]*=1-(i>=IN0&&q>=IN0&&PAYI>=0?PAYI:PAY);}
  if(s.G>1e12){const float k=1/s.G;for(auto&x:s.buf)x*=k;s.G=1;}if(s.G2>1e12){const float k=1/s.G2;for(auto&x:s.b2)x*=k;s.G2=1;}
  s.t++;s.ema+=.002*(f.size()-s.ema);if(s.ema>max(.12*N,69.))throw Burst{};}
};

// F7-R2. F7-R1에 누름이 오래 남는 억제 세포를 더함(GL, TS). HM은 N5식(2)과 세포별(1) 문턱. GL 0 HM 0이면 R1과 출력이 같다. 스위치는 methods.md
#include <bits/stdc++.h>
using namespace std;typedef unsigned long long u64;
map<string,double> P{{"WD",1},{"CAP",200},{"NE",600},{"NI",120},{"SZ",24},{"DM",30},{"DLY",1},{"ORD",1},{"INH",1},{"SCR",0},{"LEARN",1},
 {"TH",1.6},{"W0",.1},{"ETA",.1},{"TX",4},{"GI",.3},{"FA",1},{"TF",15},{"TA",3},{"TB",12},{"NOI",.15},{"STR",1},{"LATE",6},{"REST",60},{"HM",0},{"NL",120},{"GL",0},{"TS",500},{"HR",.02},{"TGT",.0025}};
int NE,NI,SZ,DM;
struct Net{ // 상태 전부. 복사하면 시험용 회로가 된다
 vector<float> w,v,fa,th,lk,buf,vi,bi;vector<unsigned char> d;vector<u64> h;long t=0;float S=0;vector<float> vl,bl;mt19937 g;vector<int> cnt;
};
int main(int c,char**a){int seed=atoi(a[1]);for(int i=2;i+1<c;i+=2){if(!P.count(a[i])){puts(a[i]);return 1;}P[a[i]]=atof(a[i+1]);}
 NE=P["NE"],NI=P["NI"],SZ=P["SZ"],DM=P["DM"];const int R=64,WD=P["WD"],CAP=P["CAP"],DLY=P["DLY"],ORD=P["ORD"],SCR=P["SCR"],LEARN=P["LEARN"],LATE=P["LATE"],REST=P["REST"];
 const int HM=P["HM"],NL=P["NL"];const float GL=P["GL"]/NL,kS=exp(-1/P["TS"]);const float HR=P["HR"],TGT=P["TGT"];const float TH=P["TH"],W0=P["W0"],ETA=P["ETA"],TX=P["TX"],GI=P["INH"]?P["GI"]:0,FA=P["FA"],kF=exp(-1/P["TF"]),NOI=P["NOI"];
 float X[64];for(int k=0;k<64;k++)X[k]=ORD?exp(-k/TX):1; // 도착한 지 k틱 지난 신호의 흔적. ORD 0이면 최근 64틱에 켜졌기만 하면 1
 Net n;n.g.seed(seed*977+5);auto&G=n.g;auto U=[](mt19937&g){return g()/4294967296.f;};
 n.w.resize(NE*NE);n.d.resize(NE*NE);n.v.assign(NE,0);n.fa.assign(NE,0);n.th.assign(NE,P["TH"]);n.lk.resize(NE);n.buf.assign(R*NE,0);n.vi.assign(NI,0);n.bi.assign(R*NI,0);n.h.assign(NE,0);n.vl.assign(NL,0);n.bl.assign(NL,0);n.cnt.assign(NE,0);
 vector<float> wi(NE*NI);
 for(float&x:n.w)x=W0*2*U(G);for(auto&x:n.d)x=1+G()%DM;if(!DLY)fill(n.d.begin(),n.d.end(),1+DM/2);
 for(int i=0;i<NE;i++)n.w[i*NE+i]=0,n.lk[i]=exp(-1/(P["TA"]*pow(P["TB"]/P["TA"],U(G))));for(float&x:wi)x=2*U(G);vector<float> wl(NE*NL);{mt19937 q(seed+4242);for(float&x:wl)x=2*U(q);}
 // 한 틱. 모든 세포가 늘 같은 일을 한다. ext: 감각이 미는 세포 무리
 double spk=0,tk=0;
 auto step=[&](Net&n,unsigned ext,vector<int>*log){auto&g=n.g;int s=n.t%R;float*in=&n.buf[s*NE];float ih=0;tk++;
  for(int k=0;k<NI;k++){n.vi[k]=n.vi[k]*.6f+n.bi[s*NI+k];n.bi[s*NI+k]=0;if(n.vi[k]>=6)n.vi[k]=0,ih+=GI;}
  n.S*=kS;for(int k=0;k<NL;k++){n.vl[k]=n.vl[k]*.6f+n.bl[k];n.bl[k]=0;if(n.vl[k]>=6)n.vl[k]=0,n.S+=GL;}
  static vector<int> f;f.clear();
  for(int i=0;i<NE;i++){n.h[i]<<=1;n.v[i]=n.v[i]*n.lk[i]+in[i]-ih+NOI*(2*U(g)-1)*2;in[i]=0;if(n.v[i]<-n.th[i])n.v[i]=-n.th[i];int b=i/SZ;if(b<32&&(ext>>b&1))n.v[i]+=max(1.6f,n.th[i]+n.S)*.9f*(.5f+U(g));n.fa[i]*=kF;if(n.v[i]>=n.th[i]+n.fa[i]+n.S)f.push_back(i);}if(HM==1){for(float&x:n.th)x-=HR*TGT;for(int i:f)n.th[i]+=HR;for(float&x:n.th)x=max(.2f,x);}if(HM==2){float q=HR*(f.size()/(float)NE-TGT);for(float&x:n.th)x=max(.2f,x+q);}
  for(int i:f){n.v[i]=0;n.fa[i]+=FA;n.h[i]|=1;n.cnt[i]++;if(log)log->push_back(i);}spk+=f.size();
  for(int i:f){for(int p=0;p<NE;p++){float&w=n.w[p*NE+i];if(p==i)continue;if(LEARN){u64 m=ORD?n.h[p]>>n.d[p*NE+i]:n.h[p];w+=ETA*((m?X[__builtin_ctzll(m)]:0)-w);}}}
  for(int i:f){const float*w=&n.w[i*NE];const auto*d=&n.d[i*NE];for(int q=0;q<NE;q++)n.buf[(n.t+d[q])%R*NE+q]+=w[q];for(int k=0;k<NI;k++)n.bi[(n.t+1)%R*NI+k]+=wi[i*NI+k];if(GL>0)for(int k=0;k<NL;k++)n.bl[k]+=wl[i*NL+k];}
  n.t++;static double ema=0;ema+=.002*(f.size()-ema);if(ema>.12*NE){for(const char*k:{"order","gap","length","step1","step2","step3","step4","step5","step6"})if((k[0]==(char)115)==(WD!=1))for(const char*q:{"all","slow"})if(WD==1||*q==(char)97)printf("%d,%s,99999,%s,%s,0,0,9\n",seed,q,k,WD==1?".5":"0");exit(0);}};

 // 세계 1: 시간만 다른 여섯 경험. 무리 0 1 순서, 2 3 간격, 4 길이, 5~10 결과. {시각, 무리, 머무는 틱}, 마지막이 결과
 typedef array<int,3> E;vector<vector<E>> W;int nS;
 if(WD==1){nS=11;W={{{0,0,3},{7,1,3},{10+LATE,5,3}},{{0,1,3},{7,0,3},{10+LATE,6,3}},{{0,2,3},{6,3,3},{9+LATE,7,3}},{{0,2,3},{14,3,3},{17+LATE,8,3}},{{0,4,2},{2+LATE,9,3}},{{0,4,9},{9+LATE,10,3}}};}
 else{nS=21;for(int s=0;s<3;s++){vector<E> e;for(int k=0;k<7;k++)e.push_back({k*(LATE+3),s*7+k,3});W.push_back(e);}}
 auto play=[&](Net&n,const vector<E>&e,int upto,int T,float str,vector<vector<int>>*L){for(int t=0;t<T;t++){unsigned x=0;for(int k=0;k<upto;k++)if(t>=(int)lround(e[k][0]*str)&&t<(int)lround((e[k][0]+e[k][2])*str))x|=1u<<e[k][1];if(L)L->push_back({});step(n,x,L?&L->back():0);}};
 auto test=[&](int lim,float str,const char*nm){mt19937 tg(seed+lim);
  if(WD==1){const char*k[]={"order","gap","length"};for(int q=0;q<3;q++){double ok=0,sil=0,tm=0,tn=0;for(int r=0;r<20;r++)for(int y=0;y<2;y++){Net z=n;z.g.seed(tg());if(SCR==2)shuffle(z.d.begin(),z.d.end(),z.g);for(int i=0;i<50;i++)step(z,0,0);auto&e=W[q*2+y];int T=lround(e.back()[0]*str);vector<vector<int>> L;play(z,e,e.size()-1,T+6,str,&L);int own=e.back()[1],oth=W[q*2+1-y].back()[1];double A=0,B=0;for(int t=T-4;t<T+6;t++)for(int i:L[t]){if(i/SZ==own)A++,tm+=t-T,tn++;if(i/SZ==oth)B++;}ok+=A>B?1:A==B?.5:0;sil+=A+B==0;}
    printf("%d,%s,%d,%s,%.4f,%.4f,%.2f,%.4f\n",seed,nm,lim,k[q],ok/40,sil/40,tn?tm/tn:0,spk/tk/NE);}}
  else{double ok[6]={},sil[6]={};const int GA=LATE+3;for(int r=0;r<5;r++)for(auto&e:W){Net z=n;z.g.seed(tg());if(SCR==2)shuffle(z.d.begin(),z.d.end(),z.g);for(int i=0;i<50;i++)step(z,0,0);vector<vector<int>> L;play(z,e,1,7*GA,1,&L);for(int k=1;k<7;k++){vector<int> C(32,0);for(int t=e[k][0]-4;t<e[k][0]+GA/2;t++)for(int i:L[t])if(i/SZ<nS)C[i/SZ]++;int own=e[k][1],mx=0;for(int j=0;j<nS;j++)if(j!=own)mx=max(mx,C[j]);ok[k-1]+=C[own]>mx;sil[k-1]+=C[own]+mx==0;}}
   for(int k=0;k<6;k++)printf("%d,%s,%d,step%d,%.4f,%.4f,0,%.4f\n",seed,nm,lim,k+1,ok[k]/15,sil[k]/15,spk/tk/NE);}spk=tk=0;};
 for(int i=0;i<200;i++)step(n,0,0);test(0,1,"all");
 int seen=0;for(int lim:{50,CAP}){for(;seen<lim;seen++){vector<int> o(W.size());iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),G);for(int b:o){if(SCR==1)for(auto&x:n.d)x=1+G()%DM;auto&e=W[b];play(n,e,e.size(),e.back()[0]+REST/2+G()%REST,1,0);}}test(lim,1,"all");if(lim==CAP&&WD==1)test(lim,1.5,"slow");}
double q=n.S;for(float x:n.th)q+=x/NE;fprintf(stderr,"%.2f\n",q);}
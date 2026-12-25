// F7-Q1. F7-R1의 한 무리에 두 자극이 함께여야 풀리는 세계를 더했다(WD 3). 성긴 연결 PC
#include <bits/stdc++.h>
using namespace std;typedef unsigned long long u64;
map<string,double> P{{"WD",1},{"CAP",200},{"NE",600},{"NI",120},{"SZ",24},{"DM",30},{"DLY",1},{"ORD",1},{"INH",1},{"SCR",0},{"LEARN",1},
 {"TH",1.6},{"W0",.1},{"ETA",.1},{"TX",4},{"GI",.3},{"FA",1},{"TF",15},{"TA",3},{"TB",12},{"NOI",.15},{"STR",1},{"LATE",6},{"REST",60},{"NA",2},{"NB",2},{"PC",1},{"HR",0},{"HP",.003},{"FI",0},{"DP",0},{"DIR",1},{"SPD",0},{"RI",0},{"IE",1}};
int NE,NI,SZ,DM;
struct Net{ // 상태 전부. 복사하면 시험용 회로가 된다
 vector<float> w,v,fa,lk,buf,vi,bi;vector<unsigned char> d;vector<u64> h;long t=0;mt19937 g;vector<int> cnt;bool kill=0;vector<float> ho;
};
int main(int c,char**a){int seed=atoi(a[1]);for(int i=2;i+1<c;i+=2){if(!P.count(a[i])){puts(a[i]);return 1;}P[a[i]]=atof(a[i+1]);}
 NE=P["NE"],NI=P["NI"],SZ=P["SZ"],DM=P["DM"];const int R=64,WD=P["WD"],CAP=P["CAP"],DLY=P["DLY"],ORD=P["ORD"],SCR=P["SCR"],LEARN=P["LEARN"],LATE=P["LATE"],REST=P["REST"];
 const int NA=P["NA"],NB=P["NB"];const float PC=P["PC"];int first=NE;const float HR=P["HR"],HP=P["HP"],DP=P["DP"];const float TH=P["TH"],W0=P["W0"],ETA=P["ETA"],TX=P["TX"],GI=P["INH"]?P["GI"]:0,FA=P["FA"],kF=exp(-1/P["TF"]),NOI=P["NOI"];
 float X[64];for(int k=0;k<64;k++)X[k]=ORD?exp(-k/TX):1; // 도착한 지 k틱 지난 신호의 흔적. ORD 0이면 최근 64틱에 켜졌기만 하면 1
 Net n;n.g.seed(seed*977+5);auto&G=n.g;auto U=[](mt19937&g){return g()/4294967296.f;};
 n.w.resize(NE*NE);n.d.resize(NE*NE);n.v.assign(NE,0);n.fa.assign(NE,0);n.lk.resize(NE);n.buf.assign(R*NE,0);n.vi.assign(NI,0);n.bi.assign(R*NI,0);n.h.assign(NE,0);n.cnt.assign(NE,0);n.ho.assign(NE,0);
 vector<float> wi(NE*NI);
 for(float&x:n.w)x=W0*2*U(G);for(auto&x:n.d)x=1+G()%DM;if(!DLY)fill(n.d.begin(),n.d.end(),1+DM/2);
 for(int i=0;i<NE;i++)n.w[i*NE+i]=0,n.lk[i]=exp(-1/(P["TA"]*pow(P["TB"]/P["TA"],U(G))));for(float&x:wi)x=2*U(G);
 vector<char> on(NE*NE,1);if(PC<1){mt19937 q(seed*31+7);for(int i=0;i<NE*NE;i++)if(U(q)>=PC)on[i]=0,n.w[i]=0;}
 if(!P["DIR"])for(int p=0;p<(NA+NB)*SZ;p++)for(int i=(NA+NB)*SZ;i<(NA+NB+2)*SZ;i++)on[p*NE+i]=0,n.w[p*NE+i]=0;
 // 공간: 세포마다 자리가 있다. SPD 1이면 걸리는 시간이 거리에서 나온다. RI면 억제 세포가 그 반지름 안에서만 받고 누른다
 vector<char> nr;float RI=P["RI"],gk=1;{mt19937 q(seed*53+11);vector<float> x(NE+NI),y(NE+NI);for(int i=0;i<NE+NI;i++)x[i]=U(q),y[i]=U(q);auto ds=[&](int i,int j){float a=fabs(x[i]-x[j]),b=fabs(y[i]-y[j]);a=min(a,1-a);b=min(b,1-b);return sqrtf(a*a+b*b);}; // 끝이 이어진 판. 가장 먼 거리 .71
  if(P["SPD"])for(int i=0;i<NE;i++)for(int j=0;j<NE;j++)n.d[i*NE+j]=1+(int)min<float>(DM-1,ds(i,j)/.71f*DM);
  if(RI>0){nr.assign(NE*NI,0);gk=1/min(1.,3.14159*RI*RI);for(int i=0;i<NE;i++)for(int k=0;k<NI;k++){nr[i*NI+k]=ds(i,NE+k)<RI;wi[i*NI+k]*=nr[i*NI+k]*P["IE"];}}}
 static vector<float> il(NE,0);
 // 한 틱. 모든 세포가 늘 같은 일을 한다. ext: 감각이 미는 세포 무리
 double spk=0,tk=0;
 auto step=[&](Net&n,unsigned ext,vector<int>*log){auto&g=n.g;int s=n.t%R;float*in=&n.buf[s*NE];float ih=0;tk++;
  for(int k=0;k<NI;k++){n.vi[k]=n.vi[k]*.6f+n.bi[s*NI+k];n.bi[s*NI+k]=0;if(n.vi[k]>=6){n.vi[k]=0;if(RI>0){for(int i=0;i<NE;i++)if(nr[i*NI+k])il[i]+=GI*gk;}else ih+=GI;}}
  static vector<int> f;f.clear();
  for(int i=0;i<NE;i++){n.h[i]<<=1;n.v[i]=n.v[i]*n.lk[i]+in[i]-ih-il[i]+NOI*(2*U(g)-1)*2;in[i]=0;il[i]=0;if(n.v[i]<-TH)n.v[i]=-TH;int b=i/SZ;if(b<32&&(ext>>b&1))n.v[i]+=TH*.9f*(.5f+U(g));n.fa[i]*=kF;if(HR>0)n.ho[i]=max(.2f-TH,n.ho[i]-HR*HP);if(n.v[i]>=TH+n.fa[i]+n.ho[i]&&!(n.kill&&i>=first))f.push_back(i);}
  for(int i:f){n.v[i]=0;n.fa[i]+=FA;n.ho[i]+=HR;n.h[i]|=1;n.cnt[i]++;if(log)log->push_back(i);}spk+=f.size();
  for(int i:f){for(int p=0;p<NE;p++){float&w=n.w[p*NE+i];if(p==i||!on[p*NE+i])continue;if(LEARN){u64 m=ORD?n.h[p]>>n.d[p*NE+i]:n.h[p];w+=ETA*((m?X[__builtin_ctzll(m)]:0)-w);}}}
  for(int i:f){float*w=&n.w[i*NE];const auto*d=&n.d[i*NE];for(int q=0;q<NE;q++)n.buf[(n.t+d[q])%R*NE+q]+=w[q];for(int k=0;k<NI;k++)n.bi[(n.t+1)%R*NI+k]+=wi[i*NI+k];if(DP>0&&LEARN)for(int q=0;q<NE;q++)w[q]*=1-DP;}
  n.t++;static double ema=0;ema+=.002*(f.size()-ema);if(ema>.12*NE){if(WD==3){printf("%d,run,99999,pair,.5,.5,.5,.5,0,0\n",seed);exit(0);}for(const char*k:{"order","gap","length","step1","step2","step3","step4","step5","step6"})if((k[0]==(char)115)==(WD!=1))for(const char*q:{"all","slow"})if(WD==1||*q==(char)97)printf("%d,%s,99999,%s,%s,0,0,9\n",seed,q,k,WD==1?".5":"0");exit(0);}};

 // 세계 1: 시간만 다른 여섯 경험. 무리 0 1 순서, 2 3 간격, 4 길이, 5~10 결과. {시각, 무리, 머무는 틱}, 마지막이 결과
 typedef array<int,3> E;vector<vector<E>> W;int nS;
 if(WD==1){nS=11;W={{{0,0,3},{7,1,3},{10+LATE,5,3}},{{0,1,3},{7,0,3},{10+LATE,6,3}},{{0,2,3},{6,3,3},{9+LATE,7,3}},{{0,2,3},{14,3,3},{17+LATE,8,3}},{{0,4,2},{2+LATE,9,3}},{{0,4,9},{9+LATE,10,3}}};}
 else{nS=21;for(int s=0;s<3;s++){vector<E> e;for(int k=0;k<7;k++)e.push_back({k*(LATE+3),s*7+k,3});W.push_back(e);}}
 // 세계 3: 두 자극이 함께여야 결과가 정해진다. A 무리 xor B 무리. 무리 번호: A, B, 결과 둘
 if(WD==3){W.clear();nS=NA+NB+2;for(int a=0;a<NA;a++)for(int b=0;b<NB;b++)W.push_back({{0,a,3},{7,NA+b,3},{10+LATE,NA+NB+((a^b)&1),3}});first=nS*SZ;}
 auto play=[&](Net&n,const vector<E>&e,int upto,int T,float str,vector<vector<int>>*L){for(int t=0;t<T;t++){unsigned x=0;for(int k=0;k<upto;k++)if(t>=(int)lround(e[k][0]*str)&&t<(int)lround((e[k][0]+e[k][2])*str))x|=1u<<e[k][1];if(L)L->push_back({});step(n,x,L?&L->back():0);}};
 auto test=[&](int lim,float str,const char*nm){mt19937 tg(seed+lim);
  if(WD==3){double ok[2]={},sil[2]={};vector<vector<double>> q(NE,vector<double>(W.size(),0)); // q: 남는 세포가 조합마다 켜진 수
   for(int L2=0;L2<2;L2++)for(int r=0;r<5;r++)for(auto&e:W){Net z=n;z.g.seed(tg());z.kill=L2;for(int i=0;i<50;i++)step(z,0,0);int T=e[2][0];vector<vector<int>> L;play(z,e,2,T+6,1,&L);int own=e[2][1],oth=2*(NA+NB)+1-own;if(!L2)for(int t=0;t<T+6;t++)for(int i:L[t])q[i][&e-&W[0]]++;double A=0,B=0;for(int t=T-4;t<T+6;t++)for(int i:L[t])A+=i/SZ==own,B+=i/SZ==oth;ok[L2]+=A>B?1:A==B?.5:0;sil[L2]+=A+B==0;}
   int m=5*W.size(),live=0,only=0;for(int i=first;i<NE;i++){double s=0,mx=0;for(double x:q[i])s+=x,mx=max(mx,x);live+=s>=3;only+=mx>=3&&mx>=.8*s;}printf("%d,%s,%d,pair,%.4f,%.4f,%.4f,%.4f,%d,%d\n",seed,nm,lim,ok[0]/m,sil[0]/m,ok[1]/m,spk/tk/NE,live,only);spk=tk=0;return;}
  if(WD==1){const char*k[]={"order","gap","length"};for(int q=0;q<3;q++){double ok=0,sil=0,tm=0,tn=0;for(int r=0;r<20;r++)for(int y=0;y<2;y++){Net z=n;z.g.seed(tg());if(SCR==2)shuffle(z.d.begin(),z.d.end(),z.g);for(int i=0;i<50;i++)step(z,0,0);auto&e=W[q*2+y];int T=lround(e.back()[0]*str);vector<vector<int>> L;play(z,e,e.size()-1,T+6,str,&L);int own=e.back()[1],oth=W[q*2+1-y].back()[1];double A=0,B=0;for(int t=T-4;t<T+6;t++)for(int i:L[t]){if(i/SZ==own)A++,tm+=t-T,tn++;if(i/SZ==oth)B++;}ok+=A>B?1:A==B?.5:0;sil+=A+B==0;}
    printf("%d,%s,%d,%s,%.4f,%.4f,%.2f,%.4f\n",seed,nm,lim,k[q],ok/40,sil/40,tn?tm/tn:0,spk/tk/NE);}}
  else{double ok[6]={},sil[6]={};const int GA=LATE+3;for(int r=0;r<5;r++)for(auto&e:W){Net z=n;z.g.seed(tg());if(SCR==2)shuffle(z.d.begin(),z.d.end(),z.g);for(int i=0;i<50;i++)step(z,0,0);vector<vector<int>> L;play(z,e,1,7*GA,1,&L);for(int k=1;k<7;k++){vector<int> C(32,0);for(int t=e[k][0]-4;t<e[k][0]+GA/2;t++)for(int i:L[t])if(i/SZ<nS)C[i/SZ]++;int own=e[k][1],mx=0;for(int j=0;j<nS;j++)if(j!=own)mx=max(mx,C[j]);ok[k-1]+=C[own]>mx;sil[k-1]+=C[own]+mx==0;}}
   for(int k=0;k<6;k++)printf("%d,%s,%d,step%d,%.4f,%.4f,0,%.4f\n",seed,nm,lim,k+1,ok[k]/15,sil[k]/15,spk/tk/NE);}spk=tk=0;};
 for(int i=0;i<200;i++)step(n,0,0);test(0,1,"all");
 int seen=0;for(int lim:{50,CAP}){for(;seen<lim;seen++){vector<int> o(W.size());iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),G);for(int b:o){if(SCR==1)for(auto&x:n.d)x=1+G()%DM;auto&e=W[b];play(n,e,e.size(),e.back()[0]+REST/2+G()%REST,1,0);}}test(lim,1,"all");if(lim==CAP&&WD==1)test(lim,1.5,"slow");}
}

// F7-Q5. F7-R9에 시간의 앞뒤를 가리지 않는 배움(EB, TB2)을 더했다. 켜질 때 방금 켜졌던 세포로 가는 연결도 굵어진다. 끄면 R9와 출력이 같다
// F7-R9. 먼저 켜진 작은 묶음이 나머지를 누르고 다음으로 넘어가는 회로. ES 밖의 자극의 세기, VT 억제 세포의 문턱(묶음의 크기), GE 신호의 몫. 끄면 R7과 출력이 같다
// F7-R7. 아래 회로에 세포가 스스로 맞추는 두 길(AL 제 활동, PK 제가 받은 가장 센 신호)을 더함. 둘 다 끄면 R6의 split과 출력이 같다
// F7-R6의 둘째 회로. F7-Q2의 회로에 SC(연결 하나의 몫)만 더함. 세포를 k배로 늘리고 SC를 1/k로 하면 한 세포가 받는 합이 그대로다. SC 1이면 Q2와 출력이 같다
// F7-Q2. F7-Q1에 진단(DIAG), 시험 때만 끊기(CUT), 느린 억제(GL TS), 새 규칙(NEWR), 큰 세계(BIG)를 더했다. 새 스위치를 켜지 않으면 R1과 출력이 같다
#include <bits/stdc++.h>
using namespace std;typedef unsigned long long u64;
map<string,double> P{{"EB",0},{"WRG",0},{"RCL",0},{"RT",5},{"ORL",0},{"OL",.5},{"OD",3},{"ON",6},{"TB2",20},{"SC",1},{"AL",0},{"ES",.9},{"VT",6},{"GE",1},{"ORW",0},{"ORG",1},{"HPR",0},{"EP",0},{"TR",20000},{"PK",0},{"TP",20000},{"LO",.2},{"HX",1e9},{"MIX",0},{"WD",1},{"CAP",200},{"NE",600},{"NI",120},{"SZ",24},{"DM",30},{"DLY",1},{"ORD",1},{"INH",1},{"SCR",0},{"LEARN",1},
 {"TH",1.6},{"W0",.1},{"ETA",.1},{"TX",4},{"GI",.3},{"FA",1},{"TF",15},{"TA",3},{"TB",12},{"NOI",.15},{"STR",1},{"LATE",6},{"REST",60},{"NA",2},{"NB",2},{"PC",1},{"HR",0},{"HP",.003},{"FI",0},{"DP",0},{"DIR",1},{"SPD",0},{"RI",0},{"IE",1},{"NEWR",0},{"CUT",0},{"BIG",0},{"REC",3},{"GL",0},{"TS",100}};
int NE,NI,SZ,DM;
struct Net{ // 상태 전부. 복사하면 시험용 회로가 된다
 vector<float> w,v,fa,lk,buf,vi,bi;vector<unsigned char> d;vector<u64> h;long t=0;mt19937 g;vector<int> cnt;bool kill=0;vector<float> ho,ra,hp,u,pk,pr;float S=0;
};
int main(int c,char**a){int seed=atoi(a[1]);for(int i=2;i+1<c;i+=2){if(!P.count(a[i])){puts(a[i]);return 1;}P[a[i]]=atof(a[i+1]);}
 NE=P["NE"],NI=P["NI"],SZ=P["SZ"],DM=P["DM"];const int R=64,WD=P["WD"],CAP=P["CAP"],DLY=P["DLY"],ORD=P["ORD"],SCR=P["SCR"],LEARN=P["LEARN"],LATE=P["LATE"],REST=P["REST"];
 const float EB=P["EB"];float XB[64];for(int k=0;k<64;k++)XB[k]=EB*exp(-k/P["TB2"]);double rcl[4]={};int curA=-1,curB=-1;bool trn=0;
 const float ES=P["ES"],VT=P["VT"],GE=P["GE"],EP=P["EP"],AL=P["AL"],kR=1/P["TR"],PK=P["PK"],kP=exp(-1/P["TP"]),LO=P["LO"];const float SC=P["SC"],HX=P["HX"];const int NA=P["NA"],NB=P["NB"];const float PC=P["PC"];int first=NE;const bool NEWR=P["NEWR"]>.5;const float GL=P["GL"],kS=exp(-1/P["TS"]);const float HR=P["HR"],HP=P["HP"],DP=P["DP"];const float TH=P["TH"],W0=P["W0"],ETA=P["ETA"],TX=P["TX"],GI=P["INH"]?P["GI"]:0,FA=P["FA"],kF=exp(-1/P["TF"]),NOI=P["NOI"];
 float X[64];for(int k=0;k<64;k++)X[k]=ORD?exp(-k/TX):1; // 도착한 지 k틱 지난 신호의 흔적. ORD 0이면 최근 64틱에 켜졌기만 하면 1
 Net n;n.g.seed(seed*977+5);auto&G=n.g;auto U=[](mt19937&g){return g()/4294967296.f;};
 n.w.resize(NE*NE);n.d.resize(NE*NE);n.v.assign(NE,0);n.fa.assign(NE,0);n.lk.resize(NE);n.buf.assign(R*NE,0);n.vi.assign(NI,0);n.bi.assign(R*NI,0);n.h.assign(NE,0);n.cnt.assign(NE,0);n.ho.assign(NE,0);n.ra.assign(NE,P["HP"]);n.hp.assign(NE,P["HP"]);if(P["HPR"]>0)for(int i=(NA+NB)*SZ;i<(NA+NB+2)*SZ;i++)n.hp[i]=P["HPR"]; // 진단: 결과 세포만 목표를 따로
 n.u.assign(NE,0);n.pr.assign(NE,0);n.pk.assign(NE,P["PK"]>0?P["TH"]/P["PK"]:0);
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
  for(int k=0;k<NI;k++){n.vi[k]=n.vi[k]*.6f+n.bi[s*NI+k];n.bi[s*NI+k]=0;if(n.vi[k]>=VT){n.vi[k]=0;if(RI>0){for(int i=0;i<NE;i++)if(nr[i*NI+k])il[i]+=GI*gk;}else ih+=GI;}}
  static vector<int> f;f.clear();n.S*=kS;static vector<float> uin(NE),uex(NE);
  if(AL>0&&n.t%50==0)for(int i=0;i<NE;i++)n.hp[i]=HP*pow(max(n.ra[i],.01f*HP)/HP,AL);
  if(AL>0)for(float&x:n.ra)x-=x*kR;
  for(int i=0;i<NE;i++){n.h[i]<<=1;uin[i]=in[i];uex[i]=0;if(EP>0)n.pr[i]=n.pr[i]*n.lk[i]+in[i];n.v[i]=n.v[i]*n.lk[i]+in[i]-ih-il[i]+NOI*(2*U(g)-1)*2;in[i]=0;il[i]=0;if(n.v[i]<-TH)n.v[i]=-TH;int b=i/SZ;if(b<32&&(ext>>b&1)){uex[i]=TH*ES*(.5f+U(g));n.v[i]+=uex[i];}n.fa[i]*=kF;if(PK>0){const float ex=b<32&&(ext>>b&1)?n.v[i]:0;n.u[i]=n.u[i]*n.lk[i]+uin[i]+uex[i];n.pk[i]=max(n.pk[i]*kP,n.u[i]);n.ho[i]=max(LO-TH,PK*n.pk[i]-TH);(void)ex;}else if(HR>0)n.ho[i]=max(.2f-TH,n.ho[i]-HR*n.hp[i]);if(n.v[i]>=TH+n.fa[i]+n.ho[i]+n.S&&!(n.kill&&i>=first))f.push_back(i);}
  for(int i:f){n.v[i]=0;n.fa[i]+=FA;if(!(PK>0))n.ho[i]=min(HX,n.ho[i]+HR);if(AL>0)n.ra[i]+=kR;n.h[i]|=1;n.cnt[i]++;if(log)log->push_back(i);}spk+=f.size();n.S+=SC==1?GL*f.size()/NE*10:GL*f.size()*SC/60;
  // 다른 세포에게서 받은 것만으로 이미 문턱에 가까웠으면 덜 배운다. 제 예상으로 켜진 것은 제 연결을 굳히지 못한다
  for(int i:f){const float er=EP>0?max(0.f,1-EP*n.pr[i]/max(.2f,TH+n.ho[i]-(PK>0?0:HR)+n.S)):1;n.pr[i]=0;for(int p=0;p<NE;p++){float&w=n.w[p*NE+i];if(p==i||!on[p*NE+i])continue;if(LEARN){u64 m=ORD?n.h[p]>>n.d[p*NE+i]:n.h[p];const float x=m?X[__builtin_ctzll(m)]:0;w+=NEWR?ETA*er*x*(1-w):ETA*er*(x-w);}}}
  if(EB>0&&LEARN)for(int i:f){float*w=&n.w[i*NE];const char*o=&on[i*NE];for(int p=0;p<NE;p++)if(o[p]&&p!=i&&n.h[p])w[p]+=XB[__builtin_ctzll(n.h[p])]*(1-w[p]);}
  for(int i:f){float*w=&n.w[i*NE];const auto*d=&n.d[i*NE];for(int q=0;q<NE;q++)n.buf[(n.t+d[q])%R*NE+q]+=SC*GE*w[q];for(int k=0;k<NI;k++)n.bi[(n.t+1)%R*NI+k]+=SC*wi[i*NI+k];if(DP>0&&LEARN)for(int q=0;q<NE;q++)w[q]*=1-DP;}
  n.t++;static double ema=0;ema+=.002*(f.size()-ema);if(ema>.12*NE){if(P["BIG"]>0){printf("%d,run,99999,seen,0,0,0,0\n",seed);exit(0);}if(WD==3){printf("%d,run,99999,pair,.5,.5,.5,.5,0,0\n",seed);exit(0);}for(const char*k:{"order","gap","length","step1","step2","step3","step4","step5","step6"})if((k[0]==(char)115)==(WD!=1))for(const char*q:{"all","slow"})if(WD==1||*q==(char)97)printf("%d,%s,99999,%s,%s,0,0,9\n",seed,q,k,WD==1?".5":"0");exit(0);}};

 // 세계 1: 시간만 다른 여섯 경험. 무리 0 1 순서, 2 3 간격, 4 길이, 5~10 결과. {시각, 무리, 머무는 틱}, 마지막이 결과
 typedef array<int,3> E;vector<vector<E>> W;int nS;
 if(WD==1){nS=11;W={{{0,0,3},{7,1,3},{10+LATE,5,3}},{{0,1,3},{7,0,3},{10+LATE,6,3}},{{0,2,3},{6,3,3},{9+LATE,7,3}},{{0,2,3},{14,3,3},{17+LATE,8,3}},{{0,4,2},{2+LATE,9,3}},{{0,4,9},{9+LATE,10,3}}};}
 else{nS=21;for(int s=0;s<3;s++){vector<E> e;for(int k=0;k<7;k++)e.push_back({k*(LATE+3),s*7+k,3});W.push_back(e);}}
 // 세계 3: 두 자극이 함께여야 결과가 정해진다. A 무리 xor B 무리. 무리 번호: A, B, 결과 둘
 if(WD==3){W.clear();nS=NA+NB+2;for(int a=0;a<NA;a++)for(int b=0;b<NB;b++)W.push_back({{0,a,3},{7,NA+b,3},{10+LATE,NA+NB+((a^b)&1),3}});first=nS*SZ;}
 auto play=[&](Net&n,const vector<E>&e,int upto,int T,float str,vector<vector<int>>*L){for(int t=0;t<T;t++){unsigned x=0;for(int k=0;k<upto;k++)if(t>=(int)lround(e[k][0]*str)&&t<(int)lround((e[k][0]+e[k][2])*str))x|=1u<<e[k][1];if(L)L->push_back({});step(n,x,L?&L->back():0);}};
 auto test=[&](int lim,float str,const char*nm){mt19937 tg(seed+lim);
  if(WD==3&&getenv("DIAG")&&lim==CAP){ // 결과 세포로 들어온 신호를 출처별로 나눔
   int nW=W.size();vector<vector<double>> q(NE,vector<double>(nW,0)),ft(NE,vector<double>(nW,0));vector<vector<vector<vector<int>>>> LL(nW);
   for(int b=0;b<nW;b++)for(int r=0;r<10;r++){Net z=n;z.g.seed(tg());for(int i=0;i<50;i++)step(z,0,0);vector<vector<int>> L;play(z,W[b],2,W[b][2][0]+6,1,&L);vector<char> s(NE,0);for(int t=0;t<(int)L.size();t++)for(int i:L[t]){if(!s[i])s[i]=1,q[i][b]++,ft[i][b]+=t;}LL[b].push_back(L);}
   int T=W[0][2][0];vector<int> cls(NE,0);for(int i=first;i<NE;i++){int k=0;double s=0;for(int b=0;b<nW;b++)k+=q[i][b]>=4,s+=q[i][b];cls[i]=k==1?3:k>=2?4:5;}for(int i=0;i<first;i++)cls[i]=i<NA*SZ?0:i<(NA+NB)*SZ?1:2;
   int c1=0,early=0;double w1=0;for(int i=first;i<NE;i++)if(cls[i]==3){int b=max_element(q[i].begin(),q[i].end())-q[i].begin();c1++;double f=ft[i][b]/q[i][b];early+=f<T;int o=W[b][2][1],x=2*(NA+NB)+1-o;double a=0,c=0;for(int y=0;y<SZ;y++)a+=n.w[i*NE+o*SZ+y],c+=n.w[i*NE+x*SZ+y];w1+=(a-c)/SZ;}
   double sel[2]={},cnt[2]={};for(int g=0;g<2;g++)for(int i=g?NA*SZ:0;i<(g?(NA+NB):NA)*SZ;i++){double lo=1e9,hi=-1,s=0;for(int b=0;b<nW;b++){int A=b/NB,B=b%NB;if((g?B==i/SZ-NA:A==i/SZ)){double x=0;for(auto&L:LL[b])for(auto&f:L)for(int j:f)x+=j==i;lo=min(lo,x);hi=max(hi,x);s+=x;}}if(s>=5)cnt[g]++,sel[g]+=(hi-lo)/max(1.,hi+lo)>.5;}
   {// 안을 재는 것: 결과가 오기 전 B 세포의 활동만으로 어느 조합이었나를 가장 가까운 평균으로 맞힘(열 번 가운데 하나씩 빼고), 세포 하나가 켜지는 A의 수, 답에 치우친 정도
    vector<vector<vector<float>>> Y(nW,vector<vector<float>>(10,vector<float>(NE,0)));for(int b=0;b<nW;b++)for(int r=0;r<10;r++)for(int t=0;t<T;t++)for(int i:LL[b][r][t])Y[b][r][i]++;
    vector<vector<float>> M(nW,vector<float>(NE,0));for(int b=0;b<nW;b++)for(auto&y:Y[b])for(int i=0;i<NE;i++)M[b][i]+=y[i]/10;double oka=0,okc=0,tot=0;
    for(int b=0;b<nW;b++)for(int r=0;r<10;r++){double best=1e18;int bb=0;for(int c=b%NB;c<nW;c+=NB){double q=0;for(int i=NA*SZ;i<(NA+NB)*SZ;i++){double mu=c==b?(M[c][i]*10-Y[b][r][i])/9:M[c][i];q+=(Y[b][r][i]-mu)*(Y[b][r][i]-mu);}if(q<best)best=q,bb=c;}tot++;oka+=bb==b;okc+=W[bb][2][1]==W[b][2][1];}
    double pr=0,bias=0,act=0;int n0=0;for(int g=0;g<NB;g++)for(int i=(NA+g)*SZ;i<(NA+g+1)*SZ;i++){double s1=0,s2=0,e=0;for(int a=0;a<NA;a++){double x=M[a*NB+g][i];s1+=x;s2+=x*x;e+=W[a*NB+g][2][1]&1?x:-x;}if(s1<.3)continue;n0++;pr+=s1*s1/s2;bias+=fabs(e)/s1;act+=s1/NA;}
    // 더하기만 하는 결과 세포가 받을 신호: 연결이 저마다 "내가 켜졌을 때 그 결과였던 비율"일 때와 지금 배운 연결일 때, 시험 한 번마다 맞는 쪽이 더 큰 비율과 두 쪽의 비
    double wi1=0,wl=0,r1=0,r2=0,rl1=0,rl2=0,N9=0;for(int b=0;b<nW;b++)for(int r=0;r<10;r++){double x[2]={},z[2]={};int o=W[b][2][1]-NA-NB;for(int i=NA*SZ;i<(NA+NB)*SZ;i++){double e[2]={},a=0;for(int c=0;c<nW;c++){double m=c==b?(M[c][i]*10-Y[b][r][i])/9:M[c][i];e[W[c][2][1]-NA-NB]+=m;a+=m;}if(a>.05)for(int k=0;k<2;k++)x[k]+=Y[b][r][i]*e[k]/a;for(int t=0;t<T;t++)for(int j:LL[b][r][t])if(j==i)for(int k=0;k<2;k++)for(int y=0;y<SZ;y++){int J=(NA+NB+k)*SZ+y,at=t+n.d[i*NE+J];if(at<=T+5)z[k]+=n.w[i*NE+J]/SZ;}}N9++;wi1+=x[o]>x[1-o];wl+=z[o]>z[1-o];r1+=x[o];r2+=x[1-o];rl1+=z[o];rl2+=z[1-o];}
    fprintf(stderr,"LIN %.3f %.2f %.3f %.2f\n",wi1/N9,r1/max(1e-9,r2),wl/N9,rl1/max(1e-9,rl2));
    {double ok=0,an=0,nb=0,nr=0,c=0;for(int b=0;b<nW;b++)for(auto&L:LL[b]){int o=W[b][2][1],x=2*(NA+NB)+1-o;c++;bool d=0;for(int t=T-4;t<T+6;t++){int p=0,q=0;for(int i:L[t])p+=i/SZ==o,q+=i/SZ==x;nr+=p+q;if(!d&&p+q)d=1,an++,ok+=p>q?1:p==q?.5:0;}for(int t=0;t<T;t++)for(int i:L[t])nb+=i/SZ>=NA&&i/SZ<NA+NB;}fprintf(stderr,"RACE %.3f %.3f %.1f %.1f\n",(ok+.5*(c-an))/c,an/c,nb/c,nr/c);}
    fprintf(stderr,"IN %.3f %.3f %.2f %.3f %.3f %d\n",okc/tot,oka/tot,pr/max(1,n0),bias/max(1,n0),act/max(1,n0),n0);}
   fprintf(stderr,"SEL %.3f %.3f\n",sel[0]/max(1.,cnt[0]),sel[1]/max(1.,cnt[1]));int c2=0;for(int i=first;i<NE;i++)c2+=cls[i]==4;double in[2][6]={};for(int b=0;b<nW;b++){int o=W[b][2][1],x=2*(NA+NB)+1-o;for(auto&L:LL[b])for(int t=0;t<(int)L.size();t++)for(int i:L[t])for(int s=0;s<2;s++)for(int y=0;y<SZ;y++){int j=(s?x:o)*SZ+y,at=t+n.d[i*NE+j];if(at>=T-4&&at<T+6)in[s][cls[i]]+=n.w[i*NE+j]/SZ/nW/10;}}
   fprintf(stderr,"DG %d %d %d %.3f",c1,early,c2,w1/max(1,c1));for(int k=0;k<6;k++)fprintf(stderr," %.3f %.3f",in[0][k],in[1][k]);fputs("\n",stderr);}
  if(WD==3&&P["ORW"]>0&&lim==CAP){int nW=W.size();const int ORW=P["ORW"];vector<vector<double>> q(NE,vector<double>(nW,0));for(int b=0;b<nW;b++)for(int r=0;r<10;r++){Net z=n;z.g.seed(tg());for(int i=0;i<50;i++)step(z,0,0);vector<vector<int>> L;play(z,W[b],2,W[b][2][0]-1,1,&L);for(auto&l:L)for(int i:l)q[i][b]+=.1;}
   double old=0,nw=0;for(int pass=0;pass<2;pass++)for(int i=NA*SZ;i<(NA+NB)*SZ;i++){double e[2]={},a=0;for(int b=0;b<nW;b++){int o=W[b][2][1]-NA-NB;double x=min(1.,q[i][b]);e[o]+=x;a+=x;}for(int j=(NA+NB)*SZ;j<(NA+NB+2)*SZ;j++){int o=j/SZ-NA-NB;double v=ORW==1?(a>.05?e[o]/a:0):e[o]/(nW/2.);if(!on[i*NE+j])v=0;int at=8+n.d[i*NE+j];double t=exp(-fabs(W[0][2][0]-at)/4.);v*=t;if(!pass)old+=n.w[i*NE+j],nw+=v;else n.w[i*NE+j]=min(2.,v*P["ORG"]*old/nw);}}}
  if(WD==3){double ok[2]={},sil[2]={};vector<vector<double>> q(NE,vector<double>(W.size(),0)); // q: 남는 세포가 조합마다 켜진 수
   const int CUT=P["CUT"];auto grp=[&](int i){return i<NA*SZ?0:i<(NA+NB)*SZ?1:i<first?2:3;};static const int cf[]={0,0,0,1,2,1,3,0},ct[]={0,1,2,2,2,1,9,0};for(int L2=0;L2<2;L2++)for(int r=0;r<5;r++)for(auto&e:W){Net z=n;if(CUT)for(int p=0;p<NE;p++)for(int i=0;i<NE;i++)if(grp(p)==cf[CUT]&&(ct[CUT]==9||grp(i)==ct[CUT]))z.w[p*NE+i]=0;z.g.seed(tg());z.kill=L2;for(int i=0;i<50;i++)step(z,0,0);int T=e[2][0];vector<vector<int>> L;play(z,e,2,T+6,1,&L);int own=e[2][1],oth=2*(NA+NB)+1-own;if(!L2)for(int t=0;t<T+6;t++)for(int i:L[t])q[i][&e-&W[0]]++;double A=0,B=0;for(int t=T-4;t<T+6;t++)for(int i:L[t])A+=i/SZ==own,B+=i/SZ==oth;ok[L2]+=A>B?1:A==B?.5:0;sil[L2]+=A+B==0;}
   if(P["CUT"]){} int m=5*W.size(),live=0,only=0;for(int i=first;i<NE;i++){double s=0,mx=0;for(double x:q[i])s+=x,mx=max(mx,x);live+=s>=3;only+=mx>=3&&mx>=.8*s;}printf("%d,%s,%d,pair,%.4f,%.4f,%.4f,%.4f,%d,%d\n",seed,nm,lim,ok[0]/m,sil[0]/m,ok[1]/m,spk/tk/NE,live,only);spk=tk=0;return;}
  if(WD==1){const char*k[]={"order","gap","length"};for(int q=0;q<3;q++){double ok=0,sil=0,tm=0,tn=0;for(int r=0;r<20;r++)for(int y=0;y<2;y++){Net z=n;z.g.seed(tg());if(SCR==2)shuffle(z.d.begin(),z.d.end(),z.g);for(int i=0;i<50;i++)step(z,0,0);auto&e=W[q*2+y];int T=lround(e.back()[0]*str);vector<vector<int>> L;play(z,e,e.size()-1,T+6,str,&L);int own=e.back()[1],oth=W[q*2+1-y].back()[1];double A=0,B=0;for(int t=T-4;t<T+6;t++)for(int i:L[t]){if(i/SZ==own)A++,tm+=t-T,tn++;if(i/SZ==oth)B++;}ok+=A>B?1:A==B?.5:0;sil+=A+B==0;}
    printf("%d,%s,%d,%s,%.4f,%.4f,%.2f,%.4f\n",seed,nm,lim,k[q],ok/40,sil/40,tn?tm/tn:0,spk/tk/NE);}}
  else{double ok[6]={},sil[6]={};const int GA=LATE+3;for(int r=0;r<5;r++)for(auto&e:W){Net z=n;z.g.seed(tg());if(SCR==2)shuffle(z.d.begin(),z.d.end(),z.g);for(int i=0;i<50;i++)step(z,0,0);vector<vector<int>> L;play(z,e,1,7*GA,1,&L);for(int k=1;k<7;k++){vector<int> C(32,0);for(int t=e[k][0]-4;t<e[k][0]+GA/2;t++)for(int i:L[t])if(i/SZ<nS)C[i/SZ]++;int own=e[k][1],mx=0;for(int j=0;j<nS;j++)if(j!=own)mx=max(mx,C[j]);ok[k-1]+=C[own]>mx;sil[k-1]+=C[own]+mx==0;}}
   for(int k=0;k<6;k++)printf("%d,%s,%d,step%d,%.4f,%.4f,0,%.4f\n",seed,nm,lim,k+1,ok[k]/15,sil[k]/15,spk/tk/NE);}spk=tk=0;};
 if(P["BIG"]>0){const int BG=P["BIG"],nA=8,nB=4;mt19937 q(seed*2+7070707);int ga[8],gb[4],ran[32];bool held[32]={};auto bal=[&](int*p,int m){for(int i=0;i<m;i++)p[i]=i<m/2;shuffle(p,p+m,q);};bal(ga,8);bal(gb,4);for(int i=0;i<32;i++)ran[i]=i%8;shuffle(ran,ran+32,q);
  if(BG==1){bool ok;do{fill(held,held+32,false);int z=0,cb[4]={};for(int i=0;i<8;i++){int b=q()%4;held[i*4+b]=1;z+=ga[i]^gb[b];cb[b]++;}ok=z==4;for(int v:cb)ok&=v==2;}while(!ok);}
  const int nO=BG==1?2:8;vector<vector<E>> X(32);for(int b=0;b<32;b++)X[b]={{0,b/4,3},{7,8+b%4,3},{10+LATE,12+(BG==1?ga[b/4]^gb[b%4]:ran[b]),3}};
  auto link=[&](Net&z){mt19937 h(seed+5);for(int i=0;i<12*SZ;i++)for(int b=0;b<12;b++){int a=i/SZ;if(a==b||(a<8)!=(b<8)||(a<8?ga[a]!=ga[b]:gb[a-8]!=gb[b-8])!=(P["WRG"]>0))continue;for(int k=0;k<(int)P["ON"];k++){int p=b*SZ+h()%SZ;z.w[p*NE+i]=P["OL"];z.d[p*NE+i]=1+h()%(int)P["OD"];}}};
  const int ORL=P["ORL"];
  auto ask=[&](const char*nm){Net keep;if(ORL==1){keep=n;link(n);}struct Back{Net&n;Net&k;bool o;~Back(){if(o)n=k;}}bk{n,keep,ORL==1};mt19937 tg(seed+99);double ok[6]={},sil[6]={},m[6]={};vector<vector<double>> resp(NE,vector<double>(32,0));for(int r=0;r<4;r++)for(int b=0;b<32;b++){Net z=n;z.g.seed(tg());for(int i=0;i<50;i++)step(z,0,0);int T=X[b][2][0];vector<vector<int>> L;play(z,X[b],2,T+6,1,&L);for(auto&l:L)for(int i:l)resp[i][b]++;vector<int> C(40,0);for(int t=T-4;t<T+6;t++)for(int i:L[t])if(i/SZ<32)C[i/SZ]++;int o=X[b][2][1],mx=0,all=0;for(int k=12;k<12+nO;k++){all+=C[k];if(k!=o)mx=max(mx,C[k]);}int c=held[b]?5:BG==3?1+b/8:0;ok[c]+=C[o]>mx;sil[c]+=all==0;m[c]++;}
   double ctx=0,cn=0;for(int i=8*SZ;i<12*SZ;i++){double lo=1e9,hi=0,s=0;for(int a=0;a<8;a++){double x=resp[i][a*4+i/SZ-8];lo=min(lo,x);hi=max(hi,x);s+=x;}if(s>=5)cn++,ctx+=(hi-lo)/max(1.,hi+lo)>.5;}
   if(BG==1){double sm=0,al=0;int nc=0;for(int i=12*SZ;i<14*SZ;i++){double wa[8]={};for(int j=0;j<8*SZ;j++)wa[j/SZ]+=n.w[j*NE+i];double s=0,t=0;for(int a=0;a<8;a++)for(int b=0;b<8;b++)if(a!=b){t+=wa[a]*wa[b];if(ga[a]==ga[b])s+=wa[a]*wa[b];}if(t>1e-4)sm+=s/t,nc++;}(void)al;fprintf(stderr,"PAIR %.3f %d\n",sm/max(1,nc),nc);} // 결과 세포 하나로 들어오는 A들의 짝 가운데 같은 무리의 몫. 아무렇게나면 3/7
   if(BG==1){double s[8]={},c[8]={};for(int i=0;i<12*SZ;i++)for(int j=0;j<12*SZ;j++){int a=i/SZ,b=j/SZ;if(a==b||(a<8)!=(b<8)||!on[i*NE+j])continue;int k=a<8?(ga[a]!=ga[b]):2+(gb[a-8]!=gb[b-8]);s[k]+=n.w[i*NE+j];c[k]++;}for(int i=12*SZ;i<14*SZ;i++)for(int j=0;j<8*SZ;j++)if(on[i*NE+j])s[4]+=n.w[i*NE+j],c[4]++;
    double rc[3]={},tr=0;for(int b=0;b<32;b++)if(!held[b]){Net z=n;z.g.seed(tg());for(int i=0;i<50;i++)step(z,0,0);vector<vector<int>> L;play(z,X[b],3,X[b][2][0]+25,1,&L);tr++;for(int t=X[b][2][0]+1;t<(int)L.size();t++)for(int i:L[t])if(i<8*SZ)rc[i/SZ==b/4?0:ga[i/SZ]==ga[b/4]?1:2]++;}
    fprintf(stderr,"LINK A %.4f %.4f B %.4f %.4f YA %.4f | 떠오른 A: 제것 %.1f 같은무리 %.1f 다른무리 %.1f\n",s[0]/c[0],s[1]/c[1],s[2]/c[2],s[3]/c[3],s[4]/c[4],rc[0]/tr,rc[1]/tr,rc[2]/tr);}
   const char*k[]={"seen","b1","b2","b3","b4","new"};for(int c=0;c<6;c++)if(m[c])printf("%d,%s,%d,%s,%.4f,%.4f,%.3f,%.4f\n",seed,nm,CAP,k[c],ok[c]/m[c],sil[c]/m[c],ctx/max(1.,cn),spk/tk/NE);};
  for(int i=0;i<200;i++)step(n,0,0);vector<int> o;for(int b=0;b<32;b++)if(!held[b])o.push_back(b);
  if(BG<3)for(int r=0;r<CAP;r++){shuffle(o.begin(),o.end(),G);for(int b:o){if(ORL==2)link(n);if(P["RCL"]>0){auto e=X[b];const int T=X[b][2][0]+(int)P["RT"];for(int a=0;a<8;a++)if(ga[a]==ga[b/4])e.push_back({T,a,3});if(P["RCL"]>1)for(int c=0;c<4;c++)if(gb[c]==gb[b%4])e.push_back({T,8+c,3});play(n,e,e.size(),X[b][2][0]+REST/2+G()%REST,1,0);continue;}play(n,X[b],3,X[b][2][0]+REST/2+G()%REST,1,0);}}
  else for(int k=0;k<4;k++){for(int r=0;r<CAP;r++){vector<int> v(o.begin()+k*8,o.begin()+k*8+8);shuffle(v.begin(),v.end(),G);for(int b:v)play(n,X[b],3,X[b][2][0]+REST/2+G()%REST,1,0);}if(k<3)ask(("after"+to_string(k+1)).c_str());}
  ask("all");return 0;}
 for(int i=0;i<200;i++)step(n,0,0);test(0,1,"all");
 int seen=0;for(int lim:{50,CAP}){for(;seen<lim;seen++){vector<int> o(W.size());iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),G);for(int b:o){if(SCR==1)for(auto&x:n.d)x=1+G()%DM;auto&e=W[b];play(n,e,e.size(),e.back()[0]+REST/2+G()%REST,1,0);}}test(lim,1,"all");if(lim==CAP&&WD==1)test(lim,1.5,"slow");}
}

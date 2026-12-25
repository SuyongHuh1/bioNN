// F7-RF1. F7-R4의 코드(새 스위치를 끄면 출력이 같다)에 세포마다 다른 여운(HS, HT), 예상된 만큼 덜 배우기(EP), 같은 토막 뒤에 갈라지는 세계(WD 7)를 더함
// F7-R4. F7-R2, R3의 회로에 약해지는 때를 바꾼 규칙(PRE)과 처음 배선(KS), 진단용 조합 세포(ORA)를 더함. 스위치는 methods.md
#include <bits/stdc++.h>
using namespace std;typedef unsigned long long u64;
map<string,double> P{{"WD",1},{"CAP",200},{"NE",600},{"NI",120},{"SZ",24},{"DM",30},{"DLY",1},{"ORD",1},{"INH",1},{"SCR",0},{"LEARN",1},
 {"HS",0},{"H0",15},{"HT",100},{"HG",1},{"EP",0},{"FK",4},{"NPR",2},{"ZAP",0},{"SEQ",0},{"DP",1},{"KS",0},{"WS",.6},{"CS",0},{"PK",0},{"PRE",0},{"ORA",0},{"OAT",10},{"TP",20000},{"TH",1},{"W0",.1},{"ETA",.1},{"TX",4},{"GI",.3},{"FA",1},{"TF",15},{"TA",3},{"TB",12},{"NOI",.15},{"STR",1},{"LATE",6},{"REST",60},{"HM",0},{"NL",120},{"GL",.1},{"TS",100},{"HR",.02},{"TGT",.0025}};
int NE,NI,SZ,DM;int oa=-1,ob=-1;
struct Net{ // 상태 전부. 복사하면 시험용 회로가 된다
 vector<float> w,v,fa,th,lk,buf,vi,bi;vector<unsigned char> d;vector<u64> h;long t=0;float S=0;vector<float> vl,bl,u,pk,pr;vector<float> bs[4],gs[4];vector<long> tl;vector<signed char> tc;mt19937 g;vector<int> cnt;
};
int main(int c,char**a){int seed=atoi(a[1]);for(int i=2;i+1<c;i+=2){if(!P.count(a[i])){puts(a[i]);return 1;}P[a[i]]=atof(a[i+1]);}
 NE=P["NE"],NI=P["NI"],SZ=P["SZ"],DM=P["DM"];const int R=64,WD=P["WD"],CAP=P["CAP"],DLY=P["DLY"],ORD=P["ORD"],SCR=P["SCR"],LEARN=P["LEARN"],LATE=P["LATE"],REST=P["REST"];
 const float HS=P["HS"],HG=P["HG"],EP=P["EP"];float ht[4],hk[4],ha[4];for(int k=0;k<4;k++)ht[k]=P["H0"]*pow(P["HT"]/P["H0"],k/3.),hk[k]=exp(-1/ht[k]),ha[k]=HG*(1-hk[k]);const float DP=P["DP"],CS=P["CS"],PK=P["PK"],kP=exp(-1/P["TP"]);const int PRE=P["PRE"];const int ORA=P["ORA"],OAT=P["OAT"];const int HM=P["HM"],NL=P["NL"];const float GL=P["GL"]/NL,kS=exp(-1/P["TS"]);const float HR=P["HR"],TGT=P["TGT"];const float TH=P["TH"],W0=P["W0"],ETA=P["ETA"],TX=P["TX"],GI=P["INH"]?P["GI"]:0,FA=P["FA"],kF=exp(-1/P["TF"]),NOI=P["NOI"];
 float X[64];for(int k=0;k<64;k++)X[k]=ORD?exp(-k/TX):1; // 도착한 지 k틱 지난 신호의 흔적. ORD 0이면 최근 64틱에 켜졌기만 하면 1
 Net n;n.g.seed(seed*977+5);auto&G=n.g;auto U=[](mt19937&g){return g()/4294967296.f;};
 n.w.resize(NE*NE);n.d.resize(NE*NE);n.v.assign(NE,0);n.fa.assign(NE,0);n.th.assign(NE,P["TH"]);n.lk.resize(NE);n.buf.assign(R*NE,0);n.vi.assign(NI,0);n.bi.assign(R*NI,0);n.h.assign(NE,0);n.vl.assign(NL,0);n.u.assign(NE,0);n.pr.assign(NE,0);n.tl.assign(NE,-100000);n.tc.assign(NE,-1);if(HS>0){mt19937 q(seed+31337);for(auto&x:n.tc)if(q()/4294967296.<HS)x=q()%4;for(int k=0;k<4;k++)n.bs[k].assign(R*NE,0),n.gs[k].assign(NE,0);}n.pk.assign(NE,0);n.bl.assign(NL,0);n.cnt.assign(NE,0);
 vector<float> wi(NE*NI);
 for(float&x:n.w)x=W0*2*U(G);for(auto&x:n.d)x=1+G()%DM;if(!DLY)fill(n.d.begin(),n.d.end(),1+DM/2);
 if(P["KS"]>0){mt19937 q(seed+7777);const int KS=P["KS"];const float WS=P["WS"];for(int i=0;i<NE;i++)for(int k=0;k<KS;k++)n.w[(q()%NE)*NE+i]=WS*(.5f+q()/4294967296.f);}
 for(int i=0;i<NE;i++)n.w[i*NE+i]=0,n.lk[i]=exp(-1/(P["TA"]*pow(P["TB"]/P["TA"],U(G))));for(float&x:wi)x=2*U(G);vector<float> wl(NE*NL);{mt19937 q(seed+4242);for(float&x:wl)x=2*U(q);}
 // 한 틱. 모든 세포가 늘 같은 일을 한다. ext: 감각이 미는 세포 무리
 double spk=0,tk=0;
 auto step=[&](Net&n,unsigned ext,vector<int>*log){auto&g=n.g;int s=n.t%R;float*in=&n.buf[s*NE];float ih=0;tk++;
  for(int k=0;k<NI;k++){n.vi[k]=n.vi[k]*.6f+n.bi[s*NI+k];n.bi[s*NI+k]=0;if(n.vi[k]>=6)n.vi[k]=0,ih+=GI;}
  n.S*=kS;for(int k=0;k<NL;k++){n.vl[k]=n.vl[k]*.6f+n.bl[k];n.bl[k]=0;if(n.vl[k]>=6)n.vl[k]=0,n.S+=GL;}
  static vector<int> f;f.clear();
  if(HS>0)for(int k=0;k<4;k++){float*g0=n.gs[k].data(),*b0=&n.bs[k][s*NE];const float q=hk[k],a0=ha[k];for(int i=0;i<NE;i++){g0[i]=g0[i]*q+b0[i];b0[i]=0;in[i]+=a0*g0[i];}}
  if(EP>0)for(int i=0;i<NE;i++)n.pr[i]=n.pr[i]*n.lk[i]+in[i];
  for(int i=0;i<NE;i++){n.h[i]<<=1;if(PK>0){n.u[i]=n.u[i]*n.lk[i]+in[i];n.pk[i]=max(n.pk[i]*kP,n.u[i]);n.th[i]=max(TH,PK*n.pk[i]);}n.v[i]=n.v[i]*n.lk[i]+in[i]-ih+NOI*(2*U(g)-1)*2;in[i]=0;if(n.v[i]<-n.th[i])n.v[i]=-n.th[i];int b=i/SZ;if((b<32&&(ext>>b&1))||(i>=oa&&i<ob))n.v[i]+=max(1.6f,n.th[i]+n.S)*.9f*(.5f+U(g));n.fa[i]*=kF;if(n.v[i]>=n.th[i]+n.fa[i]+n.S)f.push_back(i);}if(HM==1){for(float&x:n.th)x-=HR*TGT;for(int i:f)n.th[i]+=HR;for(float&x:n.th)x=max(.2f,x);}if(HM==2){float q=HR*(f.size()/(float)NE-TGT);for(float&x:n.th)x=max(.2f,x+q);}
  for(int i:f){n.v[i]=0;n.fa[i]+=FA;n.h[i]|=1;n.cnt[i]++;if(log)log->push_back(i);}spk+=f.size();
  for(int i:f){const float er=EP>0?max(0.f,1-EP*n.pr[i]/(n.th[i]+n.fa[i]-FA+n.S)):1;n.pr[i]=0;for(int p=0;p<NE;p++){float&w=n.w[p*NE+i];if(p==i)continue;if(LEARN){u64 m=ORD?n.h[p]>>n.d[p*NE+i]:n.h[p];float x=m?X[__builtin_ctzll(m)]:0;if(n.tc[p]>=0){long k=m?__builtin_ctzll(m):n.t-n.tl[p]-n.d[p*NE+i];x=exp(-k/ht[n.tc[p]]);}const float e=er;w+=PRE?ETA*e*x*(1-w):DP==1?ETA*(e*x-w):ETA*(e*x*(1-w)-DP*(1-x)*w);}}}
  if(CS>0&&LEARN)for(int i:f){float q=0;for(int p=0;p<NE;p++)q+=n.w[p*NE+i];if(q>CS)for(int p=0;p<NE;p++)n.w[p*NE+i]*=CS/q;}
  for(int i:f){float*w=&n.w[i*NE];const auto*d=&n.d[i*NE];if(n.tc[i]>=0){auto&B=n.bs[n.tc[i]];for(int q=0;q<NE;q++)B[(n.t+d[q])%R*NE+q]+=w[q];}else for(int q=0;q<NE;q++)n.buf[(n.t+d[q])%R*NE+q]+=w[q];n.tl[i]=n.t;if(PRE&&LEARN){const float k=1-ETA*DP;for(int q=0;q<NE;q++)w[q]*=k;}for(int k=0;k<NI;k++)n.bi[(n.t+1)%R*NI+k]+=wi[i*NI+k];if(GL>0)for(int k=0;k<NL;k++)n.bl[k]+=wl[i*NL+k];}
  n.t++;static double ema=0;ema+=.002*(f.size()-ema);if(ema>.12*NE){if(WD==7){for(const char*k:{"fork","free","steps"})printf("%d,all,99999,%s,%s,0,0,9\n",seed,k,*k=='f'&&k[1]=='o'?".5":"0");exit(0);}if(WD>=3){for(const char*k:{"seen","new","b1","b2","b3","b4"})printf("%d,all,99999,%s,0,0,0,9\n",seed,k);exit(0);}for(const char*k:{"order","gap","length","step1","step2","step3","step4","step5","step6"})if((k[0]==(char)115)==(WD!=1))for(const char*q:{"all","slow"})if(WD==1||*q==(char)97)printf("%d,%s,99999,%s,%s,0,0,9\n",seed,q,k,WD==1?".5":"0");exit(0);}};

 // 세계 1: 시간만 다른 여섯 경험. 무리 0 1 순서, 2 3 간격, 4 길이, 5~10 결과. {시각, 무리, 머무는 틱}, 마지막이 결과
 typedef array<int,3> E;vector<vector<E>> W;int nS;
 if(WD==1){nS=11;W={{{0,0,3},{7,1,3},{10+LATE,5,3}},{{0,1,3},{7,0,3},{10+LATE,6,3}},{{0,2,3},{6,3,3},{9+LATE,7,3}},{{0,2,3},{14,3,3},{17+LATE,8,3}},{{0,4,2},{2+LATE,9,3}},{{0,4,9},{9+LATE,10,3}}};}
 else{nS=21;for(int s=0;s<3;s++){vector<E> e;for(int k=0;k<7;k++)e.push_back({k*(LATE+3),s*7+k,3});W.push_back(e);}}
 const int ZAP=P["ZAP"];auto play=[&](Net&n,const vector<E>&e,int upto,int T,float str,vector<vector<int>>*L){for(int t=0;t<T;t++){if(ZAP&&L&&HS>0&&t==e.back()[0]-6)for(int k=0;k<4;k++)fill(n.gs[k].begin(),n.gs[k].end(),0),fill(n.bs[k].begin(),n.bs[k].end(),0);unsigned x=0;for(int k=0;k<upto;k++)if(t>=(int)lround(e[k][0]*str)&&t<(int)lround((e[k][0]+e[k][2])*str))x|=1u<<e[k][1];if(ORA&&e.size()>=3&&WD>=3&&t>=OAT&&t<OAT+3){int q=(e[0][1]*4+e[1][1]-8);oa=(WD==3?14:WD==4?22:WD==5?16:20)*SZ+q*ORA;ob=oa+ORA;}else oa=ob=-1;if(L)L->push_back({});step(n,x,L?&L->back():0);}};
 auto test=[&](int lim,float str,const char*nm){mt19937 tg(seed+lim);
  if(WD==1){const char*k[]={"order","gap","length"};for(int q=0;q<3;q++){double ok=0,sil=0,tm=0,tn=0;for(int r=0;r<20;r++)for(int y=0;y<2;y++){Net z=n;z.g.seed(tg());if(SCR==2)shuffle(z.d.begin(),z.d.end(),z.g);for(int i=0;i<50;i++)step(z,0,0);auto&e=W[q*2+y];int T=lround(e.back()[0]*str);vector<vector<int>> L;play(z,e,e.size()-1,T+6,str,&L);int own=e.back()[1],oth=W[q*2+1-y].back()[1];double A=0,B=0;for(int t=T-4;t<T+6;t++)for(int i:L[t]){if(i/SZ==own)A++,tm+=t-T,tn++;if(i/SZ==oth)B++;}ok+=A>B?1:A==B?.5:0;sil+=A+B==0;}
    printf("%d,%s,%d,%s,%.4f,%.4f,%.2f,%.4f\n",seed,nm,lim,k[q],ok/40,sil/40,tn?tm/tn:0,spk/tk/NE);}}
  else{double ok[6]={},sil[6]={};const int GA=LATE+3;for(int r=0;r<5;r++)for(auto&e:W){Net z=n;z.g.seed(tg());if(SCR==2)shuffle(z.d.begin(),z.d.end(),z.g);for(int i=0;i<50;i++)step(z,0,0);vector<vector<int>> L;play(z,e,1,7*GA,1,&L);for(int k=1;k<7;k++){vector<int> C(32,0);for(int t=e[k][0]-4;t<e[k][0]+GA/2;t++)for(int i:L[t])if(i/SZ<nS)C[i/SZ]++;int own=e[k][1],mx=0;for(int j=0;j<nS;j++)if(j!=own)mx=max(mx,C[j]);ok[k-1]+=C[own]>mx;sil[k-1]+=C[own]+mx==0;}}
   for(int k=0;k<6;k++)printf("%d,%s,%d,step%d,%.4f,%.4f,0,%.4f\n",seed,nm,lim,k+1,ok[k]/15,sil[k]/15,spk/tk/NE);}spk=tk=0;};
 // 세계 3 xor, 4 both(xor와 첫 자극), 5 halves(자극마다 결과 하나), 6 외우기. 첫 자극 여덟(무리 0~7) x 둘째 넷(8~11). 결과는 12부터
  // 세계 7: 두 줄이 첫 자극만 다르고 같은 토막 FK개를 지난 뒤 다른 결과로 갈라진다. 쌍마다 무리 FK+4
  if(WD==7){const int FK=P["FK"],NPR=P["NPR"],GA=LATE+3,ST=FK+4;vector<vector<E>> X;for(int p=0;p<NPR;p++)for(int y=0;y<2;y++){vector<E> e;e.push_back({0,p*ST+y,3});for(int k=0;k<FK;k++)e.push_back({(k+1)*GA,p*ST+2+k,3});e.push_back({(FK+1)*GA,p*ST+2+FK+y,3});X.push_back(e);}
   auto ask=[&](const char*nm,int lim){mt19937 tg(seed+99);double ok=0,sil=0,fr=0,fs=0,st=0;int m=0;for(int r=0;r<10;r++)for(size_t b=0;b<X.size();b++){auto&e=X[b];int own=e.back()[1],oth=X[b^1].back()[1],T=e.back()[0];for(int md=0;md<2;md++){Net z=n;z.g.seed(tg());if(SCR==2)shuffle(z.d.begin(),z.d.end(),z.g);for(int i=0;i<50;i++)step(z,0,0);vector<vector<int>> L;play(z,e,md?1:e.size()-1,T+6,1,&L);
      if(!md){double A=0,B=0;for(int t=T-4;t<T+6;t++)for(int i:L[t]){A+=i/SZ==own;B+=i/SZ==oth;}ok+=A>B?1:A==B?.5:0;sil+=A+B==0;m++;}
      else{int c=0;bool last=false;for(size_t k=1;k<e.size();k++){vector<int> C(64,0);for(int t=e[k][0]-4;t<e[k][0]+GA/2;t++)for(int i:L[t])if(i/SZ<NPR*ST)C[i/SZ]++;int mx=0;for(int j=0;j<NPR*ST;j++)if(j!=e[k][1])mx=max(mx,C[j]);bool g0=C[e[k][1]]>mx;c+=g0;last=g0;}st+=c/(double)(e.size()-1);fr+=last;}}}
     double wn=0;for(float x:n.w)wn+=x>.1;printf("%d,%s,%d,fork,%.4f,%.4f,%.0f,%.4f\n%d,%s,%d,free,%.4f,0,0,0\n%d,%s,%d,steps,%.4f,0,0,0\n",seed,nm,lim,ok/m,sil/m,wn,spk/tk/NE,seed,nm,lim,fr/m,seed,nm,lim,st/m);};
   for(int i=0;i<200;i++)step(n,0,0);for(int s1=0;s1<CAP;s1++){vector<int> o(X.size());iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),G);for(int b:o)play(n,X[b],X[b].size(),X[b].back()[0]+REST/2+G()%REST,1,0);if(s1+1==CAP/4)ask("quarter",CAP/4);}ask("all",CAP);return 0;}
 if(WD>=3){const int SEQ=P["SEQ"];mt19937 q(seed*2+7070707);int ga[8],gb[4],ran[32];bool held[32]={};auto bal=[&](int*p,int m){for(int i=0;i<m;i++)p[i]=i<m/2;shuffle(p,p+m,q);};bal(ga,8);bal(gb,4);for(int i=0;i<32;i++)ran[i]=i%8;shuffle(ran,ran+32,q);
  if(WD<6){bool ok;do{fill(held,held+32,false);int z=0,cb[4]={};for(int i=0;i<8;i++){int b=q()%4;held[i*4+b]=1;z+=ga[i]^gb[b];cb[b]++;}ok=z==4;for(int v:cb)ok&=v==2;}while(!ok);}
  vector<vector<E>> X(32);vector<vector<array<int,3>>> A(32); // A: {첫 후보, 후보 수, 답}
  for(int b=0;b<32;b++){int i=b/4,j=b%4,z=ga[i]^gb[j],T=10+LATE;auto add=[&](int a0,int m,int w){A[b].push_back({a0,m,a0+w});X[b].push_back({T,a0+w,3});};X[b]={{0,i,3},{7,8+j,3}};
   if(WD==3||WD==4)add(12,2,z);if(WD==4)add(14,8,i);if(WD==5)add(12,2,ga[i]),add(14,2,gb[j]);if(WD==6)add(12,8,ran[b]);}
  static vector<vector<int>> hit;auto ask=[&](const char*nm){hit.assign(NE,vector<int>(32,0));mt19937 tg(seed+99);double ok[6]={},an[6]={},m[6]={};for(int r=0;r<4;r++)for(int b=0;b<32;b++){Net z=n;z.g.seed(tg());if(SCR==2)shuffle(z.d.begin(),z.d.end(),z.g);for(int i=0;i<50;i++)step(z,0,0);int T=10+LATE;vector<vector<int>> L;play(z,X[b],2,T+6,1,&L);for(auto&l:L)for(int i:l)hit[i][b]++;vector<int> C(32,0);for(int t=T-4;t<T+6;t++)for(int i:L[t])if(i/SZ<32)C[i/SZ]++;
    bool good=true,any=true;for(auto&a:A[b]){int mx=0,all=0;for(int k=a[0];k<a[0]+a[1];k++){all+=C[k];if(k!=a[2])mx=max(mx,C[k]);}good&=C[a[2]]>mx;any&=all>0;}for(int c:{SEQ?1+b/8:0,WD<6&&held[b]?5:-1}){if(c<0||(c==0&&held[b]))continue;ok[c]+=good;an[c]+=any;m[c]++;}}
   const char*k[]={"seen","b1","b2","b3","b4","new"};for(int c=0;c<6;c++)if(m[c])printf("%d,%s,%d,%s,%.4f,%.4f,0,%.4f\n",seed,nm,CAP,k[c],ok[c]/m[c],1-an[c]/m[c],spk/tk/NE);};
  for(int i=0;i<200;i++)step(n,0,0);vector<int> o;for(int b=0;b<32;b++)if(!held[b])o.push_back(b);
  if(!SEQ)for(int r=0;r<CAP;r++){shuffle(o.begin(),o.end(),G);for(int b:o)play(n,X[b],X[b].size(),10+LATE+REST/2+G()%REST,1,0);if(r+1==CAP/4)ask("quarter");}
  else for(int k=0;k<4;k++){for(int r=0;r<CAP;r++){vector<int> v(o.begin()+k*8,o.begin()+k*8+8);shuffle(v.begin(),v.end(),G);for(int b:v)play(n,X[b],X[b].size(),10+LATE+REST/2+G()%REST,1,0);}if(k<3)ask(("after"+to_string(k+1)).c_str());}
  ask("all");{const int nS=WD==3?14:WD==4?22:WD==5?16:20;long a=0,h=0,u=0;for(int i=0;i<NE;i++)(i<nS*SZ?a:h)+=n.cnt[i],u+=i>=nS*SZ&&n.cnt[i]>5;double wa=0,wm=0;int c=0;for(int i=12*SZ;i<13*SZ;i++)for(int p=0;p<8*SZ;p++){int d=n.d[p*NE+i];if(d>=13&&d<=16)wa+=n.w[p*NE+i],c++;}
   double sp=0,sa=0,sb=0;int hc=0;for(int i=nS*SZ;i<NE;i++){int k=0,A=0,B=0;unsigned pa=0,pb=0;for(int b=0;b<32;b++)if(hit[i][b]>=2)k++,pa|=1u<<b/4,pb|=1u<<b%4;if(k)hc++,sp+=k,sa+=__builtin_popcount(pa),sb+=__builtin_popcount(pb);}
   fprintf(stderr,"hidden: 켜지는 세포 %d, 조합 %.1f/32, 첫 자극 %.1f/8, 둘째 %.1f/4\n",hc,sp/max(1,hc),sa/max(1,hc),sb/max(1,hc));
   fprintf(stderr,"맡은 세포 %.0f 남는 세포 %.1f번, 다섯 번 넘게 켜진 남는 세포 %ld/%d, 첫 자극->결과(때 맞는 것) 세기 %.3f\n",a/(double)(nS*SZ),h/(double)(NE-nS*SZ),u,NE-nS*SZ,wa/c);}return 0;}
 for(int i=0;i<200;i++)step(n,0,0);test(0,1,"all");
 int seen=0;for(int lim:{50,CAP}){for(;seen<lim;seen++){vector<int> o(W.size());iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),G);for(int b:o){if(SCR==1)for(auto&x:n.d)x=1+G()%DM;auto&e=W[b];play(n,e,e.size(),e.back()[0]+REST/2+G()%REST,1,0);}}test(lim,1,"all");if(lim==CAP&&WD==1)test(lim,1.5,"slow");}
double q=n.S;for(float x:n.th)q+=x/NE;fprintf(stderr,"%.2f\n",q);}
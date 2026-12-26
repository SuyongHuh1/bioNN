// F7-R6. F7-R5에 배우는 억제(LI)와 예상된 만큼 덜 배우기(EP, RF1의 것)를 더함. 새 스위치를 끄면 R5와 출력이 같다
// F7-R5. F7-R4에 조용하면 예민해지는 세포(HM 3), 처음 세기로 돌아가는 연결(FL)과 조합 세포를 세는 도구를 더함. 스위치는 methods.md
#include <bits/stdc++.h>
using namespace std;typedef unsigned long long u64;
map<string,double> P{{"WD",1},{"CAP",200},{"NE",600},{"NI",120},{"SZ",24},{"DM",30},{"DLY",1},{"ORD",1},{"INH",1},{"SCR",0},{"LEARN",1},
 {"OQ",0},{"OC",1},{"OJ",0},{"LI",0},{"IE",.05},{"IM",1},{"IT",4},{"ID",.3},{"IL",2},{"IF",0},{"EP",0},{"SEQ",0},{"DP",1},{"KS",0},{"WS",.6},{"CS",0},{"PK",0},{"PRE",0},{"FL",0},{"LO",.2},{"ORA",0},{"OAT",10},{"TP",20000},{"TH",1},{"W0",.1},{"ETA",.1},{"TX",4},{"GI",.3},{"FA",1},{"TF",15},{"TA",3},{"TB",12},{"NOI",.15},{"STR",1},{"LATE",6},{"REST",60},{"HM",0},{"NL",120},{"GL",.1},{"TS",100},{"HR",.02},{"TGT",.0025}};
int NE,NI,SZ,DM;vector<char> orc;int oa=-1,ob=-1,off=1<<30;
struct Net{ // 상태 전부. 복사하면 시험용 회로가 된다
 vector<float> w,v,fa,th,lk,buf,vi,bi;vector<unsigned char> d;vector<u64> h;long t=0;float S=0;vector<float> vl,bl,u,pk,mi,ib,pr;mt19937 g;vector<int> cnt;
};
int main(int c,char**a){int seed=atoi(a[1]);for(int i=2;i+1<c;i+=2){if(!P.count(a[i])){puts(a[i]);return 1;}P[a[i]]=atof(a[i+1]);}
 NE=P["NE"],NI=P["NI"],SZ=P["SZ"],DM=P["DM"];const int R=64,WD=P["WD"],CAP=P["CAP"],DLY=P["DLY"],ORD=P["ORD"],SCR=P["SCR"],LEARN=P["LEARN"],LATE=P["LATE"],REST=P["REST"];
 const int LI=P["LI"],IL=P["IL"],IF=P["IF"];const float IE=P["IE"],IM=P["IM"],ID=P["ID"],EP=P["EP"];const int F0=(WD==3?14:WD==4?22:WD==5?16:WD==6?20:WD==1?11:21)*P["SZ"];float XI[64];for(int k=0;k<64;k++)XI[k]=k<IL?0:exp(-(k-IL)/P["IT"]);const float DP=P["DP"],CS=P["CS"],PK=P["PK"],kP=exp(-1/P["TP"]);const int PRE=P["PRE"];const float FL=P["FL"],LO=P["LO"];const int ORA=P["ORA"],OAT=P["OAT"];const int HM=P["HM"],NL=P["NL"];const float GL=P["GL"]/NL,kS=exp(-1/P["TS"]);const float HR=P["HR"],TGT=P["TGT"];const float TH=P["TH"],W0=P["W0"],ETA=P["ETA"],TX=P["TX"],GI=P["INH"]?P["GI"]:0,FA=P["FA"],kF=exp(-1/P["TF"]),NOI=P["NOI"];
 float X[64];for(int k=0;k<64;k++)X[k]=ORD?exp(-k/TX):1; // 도착한 지 k틱 지난 신호의 흔적. ORD 0이면 최근 64틱에 켜졌기만 하면 1
 Net n;n.g.seed(seed*977+5);auto&G=n.g;auto U=[](mt19937&g){return g()/4294967296.f;};
 n.w.resize(NE*NE);n.d.resize(NE*NE);n.v.assign(NE,0);n.fa.assign(NE,0);n.th.assign(NE,P["TH"]);n.lk.resize(NE);n.buf.assign(R*NE,0);n.vi.assign(NI,0);n.bi.assign(R*NI,0);n.h.assign(NE,0);n.vl.assign(NL,0);n.u.assign(NE,0);n.pr.assign(NE,0);if(LI)n.mi.assign(NE*NE,0),n.ib.assign(8*NE,0);n.pk.assign(NE,0);n.bl.assign(NL,0);n.cnt.assign(NE,0);
 vector<float> wi(NE*NI);
 for(float&x:n.w)x=W0*2*U(G);for(auto&x:n.d)x=1+G()%DM;if(!DLY)fill(n.d.begin(),n.d.end(),1+DM/2);
 if(P["KS"]>0){mt19937 q(seed+7777);const int KS=P["KS"];const float WS=P["WS"];for(int i=0;i<NE;i++)for(int k=0;k<KS;k++)n.w[(q()%NE)*NE+i]=WS*(.5f+q()/4294967296.f);}
 for(int i=0;i<NE;i++)n.w[i*NE+i]=0,n.lk[i]=exp(-1/(P["TA"]*pow(P["TB"]/P["TA"],U(G))));for(float&x:wi)x=2*U(G);vector<float> wl(NE*NL);{mt19937 q(seed+4242);for(float&x:wl)x=2*U(q);}
 vector<float> w00=n.w; // 처음 세기. FL이면 헛것이 된 연결이 0이 아니라 여기로 돌아간다
 // 한 틱. 모든 세포가 늘 같은 일을 한다. ext: 감각이 미는 세포 무리
 double spk=0,tk=0;
 auto step=[&](Net&n,unsigned ext,vector<int>*log){auto&g=n.g;int s=n.t%R;float*in=&n.buf[s*NE];float ih=0;tk++;
  for(int k=0;k<NI;k++){n.vi[k]=n.vi[k]*.6f+n.bi[s*NI+k];n.bi[s*NI+k]=0;if(n.vi[k]>=6)n.vi[k]=0,ih+=GI;}
  n.S*=kS;for(int k=0;k<NL;k++){n.vl[k]=n.vl[k]*.6f+n.bl[k];n.bl[k]=0;if(n.vl[k]>=6)n.vl[k]=0,n.S+=GL;}
  static vector<int> f;f.clear();
  if(EP>0)for(int i=0;i<NE;i++)n.pr[i]=n.pr[i]*n.lk[i]+in[i];
  if(LI){float*q=&n.ib[(n.t%8)*NE];for(int i=0;i<NE;i++)in[i]-=q[i],q[i]=0;}
  for(int i=0;i<NE;i++){n.h[i]<<=1;if(PK>0){n.u[i]=n.u[i]*n.lk[i]+in[i];n.pk[i]=max(n.pk[i]*kP,n.u[i]);n.th[i]=max(TH,PK*n.pk[i]);}n.v[i]=n.v[i]*n.lk[i]+in[i]-ih+NOI*(2*U(g)-1)*2;in[i]=0;if(n.v[i]<-max(.2f,n.th[i]))n.v[i]=-max(.2f,n.th[i]);int b=i/SZ;if((b<32&&(ext>>b&1))||(i>=oa&&i<ob)||(orc.size()&&orc[i]))n.v[i]+=max(1.6f,n.th[i]+n.S)*.9f*(.5f+U(g));n.fa[i]*=kF;if(i<off&&n.v[i]>=max(.2f,n.th[i]+n.S)+n.fa[i])f.push_back(i);}if(HM==3){for(int i=0;i<NE;i++)n.th[i]=min(TH,max(LO,n.th[i]-HR*TGT));for(int i:f)n.th[i]=min(TH,n.th[i]+HR);}if(HM==1){for(float&x:n.th)x-=HR*TGT;for(int i:f)n.th[i]+=HR;for(float&x:n.th)x=max(.2f,x);}if(HM==2){float q=HR*(f.size()/(float)NE-TGT);for(float&x:n.th)x=max(.2f,x+q);}
  for(int i:f){n.v[i]=0;n.fa[i]+=FA;n.h[i]|=1;n.cnt[i]++;if(log)log->push_back(i);}spk+=f.size();
  // 억제도 같은 때 보는 규칙: 저쪽이 켜지고 곧 내가 켜졌으면 저쪽이 나를 누르는 연결이 굵어진다. 켜질 때마다 나가는 누름은 조금 약해진다
  if(LI&&LEARN){for(int i:f){if(IF&&i<F0)continue;for(int p=IF?F0:0;p<NE;p++){if(p==i||!n.h[p])continue;int k=__builtin_ctzll(n.h[p]);if(k<IL&&(n.h[p]>>IL))k=IL+__builtin_ctzll(n.h[p]>>IL);float&M=n.mi[p*NE+i];M+=IE*XI[min(k,63)]*(IM-M);}}}
  if(LI)for(int i:f){if(IF&&i<F0)continue;float*M=&n.mi[i*NE],*q=&n.ib[((n.t+IL)%8)*NE];const float k=LEARN?1-IE*ID:1;for(int j=0;j<NE;j++)q[j]+=M[j],M[j]*=k;}
  for(int i:f){const float er=EP>0?max(0.f,1-EP*n.pr[i]/max(.2f,n.th[i]+n.S)):1;n.pr[i]=0;for(int p=0;p<NE;p++){float&w=n.w[p*NE+i];if(p==i)continue;if(LEARN){u64 m=ORD?n.h[p]>>n.d[p*NE+i]:n.h[p];const float x=m?X[__builtin_ctzll(m)]:0;w+=PRE?ETA*er*x*(1-w):DP==1?ETA*(x-w):ETA*(x*(1-w)-DP*(1-x)*w);}}}
  if(CS>0&&LEARN)for(int i:f){float q=0;for(int p=0;p<NE;p++)q+=n.w[p*NE+i];if(q>CS)for(int p=0;p<NE;p++)n.w[p*NE+i]*=CS/q;}
  for(int i:f){float*w=&n.w[i*NE];const auto*d=&n.d[i*NE];for(int q=0;q<NE;q++)n.buf[(n.t+d[q])%R*NE+q]+=w[q];if(PRE&&LEARN){const float k=1-ETA*DP;if(FL>0){const float*o=&w00[i*NE];for(int q=0;q<NE;q++){const float z=FL*o[q];if(w[q]>z)w[q]=z+(w[q]-z)*k;}}else for(int q=0;q<NE;q++)w[q]*=k;}for(int k=0;k<NI;k++)n.bi[(n.t+1)%R*NI+k]+=wi[i*NI+k];if(GL>0)for(int k=0;k<NL;k++)n.bl[k]+=wl[i*NL+k];}
  n.t++;static double ema=0;ema+=.002*(f.size()-ema);if(ema>.12*NE){if(WD>=3){for(const char*k:{"seen","new","b1","b2","b3","b4"})printf("%d,all,99999,%s,0,0,0,9\n",seed,k);exit(0);}for(const char*k:{"order","gap","length","step1","step2","step3","step4","step5","step6"})if((k[0]==(char)115)==(WD!=1))for(const char*q:{"all","slow"})if(WD==1||*q==(char)97)printf("%d,%s,99999,%s,%s,0,0,9\n",seed,q,k,WD==1?".5":"0");exit(0);}};

 // 세계 1: 시간만 다른 여섯 경험. 무리 0 1 순서, 2 3 간격, 4 길이, 5~10 결과. {시각, 무리, 머무는 틱}, 마지막이 결과
 typedef array<int,3> E;vector<vector<E>> W;int nS;
 if(WD==1){nS=11;W={{{0,0,3},{7,1,3},{10+LATE,5,3}},{{0,1,3},{7,0,3},{10+LATE,6,3}},{{0,2,3},{6,3,3},{9+LATE,7,3}},{{0,2,3},{14,3,3},{17+LATE,8,3}},{{0,4,2},{2+LATE,9,3}},{{0,4,9},{9+LATE,10,3}}};}
 else{nS=21;for(int s=0;s<3;s++){vector<E> e;for(int k=0;k<7;k++)e.push_back({k*(LATE+3),s*7+k,3});W.push_back(e);}}
 auto play=[&](Net&n,const vector<E>&e,int upto,int T,float str,vector<vector<int>>*L){static mt19937 og(seed+5150);vector<char> bad,dl;const float OQ=P["OQ"],OC=P["OC"];const int OJ=P["OJ"];const bool OD=ORA&&(OQ>0||OC<1||OJ>0)&&e.size()>=3&&WD>=3;const int O0=(WD==3?14:WD==4?22:WD==5?16:20)*SZ,Q0=OD?e[0][1]*4+e[1][1]-8:0;if(OD){bad.assign(NE,0);dl.assign(NE,0);for(int b=0;b<32;b++){static vector<char> has;if(has.empty()){mt19937 q(seed+66);has.assign(32,0);for(int k=0;k<32;k++)has[k]=k<OC*32;shuffle(has.begin(),has.end(),q);}for(int k=0;k<ORA;k++){int i=O0+b*ORA+k;bool half=b!=Q0&&(b/4==Q0/4||b%4==Q0%4);bad[i]=has[b]&&(b==Q0||(half&&og()/4294967296.<OQ));dl[i]=OJ?og()%(2*OJ+1)-OJ:0;}}}
   for(int t=0;t<T;t++){unsigned x=0;if(OD){orc.assign(NE,0);for(int i=O0;i<O0+32*ORA;i++)orc[i]=bad[i]&&t>=OAT+dl[i]&&t<OAT+dl[i]+3;}for(int k=0;k<upto;k++)if(t>=(int)lround(e[k][0]*str)&&t<(int)lround((e[k][0]+e[k][2])*str))x|=1u<<e[k][1];if(ORA&&!OD&&e.size()>=3&&WD>=3&&t>=OAT&&t<OAT+3){int q=(e[0][1]*4+e[1][1]-8);oa=(WD==3?14:WD==4?22:WD==5?16:20)*SZ+q*ORA;ob=oa+ORA;}else oa=ob=-1;if(L)L->push_back({});step(n,x,L?&L->back():0);}};
 auto test=[&](int lim,float str,const char*nm){mt19937 tg(seed+lim);
  if(WD==1){const char*k[]={"order","gap","length"};for(int q=0;q<3;q++){double ok=0,sil=0,tm=0,tn=0;for(int r=0;r<20;r++)for(int y=0;y<2;y++){Net z=n;z.g.seed(tg());if(SCR==2)shuffle(z.d.begin(),z.d.end(),z.g);for(int i=0;i<50;i++)step(z,0,0);auto&e=W[q*2+y];int T=lround(e.back()[0]*str);vector<vector<int>> L;play(z,e,e.size()-1,T+6,str,&L);int own=e.back()[1],oth=W[q*2+1-y].back()[1];double A=0,B=0;for(int t=T-4;t<T+6;t++)for(int i:L[t]){if(i/SZ==own)A++,tm+=t-T,tn++;if(i/SZ==oth)B++;}ok+=A>B?1:A==B?.5:0;sil+=A+B==0;}
    printf("%d,%s,%d,%s,%.4f,%.4f,%.2f,%.4f\n",seed,nm,lim,k[q],ok/40,sil/40,tn?tm/tn:0,spk/tk/NE);}}
  else{double ok[6]={},sil[6]={};const int GA=LATE+3;for(int r=0;r<5;r++)for(auto&e:W){Net z=n;z.g.seed(tg());if(SCR==2)shuffle(z.d.begin(),z.d.end(),z.g);for(int i=0;i<50;i++)step(z,0,0);vector<vector<int>> L;play(z,e,1,7*GA,1,&L);for(int k=1;k<7;k++){vector<int> C(32,0);for(int t=e[k][0]-4;t<e[k][0]+GA/2;t++)for(int i:L[t])if(i/SZ<nS)C[i/SZ]++;int own=e[k][1],mx=0;for(int j=0;j<nS;j++)if(j!=own)mx=max(mx,C[j]);ok[k-1]+=C[own]>mx;sil[k-1]+=C[own]+mx==0;}}
   for(int k=0;k<6;k++)printf("%d,%s,%d,step%d,%.4f,%.4f,0,%.4f\n",seed,nm,lim,k+1,ok[k]/15,sil[k]/15,spk/tk/NE);}spk=tk=0;};
 // 세계 3 xor, 4 both(xor와 첫 자극), 5 halves(자극마다 결과 하나), 6 외우기. 첫 자극 여덟(무리 0~7) x 둘째 넷(8~11). 결과는 12부터
 if(WD>=3){const int SEQ=P["SEQ"];mt19937 q(seed*2+7070707);int ga[8],gb[4],ran[32];bool held[32]={};auto bal=[&](int*p,int m){for(int i=0;i<m;i++)p[i]=i<m/2;shuffle(p,p+m,q);};bal(ga,8);bal(gb,4);for(int i=0;i<32;i++)ran[i]=i%8;shuffle(ran,ran+32,q);
  if(WD<6){bool ok;do{fill(held,held+32,false);int z=0,cb[4]={};for(int i=0;i<8;i++){int b=q()%4;held[i*4+b]=1;z+=ga[i]^gb[b];cb[b]++;}ok=z==4;for(int v:cb)ok&=v==2;}while(!ok);}
  vector<vector<E>> X(32);vector<vector<array<int,3>>> A(32); // A: {첫 후보, 후보 수, 답}
  for(int b=0;b<32;b++){int i=b/4,j=b%4,z=ga[i]^gb[j],T=10+LATE;auto add=[&](int a0,int m,int w){A[b].push_back({a0,m,a0+w});X[b].push_back({T,a0+w,3});};X[b]={{0,i,3},{7,8+j,3}};
   if(WD==3||WD==4)add(12,2,z);if(WD==4)add(14,8,i);if(WD==5)add(12,2,ga[i]),add(14,2,gb[j]);if(WD==6)add(12,8,ran[b]);}
  static vector<vector<int>> hit,tm;if(tm.empty()||off==1<<30)tm.assign(NE,{});auto ask=[&](const char*nm){hit.assign(NE,vector<int>(32,0));mt19937 tg(seed+99);double ok[6]={},an[6]={},m[6]={};for(int r=0;r<4;r++)for(int b=0;b<32;b++){Net z=n;z.g.seed(tg());orc.clear();if(SCR==2)shuffle(z.d.begin(),z.d.end(),z.g);for(int i=0;i<50;i++)step(z,0,0);int T=10+LATE;vector<vector<int>> L;play(z,X[b],2,T+6,1,&L);{vector<char> on(NE,0);for(int t=0;t<T;t++)for(int i:L[t]){if(!on[i])tm[i].push_back(b*1000+t);on[i]=1;}for(int i=0;i<NE;i++)hit[i][b]+=on[i];}vector<int> C(32,0);for(int t=T-4;t<T+6;t++)for(int i:L[t])if(i/SZ<32)C[i/SZ]++;
    bool good=true,any=true;for(auto&a:A[b]){int mx=0,all=0;for(int k=a[0];k<a[0]+a[1];k++){all+=C[k];if(k!=a[2])mx=max(mx,C[k]);}good&=C[a[2]]>mx;any&=all>0;}for(int c:{SEQ?1+b/8:0,WD<6&&held[b]?5:-1}){if(c<0||(c==0&&held[b]))continue;ok[c]+=good;an[c]+=any;m[c]++;}}
   const char*k[]={"seen","b1","b2","b3","b4","new"};for(int c=0;c<6;c++)if(m[c])printf("%d,%s,%d,%s,%.4f,%.4f,0,%.4f\n",seed,nm,CAP,k[c],ok[c]/m[c],1-an[c]/m[c],spk/tk/NE);};
  for(int i=0;i<200;i++)step(n,0,0);vector<int> o;for(int b=0;b<32;b++)if(!held[b])o.push_back(b);
  if(!SEQ)for(int r=0;r<CAP;r++){shuffle(o.begin(),o.end(),G);for(int b:o)play(n,X[b],X[b].size(),10+LATE+REST/2+G()%REST,1,0);if(r+1==CAP/4)ask("quarter");}
  else for(int k=0;k<4;k++){for(int r=0;r<CAP;r++){vector<int> v(o.begin()+k*8,o.begin()+k*8+8);shuffle(v.begin(),v.end(),G);for(int b:v)play(n,X[b],X[b].size(),10+LATE+REST/2+G()%REST,1,0);}if(k<3)ask(("after"+to_string(k+1)).c_str());}
  ask("all");{const int F=(WD==3?14:WD==4?22:WD==5?16:20)*SZ;int one=0,act=0,single=0;unsigned cov=0;double sp=0;for(int i=F;i<NE;i++){int k=0,last=0;unsigned pa=0,pb=0;for(int b=0;b<32;b++)if(hit[i][b]>=3)k++,last=b,pa|=1u<<b/4,pb|=1u<<b%4;if(!k)continue;act++;sp+=k;if(k==1)one++,cov|=1u<<last;else if(__builtin_popcount(pa)==1||__builtin_popcount(pb)==1)single++;}
   int cb=__builtin_popcount(cov);{double pur=0,sd=0,tt=0,wr=0,wo=0;int c=0,rest=0;for(int i=F;i<NE;i++){int k=0,b0=0,all=0;for(int b=0;b<32;b++){all+=hit[i][b];if(hit[i][b]>=3)k++,b0=b;}if(k!=1)continue;c++;pur+=hit[i][b0]/(double)all;double m=0,q=0,z=0;for(int x:tm[i])if(x/1000==b0)m+=x%1000,q+=(x%1000)*(x%1000),z++;m/=z;sd+=sqrt(max(0.,q/z-m*m));tt+=m;
     for(int g=12;g<20;g++){double a=0;int u=0;for(int j=g*SZ;j<g*SZ+SZ;j++){int d=n.d[i*NE+j];if(fabs(m+d-(10+LATE+1))<=2)a+=n.w[i*NE+j],u++;}a/=max(1,u);if(g==A[b0][0][2])wr+=a;else wo+=a/7;}}
     c=max(c,1);fprintf(stderr,"P,%.4f,%.2f,%.2f,%.4f,%.4f\n",pur/c,tt/c,sd/c,wr/c,wo/c);}off=F;ask("free_off");off=1<<30;double q=0;for(int i=F;i<NE;i++)q+=n.th[i]/(NE-F);
   fprintf(stderr,"%d,%d,%d,%d,%.2f,%.2f\n",act,one,cb,single,sp/max(1,act),q);}return 0;}
 for(int i=0;i<200;i++)step(n,0,0);test(0,1,"all");
 int seen=0;for(int lim:{50,CAP}){for(;seen<lim;seen++){vector<int> o(W.size());iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),G);for(int b:o){if(SCR==1)for(auto&x:n.d)x=1+G()%DM;auto&e=W[b];play(n,e,e.size(),e.back()[0]+REST/2+G()%REST,1,0);}}test(lim,1,"all");if(lim==CAP&&WD==1)test(lim,1.5,"slow");}
double q=n.S;for(float x:n.th)q+=x/NE;fprintf(stderr,"%.2f\n",q);}
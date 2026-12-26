// Q3T3. 입력 이름 없이 지연 구조를 만드는 초기 조건 대조.
// Q3T2 송신별 지연 후보 수 대조
// Q3T. Q3D의 발화와 학습을 그대로 두고 지연 배치와 시험을 바꾼다.
// Q3D (Q3 원본에서 생성). F7-Q2에 자극마다 세포를 늘릴 때 신호를 고르게 줄이기(KN)와 목표 활동량의 배수(HM)를 더했다. 켜지 않으면 Q2와 출력이 같다
#include <bits/stdc++.h>
using namespace std;typedef unsigned long long u64;
map<string,double> P{{"MODE",0},{"HS",0},{"EP",0},{"Y",0},{"FORK",0},{"SEQ",0},{"WD",1},{"CAP",200},{"NE",600},{"NI",120},{"SZ",24},{"DM",30},{"DLY",1},{"ORD",1},{"INH",1},{"SCR",0},{"LEARN",1},
 {"TH",1.6},{"W0",.1},{"ETA",.1},{"TX",4},{"GI",.3},{"FA",1},{"TF",15},{"TA",3},{"TB",12},{"NOI",.15},{"STR",1},{"LATE",6},{"REST",60},{"NA",2},{"NB",2},{"PC",1},{"HR",0},{"HP",.003},{"FI",0},{"DP",0},{"DIR",1},{"SPD",0},{"RI",0},{"IE",1},{"NEWR",0},{"CUT",0},{"BIG",0},{"REC",3},{"GL",0},{"TS",100},{"KN",0},{"HX",1e9},{"HM",1}};
int NE,NI,SZ,DM;
struct Net{vector<float> pr,gs,bs;vector<long> last;double ema=0; // 상태 전부. 복사하면 시험용 회로가 된다
 vector<float> w,v,fa,lk,buf,vi,bi;vector<unsigned char> d;vector<u64> h;long t=0;mt19937 g;vector<int> cnt;bool kill=0;vector<float> ho;float S=0;
};
int main(int c,char**a){int seed=atoi(a[1]);for(int i=2;i+1<c;i+=2){if(!P.count(a[i])){puts(a[i]);return 1;}P[a[i]]=atof(a[i+1]);}
 NE=P["NE"],NI=P["NI"],SZ=P["SZ"],DM=P["DM"];const int R=64,WD=P["WD"],CAP=P["CAP"],DLY=P["DLY"],ORD=P["ORD"],SCR=P["SCR"],LEARN=P["LEARN"],LATE=P["LATE"],REST=P["REST"];
 const int NA=P["NA"],NB=P["NB"];const float PC=P["PC"];int first=NE;const bool NEWR=P["NEWR"]>.5;const float GL=P["GL"],kS=exp(-1/P["TS"]);const float HX=P["HX"];const float KN=P["KN"]?24.f/SZ:1;const float HR=P["HR"],HP=P["HP"]*P["HM"],DP=P["DP"];const float TH=P["TH"],W0=P["W0"],ETA=P["ETA"],TX=P["TX"],GI=P["INH"]?P["GI"]:0,FA=P["FA"],kF=exp(-1/P["TF"]),NOI=P["NOI"];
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
 const bool hs=P["HS"];const float ep=P["EP"];
 float tau[4],dec[4];vector<int> typ(NE,-1);mt19937 rg(seed+177);
 for(int j=0;j<4;j++)tau[j]=30*pow(50./30,j/3.),dec[j]=exp(-1/tau[j]);
 if(hs){for(auto &k:typ)if(U(rg)<.3)k=rg()%4;n.gs.resize(4*NE);n.bs.resize(4*R*NE);n.last.assign(NE,-10000);}
 n.pr.resize(NE);
 double spk=0,tk=0;
 bool plastic=true;auto step=[&](Net&n,unsigned ext,vector<int>*log){auto&g=n.g;int s=n.t%R;float*in=&n.buf[s*NE];float ih=0;tk++;
  for(int k=0;k<NI;k++){n.vi[k]=n.vi[k]*.6f+n.bi[s*NI+k];n.bi[s*NI+k]=0;if(n.vi[k]>=6){n.vi[k]=0;if(RI>0){for(int i=0;i<NE;i++)if(nr[i*NI+k])il[i]+=GI*gk;}else ih+=GI;}}
  if(hs)for(int j=0;j<4;j++)for(int i=0;i<NE;i++){
   float &z=n.gs[j*NE+i], &b=n.bs[(j*R+s)*NE+i];z=z*dec[j]+b;b=0;in[i]+=2*(1-dec[j])*z;}
  if(ep)for(int i=0;i<NE;i++)n.pr[i]=n.pr[i]*n.lk[i]+in[i];
  static vector<int> f;f.clear();n.S*=kS;
  for(int i=0;i<NE;i++){n.h[i]<<=1;n.v[i]=n.v[i]*n.lk[i]+in[i]-ih-il[i]+NOI*(2*U(g)-1)*2;in[i]=0;il[i]=0;if(n.v[i]<-TH)n.v[i]=-TH;int b=i/SZ;if(b<32&&(ext>>b&1))n.v[i]+=TH*.9f*(.5f+U(g));n.fa[i]*=kF;if(HR>0)n.ho[i]=max(.2f-TH,n.ho[i]-HR*HP);if(n.v[i]>=TH+n.fa[i]+n.ho[i]+n.S&&!(n.kill&&i>=first))f.push_back(i);}
  for(int i:f){n.v[i]=0;n.fa[i]+=FA;n.ho[i]=min(HX,n.ho[i]+HR);n.h[i]|=1;n.cnt[i]++;if(log)log->push_back(i);}spk+=f.size();n.S+=GL*f.size()/NE*10;
  for(int i:f){float er=ep?max(0.f,1-ep*n.pr[i]/max(.001f,TH+n.fa[i]-FA+max(.2f-TH,n.ho[i]-HR)+n.S-GL*f.size()/NE*10)):1;n.pr[i]=0;for(int p=0;p<NE;p++){float&w=n.w[p*NE+i];if(p==i||!on[p*NE+i])continue;if(LEARN&&plastic){u64 m=ORD?n.h[p]>>n.d[p*NE+i]:n.h[p];float x=m?X[__builtin_ctzll(m)]:0;
 if(typ[p]>=0){long age=m?__builtin_ctzll(m):n.t-n.last[p]-n.d[p*NE+i];x=exp(-age/tau[typ[p]]);}x*=er;w+=NEWR?ETA*x*(1-w):ETA*(x-w);}}}
  for(int i:f){float*w=&n.w[i*NE];const auto*d=&n.d[i*NE];if(typ[i]>=0){n.last[i]=n.t;for(int q=0;q<NE;q++)n.bs[(typ[i]*R+(n.t+d[q])%R)*NE+q]+=w[q]*KN;}else for(int q=0;q<NE;q++)n.buf[(n.t+d[q])%R*NE+q]+=w[q]*KN;for(int k=0;k<NI;k++)n.bi[(n.t+1)%R*NI+k]+=wi[i*NI+k]*KN;if(DP>0&&LEARN&&plastic)for(int q=0;q<NE;q++)w[q]*=1-DP;}
  n.t++;n.ema+=.002*(f.size()-n.ema);if(n.ema>.12*NE){throw 1;}};
 typedef array<int,3> E;
 auto play=[&](Net&n,const vector<E>&e,int upto,int T,float str,vector<vector<int>>*L){for(int t=0;t<T;t++){unsigned x=0;for(int k=0;k<upto;k++)if(t>=(int)lround(e[k][0]*str)&&t<(int)lround((e[k][0]+e[k][2])*str))x|=1u<<e[k][1];if(L)L->push_back({});step(n,x,L?&L->back():0);}};
 const int mode=P["MODE"];
 const int Y=8*SZ;
 const string label=vector<string>{"edge","s1","b1","cycle","cycle37","cycleRnd","near","near37","nearRnd","distance","leak"}.at(mode);
 const int k=(mode==0||mode==9)?19:1;
 vector<int>d(NE);
 for(int p=0;p<NE;p++)d[p]=1+p%19;
 auto hist=d;
 auto conflicts=[&](const vector<int>&v){
   int pairs=0;
   for(int p=0;p<NE;p++)for(int j=1;j<=18;j++)pairs+=(v[p]==v[(p+j)%NE]);
   return pairs;
 };
 int before=-1,after=-1,exchanges=0;
 if(k==1){
   mt19937 gen(seed+9911);
   if(mode<3||mode>=6)shuffle(d.begin(),d.end(),gen);
   if(mode==2){
     int rem[20]={};for(int v:d)rem[v]++;
     for(int g=0;g<8;g++){
       vector<int> v(19);iota(v.begin(),v.end(),1);
       shuffle(v.begin(),v.end(),gen);
       for(int j=0;j<SZ;j++){d[g*SZ+j]=v[j%19];rem[v[j%19]]--;}
       shuffle(d.begin()+g*SZ,d.begin()+(g+1)*SZ,gen);
     }
     int p=8*SZ;
     for(int v=1;v<=19;v++){assert(rem[v]>=0);for(int j=0;j<rem[v];j++)d[p++]=v;}
     assert(p==NE);shuffle(d.begin()+8*SZ,d.end(),gen);
   }
   before=conflicts(d);
   if(mode>=6&&mode<=8){
     mt19937 pairgen(seed+12131);
     int total=before;
     for(int j=0;j<100*NE;j++){
       const int p=pairgen()%NE,q=(p+1)%NE;
       // 인접쌍의 공통 이웃은 교환 전후 총 일치 수가 같다.
       int l=d[(p-18+NE)%NE],r=d[(q+18)%NE];
       int delta=(l==d[q])+(r==d[p])-(l==d[p])-(r==d[q]);
       if(delta<0){swap(d[p],d[q]);exchanges++;total+=delta;}
     }
     assert(total==conflicts(d));
   }
   after=conflicts(d);
   auto copy=d;sort(copy.begin(),copy.end());sort(hist.begin(),hist.end());assert(copy==hist);
   vector<int> pos(NE);iota(pos.begin(),pos.end(),0);
   if(mode==4||mode==7)for(int&v:pos)v=v*37%NE;
   if(mode==5||mode==8){mt19937 rng(seed+33173);shuffle(pos.begin(),pos.end(),rng);}
   assert(set<int>(pos.begin(),pos.end()).size()==size_t(NE));
   for(int p=0;p<NE;p++)for(int i=0;i<NE;i++)
     n.d[p*NE+i]=mode==10?10:d[pos[p]];
   if(mode==10)before=after=-1;
 }
 int palette=0,delivered=0,links=0,used=0;
 for(int p=0;p<NE;p++){
   unsigned mask=0;
   for(int i=0;i<NE;i++)if(p!=i&&on[p*NE+i]){
     links++;mask|=1u<<n.d[p*NE+i];
   }
   used+=__builtin_popcount(mask);
   assert(__builtin_popcount(mask)<=k);
 }
 for(int g=0;g<8;g++){
   unsigned mask=0;
   for(int p=g*SZ;p<(g+1)*SZ;p++)mask|=1u<<n.d[p*NE];
   if(k==1)palette+=__builtin_popcount(mask);
   for(int i=Y;i<Y+96;i++){
     unsigned m=0;
     for(int p=g*SZ;p<(g+1)*SZ;p++)if(on[p*NE+i])m|=1u<<n.d[p*NE+i];
     delivered+=__builtin_popcount(m);
   }
 }
 vector<vector<E>> W;
 for(int a=0;a<4;a++)for(int b=0;b<4;b++)
   W.push_back({{0,a,3},{7,4+b,3},{16,8+((a^b)&1),3}});
 mt19937 order(seed+714);
 vector<int> ids(16);iota(ids.begin(),ids.end(),0);
 bool dead=false;
 try{
   for(int t=0;t<200;t++)step(n,0,0);
   for(int r=0;r<CAP;r++){
     shuffle(ids.begin(),ids.end(),order);
     for(int b:ids)play(n,W[b],3,16+REST/2+order()%REST,1,0);
   }
 }catch(int){dead=true;}
 double train=spk/tk/NE;
 {
   cout<<seed<<","<<label<<","<<links<<","<<used<<","<<before<<","<<after<<","<<exchanges<<","<<(k==1?palette/8.:-1)<<","<<delivered/768.<<","<<train<<",";
   try{
     if(dead)throw 1;
     Net z=n;plastic=false;
     mt19937 tests(seed+991);
     spk=tk=0;
     int hits[96][16]={};string bits[2];
     for(int r=0;r<5;r++)for(int b=0;b<16;b++){
       Net u=z;u.g.seed(tests());
       for(int i=0;i<50;i++)step(u,0,0);
       vector<vector<int>> L;play(u,W[b],2,36,1,&L);
       int c[2][2]={};
       for(int t=0;t<36;t++)for(int i:L[t])if(i>=Y&&i<Y+96){
         if(t<=21)hits[i-Y][b]++;
         int k=i/SZ==W[b][2][1]?0:1;
         if(t>=12&&t<=21)c[0][k]++;
         if(t>=7)c[1][k]++;
       }
       for(int j=0;j<2;j++){
         int x=c[j][0],y=c[j][1];
         bits[j]+=x>y?'1':x<y?'0':x?'t':'s';
       }
     }
     int active=0,own=0,wrong=0;
     for(int i=0;i<96;i++){
       bool hit=false;
       for(int b=0;b<16;b++)if(hits[i][b]>=5){
         hit=true;(i/SZ+8==W[b][2][1]?own:wrong)++;
       }
       active+=hit;
     }
     cout<<spk/tk/NE<<","<<active<<","<<own<<","<<wrong<<","<<bits[0]<<","<<bits[1]<<",0\n";
   }catch(int){cout<<",,,,,,1\n";}
 }
}

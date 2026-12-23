// F7-P5L. P5K의 "세포가 함께"에 몫 나누기(RU/BU 세포의 평생 몫, MU·MV 같은 순간의 몫, BX 세포의 양보)와 세포 무리로 읽기(ID)를 더했다
#include <bits/stdc++.h>
#include <xmmintrin.h>
using namespace std;
const int SN=32,D=3;typedef array<char,SN> It;vector<It> P;
int M=512,KA=8,NE=16,NX=16,REST=0,RL=1,SP=0,EX=0,LC=1,OV=4,MS=0,IM=0,RP=16,CN=0,CV=0,LO=0,MO=0,GR=0,SH=1,cls=1,RU=0,BV=0,ID=0;double BU=0,MU=0,MV=0,PR=1,BX=0,BH=0;double GA=.02,CD=.1,KD=.1;double ETA=.3,DEL=.02,SMIN=1./256,S0=1,FZ=1,FD=.95,NO=1,GE=1,ED=.05,TH=0,BAD=0;
struct Net{int M;vector<vector<int>> in;vector<float> Q,w,sw,v,sv,e,z,pw,pv,kw,kv,c,n;vector<char> x,mw,mv,bw,bv;mt19937 g,gn;
 double U(){return gn()/4294967296.;}
 float spd(){double u=g()/4294967296.;if(SP==0)return S0;if(SP==1)return u<.5?1:SMIN;return exp(log(SMIN)*u);} // 0 한 가지, 1 둘, 2 연속(로그 고르게)
 void init(int m,int seed){M=m;g.seed(seed);gn.seed(seed+99);in.assign(M,{});for(auto&a:in){vector<int>o(SN);iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),g);a.assign(o.begin(),o.begin()+8);}w.assign(M*M,0);pw=kw=w;bw.assign(M*M,0);bv.assign(SN*M,0);c.assign(M,0);n=c;Q=c;sw.resize(M*M);for(auto&a:sw)a=spd();v.assign(SN*M,0);pv=kv=v;sv.resize(SN*M);for(auto&a:sv)a=spd();mw.assign(M*M,1);mv.assign(SN*M,1);auto cutm=[&](vector<char>&m,int R,int C,bool post,int n){fill(m.begin(),m.end(),0);vector<int>o(M);iota(o.begin(),o.end(),0);for(int a=0;a<R;a++){shuffle(o.begin(),o.end(),g);for(int q=0;q<n;q++)m[post?o[q]*M+a:a*M+o[q]]=1;}};if(CN)cutm(mw,M,M,true,CN);if(CV)cutm(mv,SN,M,false,CV);e.assign(M,0);z.assign(M,0);x.assign(M,0);}
 void still(){fill(z.begin(),z.end(),0);fill(x.begin(),x.end(),0);}
 void tick(const It*ext,bool learn,bool use=true){static vector<pair<float,int>> s;s.resize(M);static vector<float>d;d.assign(M,0);
  for(int j=0;j<M;j++)if(x[j]){const float*a=&w[j*M];for(int i=0;i<M;i++)d[i]+=a[i];}static vector<float>rc;rc=d; // w[j*M+i]: j에서 i로
  for(int i=0;i<M;i++){d[i]+=GE*e[i]-z[i]+NO*U();if(BX)d[i]-=BH?BX*Q[i]/(Q[i]+BH):BX*Q[i];if(ext)for(int c:in[i])d[i]+=5*(*ext)[c];s[i]={d[i],i};}
  nth_element(s.begin(),s.begin()+KA,s.end(),greater<>()); // 경주: 가장 세게 밀린 KA개가 먼저 도착
  static vector<char>y;y.assign(M,0);for(int q=0;q<KA;q++)if(s[q].first>TH)y[s[q].second]=1;
  if(learn){for(int i=0;i<M;i++)n[i]+=y[i];for(int j=0;j<M;j++)if(x[j])for(int q=0;q<KA;q++){int i=s[q].second;if(y[i]&&i!=j&&mw[j*M+i]){int q2=j*M+i;auto&a=w[q2];if(MU){float f=1-rc[i]/MU;if(f>0&&(PR>=1||U()<PR))a+=(PR<1?1.:ETA)*f*(1-a);kw[q2]=max(kw[q2],a);}else{a+=ETA*(1-a);kw[q2]=1;}bw[q2]|=cls;if(MO==1)pw[q2]+=GA*(1-pw[q2]);}}
   float sc[SN]={};if(MV)for(int q=0;q<KA;q++){int i=s[q].second;if(y[i])for(int c=0;c<SN;c++)sc[c]+=v[c*M+i];}
   if(ext)for(int q=0;q<KA;q++){int i=s[q].second;if(y[i])for(int c=0;c<SN;c++)if((*ext)[c]&&mv[c*M+i]){int q2=c*M+i;auto&a=v[q2];if(MV){float f=1-sc[c]/MV;if(f>0&&(PR>=1||U()<PR))a+=(PR<1?1.:ETA)*f*(1-a);kv[q2]=max(kv[q2],a);}else{a+=ETA*(1-a);kv[q2]=1;}bv[q2]|=cls;if(MO==1)pv[q2]+=GA*(1-pv[q2]);}}}
  for(int i=0;i<M;i++){z[i]=z[i]*FD+(y[i]?FZ:0);if(use&&y[i])e[i]=1;}x.swap(y);}
 void fade(){for(int i=0;i<M;i++)c[i]+=CD*(n[i]-c[i]),n[i]=0;static vector<float>h;h=c;if(MO==4)rotate(h.begin(),h.begin()+M/2,h.end());
  auto f=[&](vector<float>&a,vector<float>&p,vector<float>&k,int R){float g=GA,d=DEL,kd=1-KD;for(int j=0;j<R;j++){float*A=&a[j*M],*P=&p[j*M],*K=&k[j*M];const float*H=h.data();
   if(MO>=2){if(MO==3)for(int i=0;i<M;i++)P[i]+=min(1.f,g*H[i])*(A[i]>.1f)*(1-P[i]);else for(int i=0;i<M;i++)P[i]+=min(1.f,g*H[i])*K[i]*(1-P[i]);}
   }
   if(RU&&(BV==1||(BV==0&&R==M)||(BV==2&&R==SN))){static vector<float>S,L;S.assign(M,0);L.assign(M,1e-9);
    // 몫을 나눔: 세포마다 p의 합이 BU를 넘으면 넘친 만큼 거둔다. 1 덜 굳은 쪽부터, 2 모두 고르게, 3 요즘 덜 쓰인 쪽부터
    auto y=[&](const float*P,const float*K,int i){return RU==1?P[i]*(1-P[i]):RU==2?P[i]:P[i]*(1-min(1.f,K[i]));};
    for(int j=0;j<R;j++){const float*P=&p[j*M],*K=&k[j*M];for(int i=0;i<M;i++)S[i]+=P[i],L[i]+=y(P,K,i);}
    for(int i=0;i<M;i++)L[i]=S[i]>BU?min(1.f,(S[i]-float(BU))/L[i]):0;
    for(int j=0;j<R;j++){float*P=&p[j*M];const float*K=&k[j*M];for(int i=0;i<M;i++)P[i]-=L[i]*y(P,K,i);}}
   for(int j=0;j<R;j++){float*A=&a[j*M],*P=&p[j*M],*K=&k[j*M];for(int i=0;i<M;i++){float q=1-d*(1-P[i]);A[i]*=q;P[i]*=SH?q:1-d;K[i]*=kd;}}};
  f(w,pw,kw,M);f(v,pv,kv,SN);for(auto&a:e)a*=1-ED;
  if(BX){fill(Q.begin(),Q.end(),0);for(int j=0;j<M;j++){const float*P=&pw[j*M];for(int i=0;i<M;i++)Q[i]+=P[i];}}}
 It out(){float s[SN],t[SN];int n=0;for(int i=0;i<M;i++)n+=x[i];It o{};if(!n)return o;for(int c=0;c<SN;c++){s[c]=0;for(int i=0;i<M;i++)if(x[i])s[c]+=v[c*M+i];t[c]=s[c];}nth_element(t,t+7,t+SN,greater<>());for(int c=0;c<SN;c++)o[c]=s[c]>=t[7]&&s[c]>0;return o;}
};
int id(const It&o){int na=0;for(char b:o)na+=b;double b=0;int bi=-1;for(size_t e=0;e<P.size();e++){double u=0;for(int c=0;c<SN;c++)u+=o[c]&&P[e][c];if(na)u/=sqrt(na*8.);if(u>b)b=u,bi=e;}return b<.7?-1:bi;}
vector<vector<float>> CP;
void cells(Net&z,int upto){CP.assign(upto,vector<float>(z.M));auto g0=z.gn;auto e0=z.e;for(int a=0;a<upto;a++){z.still();for(int u=0;u<D;u++){z.tick(&P[a],false,false);for(int i=0;i<z.M;i++)CP[a][i]+=z.x[i];}float q=0;for(float b:CP[a])q+=b*b;for(float&b:CP[a])b/=sqrt(q);}z.gn=g0;z.e=e0;z.still();}
int idc(Net&z){double b=0;int bi=-1;for(size_t a=0;a<CP.size();a++){double u=0;for(int i=0;i<z.M;i++)if(z.x[i])u+=CP[a][i];u/=sqrt(KA);if(u>b)b=u,bi=a;}return b<.35?-1:bi;}
int main(int ac,char**av){_mm_setcsr(_mm_getcsr()|0x8040);int seed=atoi(av[1]);map<string,double*>pm{{"ETA",&ETA},{"DEL",&DEL},{"SMIN",&SMIN},{"S0",&S0},{"FZ",&FZ},{"FD",&FD},{"NO",&NO},{"GE",&GE},{"ED",&ED},{"TH",&TH},{"BAD",&BAD},{"GA",&GA},{"CD",&CD},{"KD",&KD},{"BU",&BU},{"MU",&MU},{"MV",&MV},{"PR",&PR},{"BX",&BX},{"BH",&BH}};map<string,int*>pi{{"M",&M},{"KA",&KA},{"NE",&NE},{"NX",&NX},{"REST",&REST},{"RL",&RL},{"SP",&SP},{"EX",&EX},{"LC",&LC},{"OV",&OV},{"MS",&MS},{"IM",&IM},{"RP",&RP},{"CN",&CN},{"CV",&CV},{"LO",&LO},{"MO",&MO},{"GR",&GR},{"SH",&SH},{"RU",&RU},{"BV",&BV},{"ID",&ID}};
 for(int a=2;a+1<ac;a+=2){string k=av[a];double b=atof(av[a+1]);if(pi.count(k))*pi[k]=b;else *pm.at(k)=b;}
 mt19937 gen(seed+578654);while((int)P.size()<6*NE){It p;for(int i=0;i<SN;i++)p[i]=i<8;shuffle(p.begin(),p.end(),gen);bool ok=true;for(auto&q:P){int ip=0;for(int i=0;i<SN;i++)ip+=p[i]&&q[i];ok&=ip<=OV;}if(ok)P.push_back(p);}
 Net n;n.init(M,seed*31+7);mt19937 g(seed+5);
 // 떠올리기: 자극을 3틱 주고 끊은 뒤 12틱 안에 처음 나온 다른 자극들
 auto recall=[&](Net&z,int a,int len){vector<int>L;z.still();for(int u=0;u<D;u++)z.tick(&P[a],false,false);for(int u=0;u<12*len;u++){z.tick(0,false,false);int i=ID?idc(z):id(z.out());if(i<0||i==(L.empty()?a:L.back()))continue;L.push_back(i);if((int)L.size()==len)break;}L.resize(2,-9);return L;};
 mt19937 gr(seed+77);vector<int>reps(NE);vector<double>imm(NE);for(int s=0;s<NE;s++){reps[s]=GR?lround(exp2(1+7*(gr()/4294967296.))):IM&&s%IM==0?NX*RP:NX;cls=reps[s]<12?1:reps[s]<80?2:4;
  for(int e=0;e<reps[s];e++){int b=s*6+3*(g()%2);n.still();int it[3]={b,b+1,b+2};if(g()/4294967296.<BAD)it[1+g()%2]=s*6+g()%6;for(int u=0;u<3*D;u++)n.tick(&P[it[u/D]],true);n.fade();}
  auto meas=[&](int tag){Net z=n;printf("S,%d,%d,%d",seed,s,tag);for(int m=0;m<=s;m++){double o1=0,o2=0;for(int q=0;q<2;q++){int b=m*6+3*q;auto L=recall(z,b,2);o1+=L[0]==b+1;o2+=L[0]==b+1&&L[1]==b+2;o1+=recall(z,b+1,1)[0]==b+2;}printf(",%.2f/%.1f",o1/4,o2/2);}puts("");};
  if(ID)cells(n,6*(s+1));
  {auto sg=n.gn;auto se=n.e;double o=0;for(int q=0;q<2;q++){int b=s*6+3*q;o+=recall(n,b,1)[0]==b+1;o+=recall(n,b+1,1)[0]==b+2;}n.still();n.gn=sg;n.e=se;imm[s]=o/4;}
  if(s==NE-1||(MS&&(s+1)%MS==0))meas(0);
  if(REST){n.still();map<int,int>rc;int ok=0,nf=0,last=-1;for(int u=0;u<REST;u++){n.tick(0,RL,EX);if(u%9==8)n.fade();int i=id(n.out());if(i<0)continue;rc[i/6]++;if(last>=0&&i!=last&&last%3<2)nf++,ok+=i==last+1;last=i;}
   if(s==0||s==3||s==NE-1||(MS&&(s+1)%MS==0)){printf("R,%d,%d,%d,%d",seed,s,ok,nf);for(int m=0;m<=s;m++)printf(",%.3f",rc[m]/double(REST));puts("");meas(1);}}
 }
 printf("N,%d",seed);for(int a:reps)printf(",%d",a);puts("");printf("I,%d",seed);for(double a:imm)printf(",%.2f",a);puts("");
 // 남은 연결(세기 .1 초과)의 풀리는 빠르기 분포: -log2(1-p)를 0.5칸씩, 마지막은 12 이상
 int H[45]={},hv[45]={};for(size_t q=0;q<n.w.size();q++)if(n.w[q]>.1)H[min(44,int(-2*log2(max(1e-9,1.-n.pw[q]))))]++;for(size_t q=0;q<n.v.size();q++)if(n.v[q]>.1)hv[min(44,int(-2*log2(max(1e-9,1.-n.pv[q]))))]++;
 int B[8]={},Z[3]={};auto cnt=[&](vector<float>&a,vector<float>&p,vector<char>&b){for(size_t q=0;q<a.size();q++)if(a[q]>.1){double l=1.-p[q];Z[l>.35?0:l>.001?1:2]++;if(l<.1)B[(int)b[q]]++;}};cnt(n.w,n.pw,n.bw);cnt(n.v,n.pv,n.bv);
 printf("B,%d",seed);for(int a:B)printf(",%d",a);for(int a:Z)printf(",%d",a);puts("");
 {vector<float>q(M);for(int j=0;j<M;j++)for(int i=0;i<M;i++)q[i]+=n.pw[j*M+i];sort(q.begin(),q.end());float t=0,h=0;for(int i=0;i<M;i++){t+=q[i];if(i>=M*3/4)h+=q[i];}int z=0;for(float a:q)z+=a<1;printf("Q,%d,%.3f,%.1f,%d\n",seed,h/t,t/M,z);}
 printf("H,%d",seed);for(int a:H)printf(",%d",a);puts("");printf("V,%d",seed);for(int a:hv)printf(",%d",a);puts("");
}

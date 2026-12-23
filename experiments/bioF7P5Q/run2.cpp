// F7-P5Q. P5M의 두 무리 코드에 앞에서 뒤로 가는 연결의 어긋남(UM 1, 세기 UE)을 더했다
#include <bits/stdc++.h>
#include <xmmintrin.h>
using namespace std;
const int SN=32,D=3,KA=8;typedef array<char,SN> It;typedef vector<int> VI;typedef vector<float> VF;
int NE=128,OV=5,GR=1,NX=16,B=1,FX=0,GI=1,MA=512,MB=1024,VA=0,UM=0;double UE=.3;double BB=0,AL=0,LA=0,LU=0,LW=0,PT=1,IG=5;double ETA=.3,DEL=.02,GA=.3,CD=.1,KD=.1,BX=.03,FZ=1,FD=.95,FB=1,YB=.03,ED=.05,GB=1,NB=1;
vector<It> P;
// 연결 뭉치. 줄은 상대, 칸은 주인 세포
struct Pr{int R,C;VF a,p,k;void init(int r,int c){R=r;C=c;a.assign(r*c,0);p=k=a;}
 void hit(int r,int c){int q=r*C+c;a[q]+=ETA*(1-a[q]);k[q]=1;}
 // 세포 i가 켜졌는데 상대가 조용했던 연결은 l만큼 약해진다. 오래가는 연결은 덜
 void miss(const VI&on,int i,double l){static vector<char>x;x.assign(R,0);for(int j:on)x[j]=1;for(int j=0;j<R;j++)if(!x[j]){int q=j*C+i;a[q]*=1-l*(1-PT*p[q]);}}
 void fade(const VF&h){float g=GA,d=DEL,kd=1-KD;const float*H=h.data();for(int j=0;j<R;j++){float*A=&a[j*C],*Q=&p[j*C],*K=&k[j*C];for(int i=0;i<C;i++){Q[i]+=min(1.f,g*H[i])*K[i]*(1-Q[i]);float q=1-d*(1-Q[i]);A[i]*=q;Q[i]*=q;K[i]*=kd;}}}
 int used(){int n=0;for(float x:a)n+=x>.1;return n;}
 VF load(){VF q(C,0);for(int j=0;j<R;j++)for(int i=0;i<C;i++)q[i]+=p[j*C+i];return q;}};
struct Gr{int M;VF e,z,c,n,Q,d;VI on;Pr v;mt19937 g;double fz,bx;
 void init(int m,int seed,double f,double b){M=m;fz=f;bx=b;g.seed(seed);e.assign(M,0);z=c=n=Q=d=e;v.init(SN,M);}
 void still(){fill(z.begin(),z.end(),0);on.clear();}
 // d에 받은 양이 들어 있을 때 가장 세게 밀린 KA개가 켜진다
 void race(bool learn,double ge,double no){static vector<pair<float,int>> s;s.resize(M);for(int i=0;i<M;i++)s[i]={d[i]+float(ge*e[i]-z[i]+no*(g()/4294967296.)-bx*Q[i]),i};nth_element(s.begin(),s.begin()+KA,s.end(),greater<>());on.resize(KA);for(int q=0;q<KA;q++)on[q]=s[q].second;for(auto&a:z)a*=FD;for(int i:on){z[i]+=fz;if(learn)n[i]++;}}
 void end(){for(int i=0;i<M;i++)c[i]+=CD*(n[i]-c[i]),n[i]=0;v.fade(c);for(auto&a:e)a*=1-ED;}
 It out(){float s[SN]={},t[SN];It o{};if(on.empty())return o;for(int c=0;c<SN;c++)for(int i:on)s[c]+=v.a[c*M+i];copy(s,s+SN,t);nth_element(t,t+7,t+SN,greater<>());for(int c=0;c<SN;c++)o[c]=s[c]>=t[7]&&s[c]>0;return o;}};
struct Net{Gr A,Z;Pr w,u,r,si;vector<VI> in,fx;
 void init(int seed){A.init(MA,seed*31+106,FZ,BX);Z.init(MB,seed*31+977,FB,YB);w.init(MA,MA);if(AL)si.init(SN,MA);mt19937 g(seed*31+7);auto pick=[&](int n,int of,vector<VI>&t){t.assign(n,{});for(auto&a:t){VI o(of);iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),g);a.assign(o.begin(),o.begin()+8);}};pick(MA,SN,in);if(B){if(FX)pick(MB,MA,fx);else u.init(MA,MB);if(BB)r.init(MB,MB);}}
 void still(){A.still();if(B)Z.still();}
 void tick(const It*ext,bool learn){VI old=A.on;fill(A.d.begin(),A.d.end(),0);for(int j:old){const float*a=&w.a[j*MA];for(int i=0;i<MA;i++)A.d[i]+=a[i];}if(ext)for(int i=0;i<MA;i++)for(int c:in[i])A.d[i]+=IG*(*ext)[c];if(ext&&AL)for(int c=0;c<SN;c++)if((*ext)[c]){const float*a=&si.a[c*MA];for(int i=0;i<MA;i++)A.d[i]+=AL*a[i];}A.race(learn,1,1);
  if(learn){for(int j:old)for(int i:A.on)if(i!=j)w.hit(j,i);if(ext)for(int i:A.on){for(int c=0;c<SN;c++)if((*ext)[c]){A.v.hit(c,i);if(AL)si.hit(c,i);}A.e[i]=1;}}
  if(learn){VI sx;if(ext)for(int c=0;c<SN;c++)if((*ext)[c])sx.push_back(c);for(int i:A.on){if(AL&&LA&&ext)si.miss(sx,i,LA);if(LW&&old.size())w.miss(old,i,LW);}}
  if(!B)return;VI ob=Z.on;fill(Z.d.begin(),Z.d.end(),0);if(FX){static vector<char>x;x.assign(MA,0);for(int j:A.on)x[j]=1;for(int i=0;i<MB;i++)for(int j:fx[i])Z.d[i]+=5*x[j];}else for(int j:A.on){const float*a=&u.a[j*MB];for(int i=0;i<MB;i++)Z.d[i]+=a[i];}
  if(BB)for(int j:ob){const float*a=&r.a[j*MB];for(int i=0;i<MB;i++)Z.d[i]+=BB*a[i];}
  Z.race(learn,GB,NB);if(learn){if(!FX){if(UM){vector<char>x(MA,0);for(int j:A.on)x[j]=1;for(int j=0;j<MA;j++){float p=0;for(int i:Z.on)p+=u.a[j*MB+i]/KA;for(int i:Z.on){int q=j*MB+i;float d=x[j]-(UM==1?p:u.a[q]);if(d==0)continue;u.a[q]=max(0.f,min(1.f,u.a[q]+float(UE)*d*(d>0?1:1-u.p[q])));if(x[j])u.k[q]=1;}}}else for(int j:A.on)for(int i:Z.on)u.hit(j,i);}if(LU&&!FX)for(int i:Z.on)u.miss(A.on,i,LU);if(BB)for(int j:ob)for(int i:Z.on)if(i!=j)r.hit(j,i);if(ext)for(int i:Z.on){for(int c=0;c<SN;c++)if((*ext)[c])Z.v.hit(c,i);Z.e[i]=1;}}}
 void fade(){A.end();w.fade(A.c);if(AL)si.fade(A.c);A.Q=w.load();if(B){Z.end();if(!FX){u.fade(Z.c);Z.Q=u.load();}if(BB)r.fade(Z.c);}}};
// 매번 조금 다른 자극: 켜진 감각 VA개를 꺼진 것과 바꾼다
It vary(It p,mt19937&g){for(int q=0;q<VA;q++){int a,b;do a=g()%SN;while(!p[a]);do b=g()%SN;while(p[b]);p[a]=0;p[b]=1;}return p;}
int id(const It&o){int na=0;for(char b:o)na+=b;if(!na)return -1;double b=0;int bi=-1;for(size_t e=0;e<P.size();e++){double u=0;for(int c=0;c<SN;c++)u+=o[c]&&P[e][c];u/=sqrt(na*8.);if(u>b)b=u,bi=e;}return b<.7?-1:bi;}
vector<VF> CP[2];int idc(Gr&z,vector<VF>&C){double b=0;int bi=-1;for(size_t a=0;a<C.size();a++){double u=0;for(int i:z.on)u+=C[a][i];u/=sqrt(KA);if(u>b)b=u,bi=a;}return b<.35?-1:bi;}
int main(int ac,char**av){_mm_setcsr(_mm_getcsr()|0x8040);int seed=atoi(av[1]);map<string,double*>pm{{"ETA",&ETA},{"DEL",&DEL},{"GA",&GA},{"BX",&BX},{"FB",&FB},{"YB",&YB},{"UE",&UE},{"GB",&GB},{"NB",&NB},{"BB",&BB},{"AL",&AL},{"LA",&LA},{"LU",&LU},{"LW",&LW},{"PT",&PT},{"IG",&IG}};map<string,int*>pi{{"NE",&NE},{"GR",&GR},{"NX",&NX},{"B",&B},{"FX",&FX},{"GI",&GI},{"MA",&MA},{"MB",&MB},{"VA",&VA},{"UM",&UM},{"OV",&OV}};
 for(int a=2;a+1<ac;a+=2){string k=av[a];if(pi.count(k))*pi[k]=atoi(av[a+1]);else *pm.at(k)=atof(av[a+1]);}
 mt19937 gen(seed+578654);while((int)P.size()<6*NE){It p;for(int i=0;i<SN;i++)p[i]=i<8;shuffle(p.begin(),p.end(),gen);bool ok=true;for(auto&q:P){int ip=0;for(int i=0;i<SN;i++)ip+=p[i]&&q[i];ok&=ip<=OV;}if(ok)P.push_back(p);}
 Net n;n.init(seed);mt19937 g(seed+5),gr(seed+77),gv(seed+55),gc(seed+66);VI reps(NE);
 struct St{mt19937 a,b;VF e,f;};auto save=[&]{return St{n.A.g,n.Z.g,n.A.e,n.Z.e};};auto load=[&](St&s){n.A.g=s.a;n.Z.g=s.b;n.A.e=s.e;n.Z.e=s.f;n.still();};
 auto protos=[&](int up){St s=save();for(int q=0;q<1+B;q++)CP[q].assign(up,VF(q?MB:MA));for(int a=0;a<up;a++){n.still();for(int t=0;t<D;t++){n.tick(&P[a],false);for(int q=0;q<1+B;q++)for(int i:(q?n.Z:n.A).on)CP[q][a][i]++;}for(int q=0;q<1+B;q++){float l=0;for(float b:CP[q][a])l+=b*b;for(float&b:CP[q][a])b/=sqrt(l);}}load(s);};
 // 읽는 자리 넷: 0 A에서 감각, 1 A 무리, 2 B에서 감각, 3 B 무리
 auto rec=[&](int a,int len,bool grp){array<VI,4>L;n.still();It cue=vary(P[a],gc);for(int t=0;t<D;t++)n.tick(&cue,false);for(int t=0;t<12*len;t++){n.tick(0,false);for(int q=0;q<2+2*B;q++){if((int)L[q].size()>=len||(q%2&&!grp))continue;Gr&z=q<2?n.A:n.Z;int i=q%2?idc(z,CP[q/2]):id(z.out());if(i<0||i==(L[q].empty()?a:L[q].back()))continue;L[q].push_back(i);}}for(auto&l:L)l.resize(2,-9);return L;};
 auto test=[&](int m,bool grp,double*o1,double*o2){for(int q=0;q<4;q++)o1[q]=o2[q]=0;for(int h=0;h<2;h++){int b=m*6+3*h;auto L=rec(b,2,grp);auto K=rec(b+1,1,grp);for(int q=0;q<4;q++){o1[q]+=(L[q][0]==b+1)/4.+(K[q][0]==b+2)/4.;o2[q]+=(L[q][0]==b+1&&L[q][1]==b+2)/2.;}}};
 printf("N,%d",seed);vector<array<double,4>> imm(NE);
 for(int s=0;s<NE;s++){reps[s]=GR?lround(exp2(1+7*(gr()/4294967296.))):NX;printf(",%d",reps[s]);
  for(int e=0;e<reps[s];e++){int b=s*6+3*(g()%2);n.still();It S[3];for(int q=0;q<3;q++)S[q]=vary(P[b+q],gv);for(int t=0;t<3*D;t++)n.tick(&S[t/D],true);n.fade();}
  bool grp=GI&&(s<32||s>=NE-32);if(grp)protos(6*(s+1));St t=save();double a[4],b[4];test(s,grp,a,b);load(t);for(int q=0;q<4;q++)imm[s][q]=q%2&&!grp?-1:a[q];}
 puts("");protos(6*NE);vector<array<double,4>>o(NE),w(NE);for(int m=0;m<NE;m++){double a[4],b[4];test(m,true,a,b);for(int q=0;q<4;q++)o[m][q]=a[q],w[m][q]=b[q];}
 for(int q=0;q<2+2*B;q++){printf("I%d,%d",q,seed);for(auto&a:imm)printf(",%.2f",a[q]);puts("");printf("S%d,%d",q,seed);for(int m=0;m<NE;m++)printf(",%.2f/%.1f",o[m][q],w[m][q]);puts("");}
 // 모임: 같은 자극의 다른 변형끼리, 다른 자극끼리 켜진 무리의 닮음. 변형을 원형으로 알아보는 비율(감각, A, B)
 if(VA){double sm[2]={},df[2]={},ok[3]={};int c=0;vector<VF> last[2];for(int m=0;m<NE;m++)if(reps[m]>=32)for(int h=0;h<6;h++){int a=m*6+h;VF v[2][2];for(int t=0;t<2;t++){It x=vary(P[a],gc);n.still();for(int q=0;q<1+B;q++)v[t][q].assign(q?MB:MA,0);for(int u=0;u<D;u++){n.tick(&x,false);for(int q=0;q<1+B;q++)for(int i:(q?n.Z:n.A).on)v[t][q][i]++;}for(int q=0;q<1+B;q++){double l=0;for(float b:v[t][q])l+=b*b;for(float&b:v[t][q])b/=sqrt(l);}if(!t){double b=0;int bi=-1;for(size_t e=0;e<P.size();e++){double u=0;for(int s=0;s<SN;s++)u+=x[s]&&P[e][s];if(u>b)b=u,bi=e;}ok[0]+=bi==a;for(int q=0;q<1+B;q++){double b=0;int bi=-1;for(size_t e=0;e<CP[q].size();e++){double u=0;for(size_t i=0;i<v[t][q].size();i++)u+=v[t][q][i]*CP[q][e][i];if(u>b)b=u,bi=e;}ok[1+q]+=bi==a;}}}
  for(int q=0;q<1+B;q++){double u=0,w=0;for(size_t i=0;i<v[0][q].size();i++)u+=v[0][q][i]*v[1][q][i];sm[q]+=u;if(c){for(size_t i=0;i<v[0][q].size();i++)w+=v[0][q][i]*last[q].back()[i];df[q]+=w;}last[q].push_back(v[0][q]);}c++;}
  printf("G,%d",seed);for(int q=0;q<2;q++)printf(",%.3f,%.3f",sm[q]/c,df[q]/max(1,c-1));for(double x:ok)printf(",%.3f",x/c);puts("");}
 printf("U,%d,%d,%d,%d,%d,%d\n",seed,n.w.used(),n.A.v.used(),B&&!FX?n.u.used():0,B?n.Z.v.used():0,BB?n.r.used():0);
}

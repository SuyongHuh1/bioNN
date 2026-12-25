// F7-U6. F7-U5에 표시 세포(TG, TM, struct Tag)를 더했다. 스위치 뜻은 methods.md

#include "../bioF7L1/common.h"
#include <climits>
const int M=N*8;typedef vector<float> VF;
// 가설 스위치
double PO=.5,PG=0,SH=0,SB=0,RK=0;int SY=0,TE=0,AGE=1024;double QP=0,QE=.1,QR=.02;int SP=0,RG=0,G1=160,G2=320,pt[N];
// 배선 다시 묶기: 0..G1 첫 무리, G1..G2 둘째 무리, 나머지는 만나는 무리. 무리 안의 연결은 그대로 두고 밖으로 나가는 것만 안으로 접는다
void regroup(Net&n,int seed){mt19937 g(seed+515151);auto lo=[&](int i){return i<G1?0:i<G2?G1:G2;};auto hi=[&](int i){return i<G1?G1:i<G2?G2:N;};for(int i=0;i<N;i++){n.in[i]=-1;pt[i]=0;}for(int k=0;k<8;k++)n.in[2*k]=k,n.in[G1+2*k]=k,pt[G1+2*k]=1;
 for(int i=0;i<N;i++)for(int k=0;k<8;k++){int L=lo(i),H=hi(i),j=n.e[i][k].j;if(i>=G2&&k<6)j=(k<3?0:G1)+g()%(k<3?G1:G2-G1);else j=L+((j-L)%(H-L)+(H-L))%(H-L);auto bad=[&](int j){bool b=j==i;for(int l=0;l<k;l++)b|=n.e[i][l].j==j;return b;};while(bad(j)){if(i>=G2&&k<6)j=(k<3?0:G1)+g()%(k<3?G1:G2-G1);else j=L+g()%(H-L);}n.e[i][k].j=j;}
 for(int i=0;i<N;i++)n.dist[i]=n.in[i]<0?999:0;bool c=1;while(c){c=0;for(int i=0;i<N;i++)for(auto a:n.e[i])if(n.dist[i]>1+n.dist[a.j])n.dist[i]=1+n.dist[a.j],c=1;}}
// 감각이 보이는 것. SP 0 원래대로, 1 자극별로 나눔, 2 줄별로 나눔(두 자극을 다 봄), 3 나누지 않음
// 스스로 맡는 자리. 무리 넷(96칸씩)과 만나는 무리(128칸). st: 0 비어 있음, 1 문이 열림, 2 담고 닫힘
// 표시. 무리마다 표시 세포 TG개 가운데 하나만 켜진다. TM 1 무늬에 더함, 2 표시만 남김, 3 아무 표시로 바꿈, 4 처음 그대로
int TG=0,TM=1,TC=0,TR=0,nvv[1600]={};double HB=0,pu[4][8]={};double NZ=.5,NT=1000,nz[4][8]={};double TL_=.1,GE=.2,TB=.05;struct Tag{double g[4][8][96],v[1600][8];int s1,s2,k1,k2;double c[4][96],Rt[8];
 void init(int seed){mt19937 m(seed);normal_distribution<double> G(0,.1);for(auto&a:g)for(auto&b:a)for(double&x:b)x=G(m);memset(v,0,sizeof v);}
 int win(int s){int b=0;double bv=-1e9;for(int k=0;k<TG;k++){double d=nz[s][k]+HB*(1-TG*pu[s][k]);for(int i=0;i<96;i++)d+=c[s][i]*g[s][k][i];if(d>bv)bv=d,b=k;}return b;}
 // 켜지는 것: 표시 하나씩, 두 표시가 만나는 세포 하나
 void feat(int a,int b,int*f){f[0]=s1*8+a;f[1]=s2*8+b;f[2]=64+(s1*4+s2)*64+a*8+b;}
 void pred(int a,int b,double*R){int f[3];feat(a,b,f);for(int q=0;q<8;q++){R[q]=0;for(int j:f)R[q]+=v[j][q];}}
};static Tag tg,ts;static int giv[8];static mt19937 tr;
int NS=2,DR=1,TRN=0,DV=0,dur[3]={4,6,0},PS[3][8][8],now[3],oid[3];double DN=.3,DE=.05;char st[64][4];int sn[64];double dw[5][4];mt19937 dg;
void slots(Net&n,int seed){mt19937 g(seed+616161);const int Z=96,S=4*Z;for(int i=0;i<N;i++){n.in[i]=-1;pt[i]=0;}for(int s=0;s<4;s++)for(int k=0;k<8;k++)n.in[s*Z+2*k]=k,pt[s*Z+2*k]=s;
 for(int i=0;i<N;i++)for(int k=0;k<8;k++){int L=i<S?i/Z*Z:S,H=i<S?L+Z:N,j=n.e[i][k].j;bool m=i>=S&&k<6;if(m)j=g()%S;else j=L+((j-L)%(H-L)+(H-L))%(H-L);auto bad=[&](int j){bool b=j==i;for(int l=0;l<k;l++)b|=n.e[i][l].j==j;return b;};while(bad(j))j=m?g()%S:L+g()%(H-L);n.e[i][k].j=j;}
 for(int i=0;i<N;i++)n.dist[i]=n.in[i]<0?999:0;bool c=1;while(c){c=0;for(int i=0;i<N;i++)for(auto a:n.e[i])if(n.dist[i]>1+n.dist[a.j])n.dist[i]=1+n.dist[a.j],c=1;}}
// 감각이 바뀔 때만 문이 움직인다. 열린 무리는 닫히고, 빈 무리 가운데 방금 닫힌 무리에서 오는 연결(dw)이 가장 센 것이 연다(DN만큼 흔들림). 연 연결은 굳고 진 연결은 닳는다
void doors(){int t=0;if(DV)for(int k=0;k<NS;k++)dur[k]=NS==2?3+dg()%4:3+dg()%2;for(int k=0;k<NS;k++)for(int d=0;d<dur[k];d++)sn[t++]=k;while(t<64)sn[t++]=-1;normal_distribution<double> G(0,DN);char s[4]={};int p=4;const int*last=0;for(int t=0;t<64;t++){const int*c=sn[t]<0?0:PS[sn[t]][now[sn[t]]];
  bool ch=c!=last&&!(c&&last&&equal(c,c+8,last));if(DR==3)for(int g=0;g<4;g++)s[g]=c?1:2;else if(ch){for(int g=0;g<4;g++)if(s[g]==1)s[g]=2;if(c){int b=-1;double bv=-1e9;if(DR==0)b=sn[t];else for(int g=0;g<4;g++)if(!s[g]){double v=DR==2?dg()/4294967296.:dw[p][g]+G(dg);if(v>bv)bv=v,b=g;}
    if(b>=0){if(DR==1&&TRN)for(int g=0;g<4;g++)if(!s[g])dw[p][g]+=DE*((g==b)-dw[p][g]);s[b]=1;p=b;oid[sn[t]]=b;}}}last=c;copy(s,s+4,st[t]);}}
inline bool inF(const Net&n,int t,int i){return n.in[i]>=0&&(SP==4?st[t][pt[i]]!=2:t<10);}
inline int show(const Net&n,int t,int i,int a){int l=n.in[i],p=t>=4;if(SP==4)return st[t][pt[i]]==1&&sn[t]>=0?PS[sn[t]][now[sn[t]]][l]:0;if(SP==1&&pt[i]!=p)return 0;if(SP==2&&pt[i]!=(l>=4))return 0;return n.pat[t<4][0][l]^(t<4?a/2:a%2);}
int QC=0,WD=0,HO=1;int WA=8,WB=4;int ga[32],gb[16],PA[32][8],PB[16][8],hA[32][4],hB[16][4],rl[512];bool held[512];int PN=2,RD=0,NOIN=0;double RL=.05,RBF=.2,AMF=0;vector<int> rd;int GR=0,OR=0,NXS=1,LE=1,NB=1,RB=0,AM=0;int MD=0,ROWS=0,EQ=1,RND=0,TL=0;double BA=.5;double RV=0,PV=0;int FAST=0,DIR=1,NET=0,WIDE=0,LO=1,HI=2,KEEP=0,TRC=0,ORC=0,LAG=0,DEP=4,CAP=4096,END=22,WAVE=6,KT=2,RACE=0,POOL=32,OUTR=0,JIT=0,DIAG=0,FAR=3;double HL=0,HC=0,HG=0;double RF=.15,RT=.0625,KA=.5,KF=0,GF=.25;
struct Z{Net&n;Sim s;int th[N],dout[N],tie[N];int te[T+3][N];bool ok[N];vector<int> valid;VF up,dn,ku,kd,al,ac;double ag=0;
 Z(Net&n,Sim&b):n(n),s(b),up(M),dn(M),ku(M),kd(M),al(M),ac(N){iota(tie,tie+N,0);{mt19937 tg(4242);shuffle(tie,tie+N,tg);}for(int i=0;i<N;i++)th[i]=ceil(s.th[i]),dout[i]=n.out[i]>=0?0:999;for(int i:rd)dout[i]=0;rv.assign((rd.size()+1)*8,0);da.assign(rd.size()+1,1);
  bool ch=1;while(ch){ch=0;for(int j=0;j<N;j++)for(auto e:n.e[j])if(dout[e.j]>dout[j]+1)dout[e.j]=dout[j]+1,ch=1;}
  for(int i=0;i<N;i++){ok[i]=n.in[i]<0&&dout[i]<999&&(WIDE==1?true:WIDE==2?n.out[i]>=0:WIDE==3?n.out[i]<0:n.out[i]<0&&dout[i]>=FAR);if(ok[i])for(int k=0;k<8;k++)valid.push_back(i*8+k);}}
 int wv[8]={1,1,1,1,1,1,1,1};int vote(int t,int j){return (2*s.x[t+3][n.idx[j]]-1)*wv[j];}
 int lines,ticks;vector<double> rv,da;double R[8];
 double feel(int a){run(a);if(RD){int K=rd.size();fill(R,R+8,0);for(int o=0;o<=K;o++){double d=1;if(o<K){int c=0;for(int t=END-8;t<END;t++)c+=s.x[t+3][rd[o]];d=c/8.;}da[o]=d;if(TG&&TM==2)d=0,da[o]=0;if(d)for(int q=0;q<8;q++)R[q]+=d*rv[o*8+q];}
   if(TG){tg.s1=oid[0];tg.s2=oid[1];for(int s:{tg.s1,tg.s2}){double n2=0;for(int i=0;i<96;i++){int c=0;for(int t=END-8;t<END;t++)c+=this->s.x[t+3][s*96+i];tg.c[s][i]=c;n2+=c*c;}n2=n2>0?1/sqrt(n2):0;for(double&x:tg.c[s])x*=n2;}
    tg.k1=tg.win(tg.s1);tg.k2=tg.win(tg.s2);if(TM==5)tg.k1=giv[now[0]],tg.k2=now[1];if(TM==6)tg.k1=ga[now[0]],tg.k2=gb[now[1]];tg.pred(tg.k1,tg.k2,tg.Rt);for(int q=0;q<8;q++)R[q]+=tg.Rt[q];}
   double E=0;int ix[8];iota(ix,ix+8,0);stable_sort(ix,ix+8,[&](int x,int y){return R[x]>R[y];});bool on[8]={};for(int q=0;q<4;q++)on[ix[q]]=R[ix[0]]!=R[ix[7]];lines=0;for(int q=0;q<8;q++){double S=wv[q]>0;E+=(S-R[q])*(S-R[q]);pl[q]=on[q];lines+=on[q]==(wv[q]>0);}return -E;}
  lines=ticks=0;for(int j=0;j<8;j++){int c=0;for(int t=END-8;t<END;t++)c+=vote(t,j)>0;ticks+=c;lines+=c>4;pl[j]=(wv[j]>0)==(c>4);}return GR?ticks:lines;}
 bool pl[8];void learnRead(double*D,double*Rr){double z2=0;int K=rd.size();for(int o=0;o<=K;o++)z2+=D[o]*D[o];for(int o=0;o<=K;o++)if(D[o])for(int q=0;q<8;q++)rv[o*8+q]+=RL*D[o]*((wv[q]>0)-Rr[q])/max(1.,z2/8);}
 int score(){int c=0;for(int t=END-8;t<END;t++)for(int j=0;j<8;j++)c+=vote(t,j);return c;}
 // RACE 0 문턱. 1 경주: 이웃 POOL개 중 문턱까지의 여유가 큰 RF 비율만 켜진다. 2 문턱도 넘고 경주도 이겨야(넘침만 막음). 3 둘 중 하나(조용함만 깨움). 입력이 하나도 없으면(V<1) 켜지지 않는다
 __attribute__((noinline)) int run(int a){if(!RACE){s.run(n,a,END);for(int t=0;t<END;t++)copy(th,th+N,te[t+3]);return score()>0;}
  static int key[N];int K=max(1,(int)lround(RF*POOL));
  for(int t=0;t<END;t++){for(int i=0;i<N;i++){int y=0;for(int k=0;k<8;k++){auto e=n.e[i][k];y+=s.w[i][k]*s.x[t+3-e.d][e.j];}s.v[t+3][i]=y;key[i]=(y-th[i])*1024+tie[i];}
   for(int b=0;b<N;b+=POOL){static int v[N];int c=0;for(int i=b;i<b+POOL;i++)if(!inF(n,t,i)&&(OUTR||n.out[i]<0))v[c++]=key[i];int cut=INT_MIN/2;if(c>K){nth_element(v,v+K-1,v+c,greater<int>());cut=v[K-1];}
    for(int i=b;i<b+POOL;i++){int r=cut==INT_MIN/2?-99:th[i]+(int)ceil((cut-tie[i])/1024.);if(!OUTR&&n.out[i]>=0)r=th[i];else r=RACE==1?max(1,r):RACE==2?max(th[i],r):min(th[i],max(1,r));te[t+3][i]=r;
     s.x[t+3][i]=inF(n,t,i)?show(n,t,i,a):n.out[i]>=0&&t<4?0:s.v[t+3][i]>=r;}}
   if(OR&&t>=4){int k[8],o[8];for(int j=0;j<8;j++)k[j]=s.v[t+3][n.idx[j]]*1024+tie[n.idx[j]],o[j]=k[j];nth_element(o,o+3,o+8,greater<int>());for(int j=0;j<8;j++){int i=n.idx[j];int r=(int)ceil((o[3]-tie[i])/1024.);te[t+3][i]=r;s.x[t+3][i]=s.v[t+3][i]>=r;}}}
  return score()>0;}
 bool forced(int t,int i){return inF(n,t,i)||(t<4&&n.out[i]>=0);}
 mt19937 jg{777};static void mg(float&a,float b){a+=(1.f-a)*b;}
 // side 1: 틀린 쪽에 투표한 출력을 바꾸려면, side 0: 맞는 쪽에 투표한 출력을 깨려면, side 2: 모든 출력(기존)
 void sig(int want,int side,VF&U,VF&D){fill(U.begin(),U.end(),0);fill(D.begin(),D.end(),0);if(TRC){trace(want,side,U,D);return;}
  static float back[T+3][N];memset(back,0,sizeof back);
  if(RD){int K=rd.size();vector<double> G(K),nr(K);double mx=1e-9,nm=1e-9;for(int o=0;o<K;o++){for(int q=0;q<8;q++)nr[o]+=rv[o*8+q]*rv[o*8+q];nr[o]=sqrt(nr[o]);nm=max(nm,nr[o]);}for(int o=0;o<K;o++){for(int q=0;q<8;q++)G[o]+=((wv[q]>0)-R[q])*rv[o*8+q];mx=max(mx,fabs(G[o]));}for(int o=0;o<K;o++)for(int t=END-8;t<END;t++)if(side==2)back[t+3][rd[o]]=nr[o]/nm;else if((G[o]>0)!=s.x[t+3][rd[o]])back[t+3][rd[o]]=side==3?min(1.,fabs(G[o])):fabs(G[o])/mx;}
  else for(int t=END-8;t<END;t++)for(int j=0;j<8;j++){int c=vote(t,j)*want;if(side==2||(side==1?c<0:c>0))back[t+3][n.idx[j]]=1;}
  for(int t=END-1;t>=0;t--)for(int i=0;i<N;i++){float a=back[t+3][i];if(!a||forced(t,i))continue;int V=s.v[t+3][i],y=s.x[t+3][i],m=y?V-te[t+3][i]:te[t+3][i]-1-V,d=y?-1:1;float so=a*float(GF)/((1+m)*(1+m));
   for(int k=0;k<8;k++){auto e=n.e[i][k];int p=t+3-e.d,q=i*8+k,b=s.x[p][e.j],w=s.w[i][k],dx=(1-2*b)*w;
    if(p>=3&&w){bool hit=(V+dx>=te[t+3][i])!=y;float r=hit?a:(DIR&&dx*d<=0)?0:so;if(r>0){int pp=p;if(JIT)pp=min(p+(int)(jg()%(2*JIT+1))-JIT,t+2);if(pp>=3)mg(back[pp][e.j],r);}}
    if(!b||!ok[i])continue;
    if(!DIR){int o=abs(w)==2?-1:1,de=o*n.sign[e.j];float u=((V+de>=te[t+3][i])!=y)?a:so;mg(o>0?U[q]:D[q],u);continue;}
    float u=((V+d>=te[t+3][i])!=y)?a:so;mg(d*n.sign[e.j]>0?U[q]:D[q],u);}}}
 // 시간을 거꾸로 되짚지 않는다. 세포는 "더 켜져야/덜 켜져야"만 받고, 연결은 겪는 동안 남긴 네 흔적으로 고친다
 void trace(int want,int side,VF&U,VF&D){static float E[2][M],Mg[2][2][M];memset(E,0,sizeof E);memset(Mg,0,sizeof Mg);
  for(int t=0;t<END;t++)for(int i=0;i<N;i++){if(forced(t,i)||dout[i]>=999)continue;int V=s.v[t+3][i],y=s.x[t+3][i],m=y?V-th[i]:th[i]-1-V,d=y?-1:1;float so=float(GF)/((1+m)*(1+m));
   for(int k=0;k<8;k++){auto e=n.e[i][k];int p=t+3-e.d,q=i*8+k,b=p>=3?s.x[p][e.j]:0,w=s.w[i][k],dx=(1-2*b)*w;if(b)mg(E[y][q],((V+d>=th[i])!=y)?1:so);if(p>=3&&w&&dx*d>0)mg(Mg[y][b][q],((V+dx>=th[i])!=y)?1:so);}}
  static float Rr[2][N],Q[2][N];memset(Rr,0,sizeof Rr);float sd[2][N]={};for(int j=0;j<8;j++){int i=n.idx[j],c[2]={};for(int t=END-8;t<END;t++){int v=vote(t,j)*want;if(side==2||(side==1?v<0:v>0))c[s.x[t+3][i]]++;}for(int y=0;y<2;y++)sd[y][i]=c[y]/8.f;}
  memcpy(Rr,sd,sizeof sd); // [0] 더 켜져야, [1] 덜 켜져야
  for(int h=0;h<WAVE;h++){memcpy(Q,sd,sizeof sd);for(int i=0;i<N;i++)for(int y=0;y<2;y++)if(Rr[y][i]>1e-5f)for(int k=0;k<8;k++){int q=i*8+k,j=n.e[i][k].j;for(int b=0;b<2;b++)if(Mg[y][b][q]>0)mg(Q[b][j],Rr[y][i]*Mg[y][b][q]);}memcpy(Rr,Q,sizeof Q);}
  for(int q:valid){int i=q/8,g=n.sign[n.e[i][q%8].j];for(int y=0;y<2;y++){float u=Rr[y][i]*E[y][q];if(u>0)mg((y?-1:1)*g>0?U[q]:D[q],u);}}}
 int mag(int q){return abs(s.w[q/8][q%8]);}
 void bump(int q,int o){int&w=s.w[q/8][q%8];w=n.sign[n.e[q/8][q%8].j]*(abs(w)+o);}
};
__attribute__((noinline)) void keep(float*__restrict k,const float*__restrict u){float f=1-KF,a=KA;for(int q=0;q<M;q++){float x=k[q]*f;k[q]=x+(1.f-x)*a*u[q];}}
int pc(int x){return __builtin_popcount(x);}
#include <immintrin.h>
int main(int c,char**a){_mm_setcsr(_mm_getcsr()|0x8040);int seed=atoi(a[1]);map<string,int*>pi{{"DIR",&DIR},{"FAST",&FAST},{"MD",&MD},{"ROWS",&ROWS},{"EQ",&EQ},{"RND",&RND},{"NB",&NB},{"GR",&GR},{"OR",&OR},{"RD",&RD},{"PN",&PN},{"QC",&QC},{"WA",&WA},{"WB",&WB},{"SP",&SP},{"NS",&NS},{"TG",&TG},{"TM",&TM},{"TC",&TC},{"TR",&TR},{"DV",&DV},{"DR",&DR},{"RG",&RG},{"WD",&WD},{"HO",&HO},{"NOIN",&NOIN},{"LE",&LE},{"SY",&SY},{"TE",&TE},{"AGE",&AGE},{"RB",&RB},{"AM",&AM},{"TL",&TL},{"NET",&NET},{"WIDE",&WIDE},{"LO",&LO},{"HI",&HI},{"KEEP",&KEEP},{"TRC",&TRC},{"ORC",&ORC},{"DEP",&DEP},{"CAP",&CAP},{"END",&END},{"WAVE",&WAVE},{"KT",&KT},{"RACE",&RACE},{"POOL",&POOL},{"OUTR",&OUTR},{"JIT",&JIT},{"DIAG",&DIAG},{"FAR",&FAR}};map<string,double*>pd{{"RT",&RT},{"DN",&DN},{"TE",&TL_},{"GE",&GE},{"TB",&TB},{"NZ",&NZ},{"HB",&HB},{"NT",&NT},{"DE",&DE},{"KA",&KA},{"KF",&KF},{"GF",&GF},{"RF",&RF},{"HL",&HL},{"RV",&RV},{"PO",&PO},{"SH",&SH},{"SB",&SB},{"RK",&RK},{"RL",&RL},{"RBF",&RBF},{"QP",&QP},{"QE",&QE},{"QR",&QR},{"AMF",&AMF},{"PG",&PG},{"BA",&BA},{"PV",&PV},{"HC",&HC},{"HG",&HG}};
 for(int i=2;i+1<c;i+=2){string k=a[i];if(pi.count(k))*pi[k]=atoi(a[i+1]);else *pd.at(k)=atof(a[i+1]);}
 for(int type:{0,5}){static Net*np;np=new Net(seed,N,16);Net&n=*np;wire(n,seed,type);if(SP==4){slots(n,seed);}else if(SP)regroup(n,seed);if(!ports(n,seed,DEP)){printf("SKIP,%d,%d\n",seed,type);continue;}
  if(RD){rd.clear();vector<int> c;for(int i=0;i<N;i++)if(n.dist[i]>=DEP&&n.dist[i]<999&&(!RG||(RG==1?i>=G2:i<G2)))c.push_back(i);mt19937 g(seed+4141);shuffle(c.begin(),c.end(),g);if((int)c.size()>RD)c.resize(RD);rd=c;fill(n.out,n.out+N,-1);}
  static Sim*bp;bp=new Sim(n);
  // 문턱 보정 틱은 기존과 같은 28
  {mt19937 g(seed+88800);int o[]={0,1,2,3};for(int b=0;b<8;b++){shuffle(o,o+4,g);for(int r:o){bp->run(n,r,28);for(int i=0;i<N;i++){int k=0;for(int t=4;t<28;t++)k+=bp->x[t+3][i];if(n.in[i]<0)bp->th[i]=clamp(bp->th[i]+.5f*(k/24.f-.15f),1.f,6.f);}}}}
  static int pat[8][2][8];mt19937 gen(seed+578654);for(int t=0;t<2;t++){auto p=n.pat[t][0],alt=pat[1][t];copy(p,p+8,pat[0][t]);copy(p,p+8,alt);do shuffle(alt,alt+8,gen);while(inner_product(p,p+8,alt,0)!=2);}
  for(int j=2;j<KT;j++)for(int t=0;t<2;t++){bool ok;do{copy(pat[0][t],pat[0][t]+8,pat[j][t]);shuffle(pat[j][t],pat[j][t]+8,gen);ok=1;for(int l=0;l<j;l++)ok&=!equal(pat[j][t],pat[j][t]+8,pat[l][t]);}while(!ok);}
  auto input=[&](int j){for(int t=0;t<2;t++)copy(pat[j][t],pat[j][t]+8,n.pat[t][0]);};
  static int nx[16][8];{mt19937 gn(seed+31337);for(int k=0;k<16;k++){bool ok;do{for(int q=0;q<8;q++)nx[k][q]=q<4;shuffle(nx[k],nx[k]+8,gn);ok=1;for(int l=0;l<k;l++)ok&=!equal(nx[k],nx[k]+8,nx[l]);}while(!ok);}}
  for(int rev:{0,1}){int y[8]={rev,seed%2};for(int j=2;j<KT;j++)y[j]=(seed*7+j*5+rev*(j%2))/2%2;static Z*zp;zp=new Z(n,*bp);Z&z=*zp;VF bu(M),bd(M);
   if(WD){mt19937 g(seed*2+rev+7070707);auto four=[&](int*p,int n,int on){for(int q=0;q<n;q++)p[q]=q<on;shuffle(p,p+n,g);};
    auto uniq=[&](int (*P)[8],int n){for(int k=0;k<n;k++){bool ok;do{four(P[k],8,4);ok=1;for(int l=0;l<k;l++)ok&=!equal(P[k],P[k]+8,P[l]);}while(!ok);}};uniq(PA,WA);uniq(PB,WB);auto bal=[&](int*p,int n){for(int i=0;i<n;i++)p[i]=i<n/2;shuffle(p,p+n,g);};bal(ga,WA);bal(gb,WB);
    for(int i=0;i<WA;i++)four(hA[i],4,2);for(int k=0;k<WB;k++)four(hB[k],4,2);int nn=WA*WB;bal(rl,nn);fill(held,held+512,false);
    // HO: 첫 자극마다 둘째 자극 HO개를 뺀다. 둘째 자극마다 뺀 수가 같고 답도 반반
    if(HO){bool ok;do{fill(held,held+512,false);int s=0,cb[16]={};for(int i=0;i<WA;i++){int c[16];for(int k=0;k<WB;k++)c[k]=k;shuffle(c,c+WB,g);for(int h=0;h<HO;h++)held[i*WB+c[h]]=true,s+=ga[i]^gb[c[h]],cb[c[h]]++;}ok=s*2==WA*HO;for(int k=0;k<WB;k++)ok&=cb[k]==WA*HO/WB;}while(!ok);}}
   if(SP==4){mt19937 g(seed*2+rev+8080808);vector<vector<int>> U;for(int k=0;k<3;k++)for(int v=0;v<8;v++){vector<int> p(8);do{for(int q=0;q<8;q++)p[q]=q<4;shuffle(p.begin(),p.end(),g);}while(count(U.begin(),U.end(),p));U.push_back(p);copy(p.begin(),p.end(),PS[k][v]);}
    mt19937 h(seed*3+type+9090);for(int k=0;k<3;k++)dur[k]=NS==2?3+h()%4:3+h()%2;dg.seed(seed*11+type*2+rev);tg.init(seed*13+type*2+rev);memset(nvv,0,sizeof nvv);for(auto&x:pu)for(double&y:x)y=1./max(1,TG);{mt19937 m(seed*19+rev+31);for(int i=0;i<8;i++)giv[i]=i/2;shuffle(giv,giv+8,m);}tr.seed(seed*17+type*2+rev);for(auto&r:dw)for(double&v:r)v=.5;
    if(WD==5){for(int A=0;A<4;A++){int p[4]={0,0,1,1};shuffle(p,p+4,g);copy(p,p+4,hA[A]);}int pp[3][4];for(auto&p:pp){iota(p,p+4,0);shuffle(p,p+4,g);}for(int k=0;k<4;k++)gb[4+k]=k<2,gb[8+k]=k<2;shuffle(gb+4,gb+8,g);shuffle(gb+8,gb+12,g);
      for(int b=0;b<64;b++)held[b]=(pp[0][b/16]+pp[1][b/4%4]+pp[2][b%4])%4==0;}}
   auto aim=[&](int b){if(SP==4){if(NS==3)now[0]=b/16,now[1]=b/4%4,now[2]=b%4;else now[0]=b/WB,now[1]=b%WB;doors();if(WD==5){for(int q=0;q<8;q++)z.wv[q]=(q<4?hA[b/16][q]:q<6?(q&1)^gb[4+b/4%4]:(q&1)^gb[8+b%4])?1:-1;return 0;}}if(WD){int A=b/WB,B=b%WB,z0=WD==4?rl[b]:ga[A]^gb[B];copy(PA[A],PA[A]+8,n.pat[1][0]);copy(PB[B],PB[B]+8,n.pat[0][0]);
     for(int q=0;q<8;q++)z.wv[q]=(WD==3?(q<4?hA[A][q]:hB[B][q-4]):WD==6?(q<4?(q&1)^z0:hA[A][q-4]):WD==2?nx[2*B+z0][q]:nx[z0][q])?1:-1;return 0;}int j=b/4,r=b%4,tg=y[j]^(r/2)^(r%2);input(j);for(int q=0;q<8;q++)z.wv[q]=nx[2*j+tg][q]?1:-1;return r;};
   double ln=0,near=0;auto mask=[&](){unsigned m=0;ln=near=0;for(int b=0;b<4*KT;b++){int r=aim(b);z.feel(r);ln+=z.lines/8./(4*KT);m|=unsigned(z.lines==8)<<b;bool*pr=z.pl;int best=-1,bv=-1,tie=0;for(int k=0;k<2*KT;k++){int c=0;for(int q=0;q<8;q++){c+=pr[q]==nx[k][q];}if(c>bv)bv=c,best=k,tie=1;else if(c==bv)tie++;}int j=b/4;near+=(best==2*j+(y[j]^(r/2)^(r%2)))/(double)tie/(4*KT);}return m;};
   auto oldmask=[&](){unsigned m=0;for(int j=0;j<KT;j++){input(j);for(int r=0;r<4;r++)m|=unsigned(z.run(r)==(y[j]^(r/2)^(r%2)))<<(4*j+r);}return m;};
   mt19937 ord[8],prop[8],mix(seed+13000000);for(int j=0;j<KT;j++)ord[j].seed(seed+100000*j+2222),prop[j].seed(seed+100000*j+6666);
   long W=0,err=0,cure=0,gain=0,loss=0,empty=0,dead=0,rej=0;int seen=0;unsigned cur=mask();bool done=false;
   vector<pair<int,int>> pend;int preErr=-1;vector<float> prov(M);vector<int> pdir(M);long nb=0,kept=0;
   for(int lim:{0,128,1024,4096,16384}){if(lim>CAP)break;
    // MD 4: 한 연결을 임시로 고치고, 겪을 때마다 그 연결이 없을 때와 있을 때를 견준다. 해가 이득을 넘으면 바로 되돌리고, TL번을 버티면 남긴다
    // MD 5: 회로를 NB개 이웃으로 나누고 이웃마다 하나씩 함께 시험한다. 겪을 때마다 저마다 켜짐과 꺼짐을 뽑고, 두 번째 느낄 때는 반대로 한다
    if(MD==5){struct Pv{int q=-1,o=0,cut=0;double sc=0;int n=0,on=0,el=0,ne=0;};static vector<Pv> pv;static long nEl,nPr,nTwo,nOne,nT,nX;static double sT;if(lim==0)nT=nX=sT=0;if(lim==0)pv.assign(NB,{}),nEl=nPr=nTwo=nOne=0;int nxt=-1;
     while(!done&&seen<lim*KT){int b=nxt;if(b<0)do b=mix()%(WD?WA*WB:4*KT);while(WD&&held[b]);nxt=-1;TRN=1;int r=aim(b);TRN=0;if(TG){static long age;if(!seen)age=0;double a=NZ*exp(-age++/NT);normal_distribution<double> G(0,1);for(auto&x:nz)for(double&y:x)y=a*G(tr);}const int FULL=GR?64:8;for(auto&p:pv)if(p.q>=0)p.on=mix()/4294967296.<PO;
      auto put=[&](bool flip,int d){for(auto&p:pv)if(p.q>=0&&(p.on^flip))z.bump(p.q,d*p.o);};
      put(0,1);seen++;double r1=z.feel(r);if(TG)memcpy(ts.c,tg.c,sizeof tg.c),copy(tg.Rt,tg.Rt+8,ts.Rt),ts.k1=tg.k1,ts.k2=tg.k2,ts.s1=tg.s1,ts.s2=tg.s2;bool bad=z.lines<8&&!NOIN;static VF qu,qd;if(QP>0){if(seen<=1)qu.assign(M,0),qd.assign(M,0);z.sig(1,2,z.up,z.dn);float a=QR;for(int q=0;q<M;q++)qu[q]+=a*(z.up[q]-qu[q]),qd[q]+=a*(z.dn[q]-qd[q]);}vector<double> D0=z.da;double R0[8];copy(z.R,z.R+8,R0);
      // 제 세포의 켜짐이 달라지는가: 켜져 있으면 뺐을 때, 꺼져 있으면 넣었을 때 (세포와 그 연결만 봄)
      bool any=false;for(auto&p:pv)if(p.q>=0){int i=p.q/8;auto e=n.e[i][p.q%8];int dv=n.sign[e.j]*p.o*(p.on?-1:1);p.el=0;for(int t=0;t<END&&!p.el;t++){if(z.forced(t,i)||!z.s.x[t+3-e.d][e.j]||t+3-e.d<3)continue;int V=z.s.v[t+3][i];p.el=(V+dv>=z.te[t+3][i])!=z.s.x[t+3][i];}nPr++;nEl+=p.el;if(SY&&!p.on)p.el=0;any|=p.el;if(!LE)p.el=!SY||p.on,any=true;}
      vector<Pv> nw;bool got=false;if(bad){err++;bool fr=false;for(auto&p:pv)fr|=p.q<0;if(fr){z.sig(1,1,z.up,z.dn);static vector<double> tot;tot.assign(NB,0);static vector<pair<double,pair<int,int>>> cd;cd.clear();
        for(int q:z.valid){int g=q/8*NB/N;if(pv[g].q>=0)continue;float U=z.up[q],D=z.dn[q];if(RND==1){bool a=mix()&1;U=a;D=!a;}int m=z.mag(q);if(m>=HI)U=0;if(m<=LO)D=0;int o=U>=D?1:-1;float H=max(U,D);if(H>0){tot[g]+=H;cd.push_back({H,{q,o}});}}
        {double S=0;for(double v:tot)S+=v;sT+=S;nT++;}static vector<double> t2;t2=tot;if(QP>0){fill(t2.begin(),t2.end(),0);if(QC==1){cd.clear();for(int q:z.valid){int m=z.mag(q);if(pv[q/8*NB/N].q>=0)continue;for(int o:{1,-1})if(o>0?m<HI:m>LO)cd.push_back({1,{q,o}});}}
        for(auto&c:cd){int q=c.second.first;if(QC==2){int m=z.mag(q);c.second.second=-c.second.second;if(c.second.second>0?m>=HI:m<=LO){c.first=0;continue;}}double w=32*(c.second.second>0?qu[q]:qd[q]);if(QC==1&&w<=1e-6){c.first=0;continue;}c.first=pow(c.first/(w+QE),QP);t2[q/8*NB/N]+=c.first;}}
        nw=pv;vector<double> x(NB);for(int g=0;g<NB;g++)x[g]=(PG>0&&mix()/4294967296.>PG*tot[g])?1e18:prop[WD?0:b/4]()/4294967296.*t2[g];
        for(auto&c:cd){int g=c.second.first/8*NB/N;if(nw[g].q>=0||c.first<=0)continue;x[g]-=c.first;if(x[g]<=0){nw[g]=Pv();nw[g].q=c.second.first;nw[g].o=c.second.second;got=true;if(RND==2)for(int k=0;k<200;k++){int q=(g*N/NB+mix()%(N/NB))*8+mix()%8,o=mix()&1?1:-1,m=z.mag(q);if(!z.ok[q/8]||(o>0?m>=HI:m<=LO))continue;nw[g].q=q;nw[g].o=o;break;}}}}}
      if(SH>0&&!NOIN){if(!got)nw=pv;for(int g=0;g<NB;g++)if(nw[g].q<0&&mix()/4294967296.<SH)for(int k=0;k<200;k++){int q=(g*N/NB+mix()%(N/NB))*8+mix()%8;if(!z.ok[q/8]||z.mag(q)<=LO)continue;nw[g]=Pv();nw[g].q=q;nw[g].o=-1;nw[g].cut=1;got=true;break;}}
      put(0,-1);if(any){nTwo++;if(!SY)put(1,1);seen++;double r2=z.feel(r);if(!SY)put(1,-1);double d=r1-r2;if(GR==2)d=(d>0)-(d<0);for(auto&p:pv)if(p.q>=0&&p.el)p.sc+=p.on?d:-d;}else nOne++;
      if(TG){double T[8],E0=0;for(int q=0;q<8;q++)T[q]=z.wv[q]>0,E0+=(T[q]-ts.Rt[q])*(T[q]-ts.Rt[q]);tg.s1=ts.s1;tg.s2=ts.s2;memcpy(tg.c,ts.c,sizeof tg.c);
       bool w=tr()&1;int s=w?ts.s2:ts.s1,k=w?ts.k2:ts.k1,k3=(k+1+tr()%(TG-1))%TG,to=k;double Rq[8],E1=0;tg.pred(w?ts.k1:k3,w?k3:ts.k2,Rq);if(TC){E0=0;for(int q=0;q<8;q++)Rq[q]+=R0[q]-ts.Rt[q],E0+=(T[q]-R0[q])*(T[q]-R0[q]);}for(int q=0;q<8;q++)E1+=(T[q]-Rq[q])*(T[q]-Rq[q]);
       if(TM==3?(tr()%1000<100):E1<E0-TB)to=k3;
       int fa[3];tg.feat(w?ts.k1:k3,w?k3:ts.k2,fa);bool go=1;if(TR){if(!nvv[fa[2]])to=k,go=0;else go=to!=k||E0<E1-TB;}for(int s2:{ts.s1,ts.s2})for(int j=0;j<TG;j++)pu[s2][j]+=.02*((j==(s2==ts.s1?ts.k1:ts.k2))-pu[s2][j]);
       if(TM<4&&go)for(int j=0;j<TG;j++){double d=0;for(int i=0;i<96;i++)d+=ts.c[s][i]*tg.g[s][j][i];double u=GE*((j==to)-d);for(int i=0;i<96;i++)tg.g[s][j][i]+=u*ts.c[s][i];}
       int f[3];tg.feat(ts.k1,ts.k2,f);nvv[f[2]]++;for(int j:f)for(int q=0;q<8;q++)tg.v[j][q]+=TL_*(T[q]-ts.Rt[q]);}
     if(RD){z.learnRead(D0.data(),R0);if(RK>0)for(double&v:z.rv)v*=1-RK;}
      for(auto&p:pv)if(p.q>=0){p.n++;p.ne+=p.el;}
      if(got){if(bad)nxt=b;for(int g=0;g<NB;g++)if(pv[g].q<0)pv[g]=nw[g];}
      for(auto&p:pv)if(p.q>=0){if(p.sc<-(RD?RBF:RB)-(p.cut?SB:0)){rej++;p.q=-1;}else if(TE&&p.ne<TE&&p.n>=AGE){rej++;p.q=-1;}else if(TE?p.ne>=TE:p.n>=TL){if(p.sc>=(RD?AMF:AM)-(p.cut?SB:0)){z.bump(p.q,p.o);W++;if((W&1)==0&&!RD&&pc(mask())==4*KT)done=true;}else rej++;p.q=-1;}}}
     if(DIAG==2)printf("E,%d,%d,%.4f,%.4f,%ld,합 %.3f,동시 %.2f\n",seed,lim,nEl/(nPr+1e-9),nTwo/(nTwo+nOne+1e-9),rej,sT/max(1L,nT),nPr/(nTwo+nOne+1e-9));}
    else if(MD==4){while(!done&&seen<lim*KT){int b=mix()%(4*KT);auto feel=[&](int b){input(b/4);int r=b%4;seen++;return z.run(r)==(y[b/4]^(r/2)^(r%2));};
      if(feel(b))continue;err++;int j=b/4,r=b%4,tg=y[j]^(r/2)^(r%2);z.sig(tg?1:-1,1,z.up,z.dn);double tot=0;vector<pair<double,pair<int,int>>> cd;
      for(int q:z.valid){float U=z.up[q],D=z.dn[q];if(RND){bool a=mix()&1;U=a;D=!a;}int m=z.mag(q);if(m>=HI)U=0;if(m<=LO)D=0;int o=U>=D?1:-1;float H=max(U,D);if(H>0){tot+=H;cd.push_back({H,{q,o}});}}
      double x=prop[j]()/4294967296.*tot;pair<int,int> e{-1,0};for(auto&c:cd){x-=c.first;if(x<=0){e=c.second;break;}}if(e.first<0)continue;
      int sc=0,h=0;z.bump(e.first,e.second);sc+=feel(b);z.bump(e.first,-e.second);if(EQ==0&&!sc){rej++;continue;}
      for(;h<TL&&sc>=0;h++){int c=mix()%(4*KT);bool off=feel(c);z.bump(e.first,e.second);bool on=feel(c);z.bump(e.first,-e.second);sc+=on-off;}
      if(sc<0){rej++;continue;}z.bump(e.first,e.second);W++;if((W&1)==0&&pc(mask())==4*KT)done=true;}}
    else if(MD==3){static double base;if(lim==0)base=-1;while(!done&&seen<lim){double e=0;int pick=-1,ne=0;for(int h=0;h<TL;h++){int b=mix()%(4*KT);input(b/4);int r=b%4,tg=y[b/4]^(r/2)^(r%2);if(z.run(r)!=tg){e++;ne++;if(mix()%ne==0)pick=b;}}
      e/=TL;err+=ne;seen+=max(1,TL/KT);if(pend.size()){if(e>base){for(auto&q:pend)z.bump(q.first,-q.second);rej+=pend.size();pend.clear();continue;}W+=pend.size();pend.clear();base=(1-BA)*base+BA*e;if((W&3)==0&&pc(mask())==4*KT){done=true;break;}}
      else base=base<0?e:(1-BA)*base+BA*e;
      if(pick<0)continue;int j=pick/4,r=pick%4;input(j);int tg=y[j]^(r/2)^(r%2);z.run(r);z.sig(tg?1:-1,1,z.up,z.dn);double tot=0;vector<pair<double,pair<int,int>>> cd;
      for(int q:z.valid){float U=z.up[q],D=z.dn[q];int m=z.mag(q);if(m>=HI)U=0;if(m<=LO)D=0;int o=U>=D?1:-1;float H=max(U,D);if(H>0){tot+=H;cd.push_back({H,{q,o}});}}
      double x=prop[j]()/4294967296.*tot;for(auto&c:cd){x-=c.first;if(x<=0){pend.push_back(c.second);break;}}for(auto&p:pend)z.bump(p.first,p.second);}}
    else if(MD==2){while(!done&&seen<lim){int row[8][4],ix[8]={},sq[32];for(int j=0;j<KT;j++){iota(row[j],row[j]+4,0);shuffle(row[j],row[j]+4,ord[j]);fill(sq+4*j,sq+4*j+4,j);}shuffle(sq,sq+4*KT,mix);
      int e=0;VF ku,kd;int pick=-1;for(int h=0;h<4*KT;h++){int j=sq[h],r=row[j][ix[j]++];input(j);int tg=y[j]^(r/2)^(r%2);if(z.run(r)!=tg){e++;err++;if(mix()%e==0)pick=4*j+r;}}
      seen+=4;if(pend.size()){nb++;if(e>preErr||(!EQ&&e==preErr)){for(auto&q:pend)z.bump(q.first,-q.second);rej+=pend.size();pend.clear();continue;}W+=pend.size();kept++;pend.clear();}
      preErr=e;if(!e){done=true;break;}
      int j=pick/4,r=pick%4;input(j);int tg=y[j]^(r/2)^(r%2);z.run(r);z.sig(tg?1:-1,1,z.up,z.dn);double tot=0;
      vector<pair<double,pair<int,int>>> cd;for(int q:z.valid){float U=z.up[q],D=z.dn[q];if(RND){bool a=mix()&1;U=a;D=!a;}int m=z.mag(q);if(m>=HI)U=0;if(m<=LO)D=0;int o=U>=D?1:-1;float H=max(U,D);if(H>0){tot+=H;cd.push_back({H,{q,o}});}}
      if(ROWS>0){for(int t=0;t<ROWS&&tot>0;t++){double x=prop[j]()/4294967296.*tot;for(auto&c:cd){x-=c.first;if(x<=0){bool dup=false;for(auto&p:pend)dup|=p.first==c.second.first;if(!dup)pend.push_back(c.second);break;}}}}
      else for(auto&c:cd)if(prop[j]()/4294967296.<-expm1(-RT*c.first))pend.push_back(c.second);
      for(auto&p:pend)z.bump(p.first,p.second);}}
    else while(!done&&seen<lim){int row[8][4],ix[8]={},sq[32];for(int j=0;j<KT;j++){iota(row[j],row[j]+4,0);shuffle(row[j],row[j]+4,ord[j]);fill(sq+4*j,sq+4*j+4,j);}shuffle(sq,sq+4*KT,mix);done=true;
     for(int h=0;h<4*KT;h++){int j=sq[h],r=row[j][ix[j]++];input(j);int tg=y[j]^(r/2)^(r%2),w=tg?1:-1;bool good=z.run(r)==tg;
      if(good){if(MD==1)for(float&x:prov)x*=1-PV;if(KEEP){z.sig(w,0,z.up,z.dn);keep(z.ku.data(),z.up.data());keep(z.kd.data(),z.dn.data());}continue;}
      done=false;err++;z.sig(w,DIR?1:2,z.up,z.dn);if(NET==2)z.sig(w,0,bu,bd);
      vector<pair<int,int>> ed;double tot=0;
      for(int q:z.valid){float u=z.up[q],d=z.dn[q];if(!u&&!d)continue;float U=u,D=d;if(NET){U=u-d;D=d-u;}if(NET==2){U-=bu[q];D-=bd[q];}
       int m=z.mag(q);if(m>=HI)U=0;if(m<=LO)D=0;int o=U>=D?1:-1;if(MD==1&&prov[q]>.05f){float b=pdir[q]>0?d:u;if(b>0&&double(prop[j]())/4294967296.<-expm1(-RV*b*prov[q])){ed.push_back({q,-pdir[q]});prov[q]=0;continue;}}float H=max(U,D);if(H<=0)continue;tot+=H;
       double R=RT;if(HL>0)R/=1+z.al[q]/HL;if(HC>0)R/=1+z.ac[q/8]/HC;if(HG>0)R/=1+z.ag/HG;double xx=R*H,p=xx<.05?xx*(1-xx*(.5-xx*(1/6.-xx/24.))):-expm1(-xx);if(double(prop[j]())/4294967296.<p){if(KEEP){float&k=o>0?z.ku[q]:z.kd[q];if(k>0&&double(prop[j]())/4294967296.<k){k*=.5;rej++;continue;}}ed.push_back({q,o});}}
      empty+=ed.empty();dead+=tot<=0;if(ed.empty())continue;for(auto&e:ed)z.bump(e.first,e.second),z.al[e.first]++,z.ac[e.first/8]++,z.ag+=1./z.valid.size(),pdir[e.first]=e.second,prov[e.first]=MD==1?1:0;unsigned nw=(FAST&&!ORC)?cur:mask();
      if(ORC&&(cur&~nw)){for(auto&e:ed)z.bump(e.first,-e.second);rej+=ed.size();continue;}
      W+=ed.size();unsigned b=1u<<(4*j+r);cure+=!!(nw&b);gain+=pc(nw&~cur&~b);loss+=pc(cur&~nw);cur=nw;}
     seen+=4;}
        if(DIAG==3&&RD){ // 멈춰 놓고 재기. 읽는 연결은 그대로 두고 수정 하나를 넣어 32가지 경험의 놀람을 모두 다시 잰다
     mt19937 pg(seed*7+lim+rev*3+type);double E0[32];static double R0[32][8];int L0[32],whole0=0;for(int b=0;b<4*KT;b++){int r=aim(b);E0[b]=-z.feel(r);copy(z.R,z.R+8,R0[b]);L0[b]=z.lines;whole0+=z.lines==8;}
     double sep[8];for(int j=0;j<KT;j++){double a=0,d2=0;for(int q=0;q<8;q++){double m[2]={};for(int r=0;r<4;r++)m[y[j]^(r/2)^(r%2)]+=R0[4*j+r][q]/2;int ds=nx[2*j+1][q]-nx[2*j][q];a+=(m[1]-m[0])*ds;d2+=ds*ds;}sep[j]=a/d2;}
     static VF su,sd,wu,wd;su.assign(M,0);sd.assign(M,0);wu.assign(M,0);wd.assign(M,0);for(int b=0;b<4*KT;b++){int r=aim(b);z.feel(r);z.sig(1,3,z.up,z.dn);for(int q=0;q<M;q++)su[q]+=z.up[q],sd[q]+=z.dn[q];z.sig(1,2,z.up,z.dn);for(int q=0;q<M;q++)wu[q]+=z.up[q],wd[q]+=z.dn[q];}
     vector<vector<pair<double,pair<int,int>>>> alt(3);double at[3]={};auto add=[&](int k,double h,int q,int o){if(h>0){int m=z.mag(q);if(o>0?m>=HI:m<=LO)return;alt[k].push_back({h,{q,o}});at[k]+=h;}};
     for(int q:z.valid){double S=su[q]-sd[q];int o=S>0?1:-1;double w=o>0?wu[q]:wd[q];add(0,fabs(S),q,o);double ra=fabs(S)/(w+.1);add(1,ra*ra*ra*ra,q,o);}
     for(int b=0;b<4*KT;b++){if(L0[b]==8)continue;int r=aim(b);z.feel(r);z.sig(1,1,z.up,z.dn);vector<pair<double,pair<int,int>>> cd;double tot=0;vector<double> tg(NB);
      for(int q:z.valid){float U=z.up[q],D=z.dn[q];int m=z.mag(q);if(m>=HI)U=0;if(m<=LO)D=0;int o=U>=D?1:-1;float H=max(U,D);if(H>0){tot+=H;tg[q/8*NB/N]+=H;cd.push_back({H,{q,o}});}}if(!tot)continue;
      for(int k=0;k<PN;k++){double x=pg()/4294967296.*tot;pair<int,int> c{-1,0};for(auto&e:cd){x-=e.first;if(x<=0){c=e.second;break;}}if(c.first<0)continue;
       alt[2].clear();at[2]=0;for(auto&e:cd){int q2=e.second.first,o2=e.second.second;double w=o2>0?wu[q2]:wd[q2],ra=e.first/(w+.1);add(2,ra*ra*ra*ra,q2,o2);}
       for(int pol=0;pol<7;pol++){int q=c.first,o=c.second;if(pol==1)o=-o;if(pol>=4){int k2=pol-4;if(alt[k2].empty())continue;double x2=pg()/4294967296.*at[k2];for(auto&e:alt[k2]){x2-=e.first;if(x2<=0){q=e.second.first;o=e.second.second;break;}}}else if(pol>=2){for(int t=0;t<500;t++){int g=q/8*NB/N;int c2=pol==2?(g*N/NB+pg()%(N/NB))*8+pg()%8:z.valid[pg()%z.valid.size()];int o2=pg()&1?1:-1,m=z.mag(c2);if(!z.ok[c2/8]||(o2>0?m>=HI:m<=LO))continue;q=c2;o=o2;break;}}
        int m=z.mag(q);if(o>0?m>=HI:m<=LO){continue;}z.bump(q,o);double own=0,oth=0;int w=0,ch=0;for(int e=0;e<4*KT;e++){int rr=aim(e);double E=-z.feel(rr);if(e==b)own=E-E0[e];else oth+=E-E0[e];w+=z.lines==8;ch+=fabs(E-E0[e])>1e-9;}z.bump(q,-o);
        printf("Q,%d,%d,%d,%d,%d,%d,%.3f,%.4f,%.4f,%d,%d\n",seed,type,rev,lim,b,pol,sep[b/4],own,oth,w-whole0,ch);}}}
    }
if(WD&&DIAG==9){for(int b=0;b<WA*WB;b++){int r=aim(b);z.feel(r);printf("V,%d,%d,%d,%d,%d,%d,%d,",seed,type,rev,lim,b,(int)held[b],SP==4?oid[0]*100+oid[1]*10+(NS==3?oid[2]:9):ga[b/WB]*2+gb[b%WB]);for(int i=0;i<N;i++){int c=0;for(int t=END-8;t<END;t++)c+=z.s.x[t+3][i];putchar(48+c);}putchar(44);for(int q=0;q<8;q++)putchar(z.wv[q]>0?49:48);putchar(44);for(int i=0;i<N;i++)putchar(48+(int)count(rd.begin(),rd.end(),i));putchar(44);for(int t:{1,0})for(int q=0;q<8;q++)putchar(48+n.pat[t][0][q]);puts("");}}
if(TG)for(auto&x:nz)for(double&y:x)y=0;
if(TG){int kA[8],kB[4];for(int b=0;b<32;b++){int r=aim(b);z.feel(r);kA[b/4]=tg.k1;kB[b%4]=tg.k2;}int same=0,ok=0;for(int a=0;a<8;a++)for(int b=0;b<a;b++)if(kA[a]==kA[b])same++,ok+=ga[a]==ga[b];set<int> S(kA,kA+8);int dif=0;for(int a=0;a<8;a++)for(int b=0;b<a;b++)dif+=kA[a]!=kA[b]&&ga[a]!=ga[b];printf("T,%d,%d,%d,%d,%d,%d,%d,%d\n",seed,type,rev,lim,(int)S.size(),same,ok,dif);}
if(WD){int tw=0,hw=0,nt=0,nh=0;double ts=0,hs=0,tl=0,hl=0;for(int b=0;b<WA*WB;b++){int r=aim(b);z.feel(r);int d=0,s2=0;double e[2]={};for(int q=0;q<8;q++)for(int s=0;s<2;s++){int v=WD==2?nx[2*(b%WB)+s][q]:nx[s][q];e[s]+=(v-z.R[q])*(v-z.R[q]);}
      int z0=WD==4?rl[b]:ga[b/WB]^gb[b%WB];double sc=e[z0]<e[!z0]?1:e[z0]==e[!z0]?.5:0;bool w=z.lines==8;if(held[b])nh++,hw+=w,hs+=sc,hl+=z.lines/8.;else nt++,tw+=w,ts+=sc,tl+=z.lines/8.;}
     printf("U,%d,%d,%d,%d,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%ld,%d\n",seed,type,rev,lim,tw/(nt+1e-9),ts/(nt+1e-9),tl/(nt+1e-9),hw/(nh+1e-9),hs/(nh+1e-9),hl/(nh+1e-9),W,[&]{int s=0;for(int v:z.valid)s+=z.mag(v);return s;}());continue;}
cur=mask();printf("P,%d,%d,%d,%d,%.4f,%.4f\n",seed,type,rev,lim,ln,near);done=done||pc(mask())==4*KT;printf("L,%d,%d,%d,%d,%d,%d,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%d\n",seed,type,rev,lim,pc(cur),4*KT,W,err,cure,gain,loss,empty,dead,rej,(int)z.valid.size());
    // 거리별: 신호가 고른 한 선이 답을 필요한 쪽으로 옮기는가
    if(DIAG){map<int,set<vector<char>>> pt;map<int,array<double,2>> rt;for(int j=0;j<KT;j++){input(j);for(int r=0;r<4;r++){z.run(r);map<int,vector<char>> v;for(int i=0;i<N;i++)if(n.in[i]<0&&z.dout[i]<=9)for(int t=4;t<END;t++){int x=z.s.x[t+3][i];v[z.dout[i]].push_back(x);rt[z.dout[i]][0]+=x;rt[z.dout[i]][1]++;}for(auto&e:v)pt[e.first].insert(e.second);}}
     for(auto&e:pt)printf("S,%d,%d,%d,%d,%d,%d,%.4f\n",seed,type,rev,lim,e.first,(int)e.second.size(),rt[e.first][0]/rt[e.first][1]);}
    if(DIAG)for(int rr=0;rr<4*KT;rr++){int j=rr/4,r=rr%4;input(j);int tg=y[j]^(r/2)^(r%2),w=tg?1:-1;if(z.run(r)==tg)continue;int s0=z.score();z.sig(w,DIR?1:2,z.up,z.dn);mt19937 dg(seed+lim*8+rr);
      map<int,vector<pair<int,int>>> C;map<int,vector<double>>P;for(int q:z.valid){float U=z.up[q],D=z.dn[q];int m=z.mag(q);if(m>=HI)U=0;if(m<=LO)D=0;float H=max(U,D);if(H>0){int d=min(z.dout[q/8],9);C[d].push_back({q,U>=D?1:-1});P[d].push_back(H);}}
      for(auto&kv:C){auto&p=P[kv.first];discrete_distribution<int>D(p.begin(),p.end());int k[4]={};for(int h=0;h<20;h++){auto e=kv.second[D(dg)];z.bump(e.first,e.second);int g=z.run(r),ds=(z.score()-s0)*w;k[ds>0?0:ds<0?1:2]++;k[3]+=g==tg;z.bump(e.first,-e.second);}
       printf("H,%d,%d,%d,%d,%d,%d,%.4f,%d,%d,%d,%d,%d\n",seed,type,rev,lim,rr,kv.first,accumulate(p.begin(),p.end(),0.),(int)p.size(),k[0],k[1],k[2],k[3]);}}
   }
   delete zp;}
  delete bp;delete np;}}

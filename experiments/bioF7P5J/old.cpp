// P5H run.cpp에 시간 문턱(TT), 값x시간(XT), 경주(RC 장기, XR·RD 무리), 버팀(HT)과 진단(FL CP MX)을 더했다
// P5G run.cpp의 장기 회로에 단기기억 무리(namespace st)를 더했다. 굳기(RU)와 버팀(PV)은 쓰지 않는다(0)

#include <bits/stdc++.h>
using namespace std;
char RT[80];const int N=512,K=24,TM=80,SN=32,U=1;double INC=1,DEC=exp(-1/16.),rt;int D=4,HID=1,LV=3;
int GATE=1,HL=0,PV=0;const double PB=3,PD=.5;int RU=0,US=0;double TAU=1024;int EN=0,FL=0,CP=99,MX=0,PL=1,RC=0,WI=1,TL=1,VR=0;int PE=0,s0[80];double CH=.5;int FX=0;int VL=0,sg[TM],st0[TM],SE=0;int sen[N],sgn[N];typedef array<char,SN> It;vector<It> P;
struct G{int src[N][K],del[N][K],w[N][K];float th[N];int x[TM][N],pr[TM][N],v[TM][N];float te[TM][N];mt19937 g;long W=0;int in(int p,int j){for(int u=0;u<WI&&p-u>=3;u++)if(x[p-u][j])return 1;return 0;}float f[N*K];char ch[N*K];int us[N*K];
 // 시간 한 칸. 바뀐 적 있는 연결만 굳는다. RU 1 시간, +4 바깥 자극으로 켜진 세포는 멈춤, +8 맞는 예상에 US번 이상 쓰인 연결만 (+2 고친 세포는 멈춤, 개발에서만)
 void age(const bool*busy){for(int i=0;i<N;i++)if(sen[i]>=0){if(busy&&busy[i])continue;for(int k=0;k<K;k++){int q=i*K+k;if(ch[q]&&(!(RU&8)||us[q]>=US))f[q]+=(1-f[q])/TAU;}}}

 void run(const vector<It>&S,int clampT,int end){memset(x,0,sizeof(int)*3*N);static float z[N],h[N];memset(z,0,sizeof z);memset(h,0,sizeof h);
  for(int t=0;t<end;t++){float cut=1e9;if(RC){int a[SN],n=0;for(int i=0;i<N;i++)if(sen[i]>=0){int y=0;for(int k=0;k<K;k++)y+=w[i][k]*in(t+3-del[i][k],src[i][k]);a[n++]=y;}nth_element(a,a+RC-1,a+n,greater<>());cut=max(1,a[RC-1]);}for(int i=0;i<N;i++){int y=0;for(int k=0;k<K;k++)y+=w[i][k]*in(t+3-del[i][k],src[i][k]);v[t+3][i]=y;te[t+3][i]=RC&&sen[i]>=0?cut:th[i]+z[i]-(PV&&x[t+2][i]?h[i]:0);int p=y>=te[t+3][i];pr[t+3][i]=p;int o=sen[i]>=0&&t<clampT?S[SE?sg[t]:t/D][sen[i]]:p;if(HL&&sen[i]>=0&&t>=clampT&&(t-clampT)%HL)o=x[t+2][i];x[t+3][i]=o;h[i]=o!=x[t+2][i]?PB:h[i]*PD;if(sen[i]<0)z[i]=z[i]*DEC+INC*o;}}}
 int learn1(const vector<It>&S){int end=S.size()*D;if(PE){end=PE;SE=1;}else if(VL){end=0;for(int q=0;q<(int)S.size();q++){int d=2+g()%4;for(int u=0;u<d;u++)sg[end]=q,st0[end++]=u==0;}SE=1;}EN=end;run(S,end,end);SE=0;static float back[TM][N],up[N*K],dn[N*K];memset(back,0,sizeof back);memset(up,0,sizeof up);memset(dn,0,sizeof dn);auto mg=[](float a,float b){return a+(1.f-a)*b;};int err=0;
  for(int t=end-1;t>=0;t--)for(int i=0;i<N;i++){float a=back[t+3][i];bool s=sen[i]>=0;if(s){if((PE?s0[t]:VL?sg[t]==0:t<D)||(GATE==1&&(VL||PE?!st0[t]:t%D))||(GATE==2&&!RT[t])||pr[t+3][i]==x[t+3][i])continue;a=1;err++;}if(a<1e-4)continue;
   float V=v[t+3][i],T_=te[t+3][i];int y=pr[t+3][i];float mr=max(0.f,y?V-T_:T_-V-1),soft=a/((1+mr)*(1+mr));
   for(int k=0;k<K;k++){int j=src[i][k],p=t+3-del[i][k],b=in(p,j),ww=w[i][k];
    if(HID&&p>=3&&sen[j]<0){bool hit=(V+(1-2*b)*ww*sgn[j]*sgn[j]>=T_)!=y;back[p][j]=mg(back[p][j],hit?a:soft*.25f*(ww!=0));}
    if(!b||(!HID&&!s))continue;int dv=y?-1:1,m=abs(ww)+dv*sgn[j];if(m<0||m>LV)continue;float u=(V+dv>=T_)!=y?a:soft*.25f;auto&Q=dv*sgn[j]>0?up:dn;Q[i*K+k]=mg(Q[i*K+k],u);}}
  static bool bz[N];memset(bz,0,sizeof bz);
  if(RU&4)for(int t=0;t<end;t++)for(int i=0;i<N;i++)if(sen[i]>=0&&x[t+3][i])bz[i]=true;
  if(RU)for(int t=0;t<end;t++)for(int i=0;i<N;i++)if(sen[i]>=0){if((PE?s0[t]:VL?sg[t]==0:t<D)||(GATE==1&&(VL||PE?!st0[t]:t%D))||pr[t+3][i]!=x[t+3][i])continue;for(int k=0;k<K;k++)if(x[t+3-del[i][k]][src[i][k]]&&w[i][k]&&(w[i][k]>0)==(pr[t+3][i]==1))us[i*K+k]++;}
  for(int q=0;q<N*K;q++){float h=max(up[q],dn[q]);if(h>0&&double(g())/4294967296.<-expm1(-rt*h)*(1-f[q])){int i=q/K,k=q%K;if(RU&2)bz[i]=true;f[q]=0;ch[q]=1;us[q]=0;w[i][k]=sgn[src[i][k]]*(abs(w[i][k])+(up[q]>=dn[q]?1:-1));W++;}}if(RU)age(bz);return err;}
};
namespace st{
int M=128,KA=8;double ETA=.3,DEC=.02,GE=1,ED=.05,FZ=2,FD=.9,NO=1,TH=1.2,GF=0,GD=.95,gz=0;int LK=1,TT=1,HT=1,RD=1,ra=0;double XT=0,XR=0;
struct ST{int M;vector<vector<int>> in;vector<vector<float>> w,v;vector<int> ag;vector<float> e,z,ct;vector<char> x;mt19937 g;
 void init(int m,int seed){M=m;g.seed(seed);in.assign(M,{});for(auto&a:in){vector<int>o(SN);iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),g);a.assign(o.begin(),o.begin()+8);}w.assign(M,vector<float>(M));v.assign(SN,vector<float>(M));e.assign(M,0);z.assign(M,0);x.assign(M,0);ct.assign(M,0);ag.assign(M,0);}
 double U(){return g()/4294967296.;}
 void rest(){gz=0;ra=0;fill(z.begin(),z.end(),0);fill(x.begin(),x.end(),0);fill(ct.begin(),ct.end(),0);}
 // ext가 있으면 바깥이 켜는 틱
 void tick(const It*ext,bool learn){vector<pair<float,int>> s(M);for(int i=0;i<M;i++){float d=GE*e[i]-z[i]-gz+NO*U();for(int j=0;j<M;j++)if(x[j])d+=w[i][j];if(ext)for(int c:in[i])d+=5*(*ext)[c];s[i]={d,i};}
  // 공통 억제: 가장 세게 받은 KA개까지, 문턱을 넘은 것만
  vector<float> raw(M);for(auto&p:s)raw[p.second]=p.first;nth_element(s.begin(),s.begin()+KA,s.end(),greater<>());float cut=1e9;for(int q=0;q<KA;q++)cut=min(cut,s[q].first);cut=max(cut,(float)TH);vector<char>y(M,0);for(int q=0;q<KA;q++)if(s[q].first>TH)y[s[q].second]=1;
  // 판 단위 경주: 이긴 무리가 RD틱을 채울 때까지 다음 경주가 열리지 않는다
  if(RD>1){bool any=false;for(char b:x)any|=b;if(!ext&&any&&ra<RD){y=x;ra++;}else ra=1;}
  if(HT>1&&!ext){int h=0;vector<char>hd(M,0);for(int i=0;i<M;i++)if(x[i]&&ag[i]<HT)hd[i]=1,h++;if(h){fill(y.begin(),y.end(),0);vector<pair<float,int>>q;for(int i=0;i<M;i++){if(hd[i])y[i]=1;else if(raw[i]>TH)q.push_back({raw[i],i});}sort(q.begin(),q.end(),greater<>());for(int a=0;a<(int)q.size()&&a<KA-h;a++)y[q[a].second]=1;}}
  if(XR>0){vector<pair<float,int>>q(M);int n=0;for(int i=0;i<M;i++){ct[i]+=max(0.f,raw[i]-(float)TH);q[i]={ct[i],i};n+=ct[i]>=XR;}if(n>=KA){nth_element(q.begin(),q.begin()+KA,q.end(),greater<>());fill(y.begin(),y.end(),0);for(int a=0;a<KA;a++)y[q[a].second]=1;fill(ct.begin(),ct.end(),0);}else y=x;}
  // 바뀌라는 쪽이 이어진 틱 수 또는 문턱과의 차이를 쌓은 양이 시간 문턱을 넘어야 상태가 바뀐다
  if(TT>1||XT>0)for(int i=0;i<M;i++){if(y[i]==x[i]){ct[i]=0;continue;}ct[i]+=XT>0?fabs(raw[i]-cut)+1e-3:1;if(XT>0?ct[i]>=XT:ct[i]>=TT)ct[i]=0;else y[i]=x[i];}
  if(learn){for(int i=0;i<M;i++)if(y[i]){for(int j=0;j<M;j++)if(LK&&x[j]&&i!=j)w[i][j]+=ETA*(1-w[i][j]);if(ext)for(int c=0;c<SN;c++)v[c][i]+=ETA*((*ext)[c]-v[c][i]);}}
  for(int i=0;i<M;i++){z[i]=z[i]*FD+(y[i]?FZ:0);if(learn&&y[i])e[i]=1;}for(int i=0;i<M;i++)ag[i]=y[i]?(x[i]?ag[i]+1:1):0;int c=0;for(char b:y)c+=b;gz=gz*GD+(c?GF:0);x=y;}
 void fade(){for(auto&a:w)for(auto&b:a)b*=1-DEC;for(auto&b:e)b*=1-ED;}
 It out(){It o{};int na=0;for(char b:x)na+=b;if(na)for(int c=0;c<SN;c++){float s=0;for(int i=0;i<M;i++)if(x[i])s+=v[c][i];o[c]=s>na*.5;}return o;}};
}
mt19937 rg;
int main(int ac,char**av){int seed=atoi(av[1]),EP=512;HID=0;D=3;LV=6;const int NP=24;
 mt19937 g(77000+seed);static G a,z,b;for(int i=0;i<N;i+=16){int p[16];iota(p,p+16,i);shuffle(p,p+16,g);for(int k=0;k<16;k++)sgn[p[k]]=k<3?-1:1;}
 for(int i=0;i<N;i++){sen[i]=i<2*SN&&i%2==0?i/2:-1;a.th[i]=3;vector<int>c;for(int d=-32;d<=32;d++)if(d)c.push_back((i+d+N)%N);shuffle(c.begin(),c.end(),g);for(int k=0;k<K;k++){a.src[i][k]=c[k];a.del[i][k]=1+g()%3;a.w[i][k]=sgn[c[k]];}}
 mt19937 gen(seed+578654);while(P.size()<NP){It p;for(int i=0;i<SN;i++)p[i]=i<8;shuffle(p.begin(),p.end(),gen);bool ok=true;for(auto&q:P){int ip=0;for(int i=0;i<SN;i++)ip+=p[i]&&q[i];ok&=ip<=4;}if(ok)P.push_back(p);}
 // 경험 0~3은 서로 다른 자극, 4는 경험 0과 같은 자극의 다른 순서
 const vector<vector<vector<int>>>M={{{0,1,2},{3,4,5}},{{6,7,8},{9,10,11}},{{12,13,14},{15,16,17}},{{18,19,20},{21,22,23}},{{1,0,5},{4,3,2}}};
 auto SS=[&](const vector<int>&q){vector<It>S;for(int x:q)S.push_back(P[x]);return S;};
 // 문턱은 첫 경험만으로 맞춘다. 뒤의 경험은 미리 쓰지 않는다
 for(int e=0;e<60;e++){auto S=SS(M[0][e%2]);int E=3*D;a.run(S,E,E);for(int i=0;i<N;i++){int s=0;for(int t=2;t<E;t++)s+=a.pr[t+3][i];a.th[i]=clamp(a.th[i]+1.f*(s/float(E-2)-(sen[i]>=0?.25f:.15f)),1.f,12.f);}}
 // 다음 하나: 앞 자극들을 실제로 보여 주고 바깥이 끊긴 첫 틱의 예상을 24개 중에서 읽는다. 동률은 실패
 auto step=[&](G&z,int m){int ok=0;for(auto&q:M[m])for(int L=1;L<3;L++){vector<It>S;for(int u=0;u<L;u++)S.push_back(P[q[u]]);z.run(S,L*D,L*D+1);double best=0;int bi=-1,tie=0;
   for(size_t p=0;p<P.size();p++){double u=0,na=0;for(int i=0;i<N;i++)if(sen[i]>=0){u+=z.x[L*D+3][i]*P[p][sen[i]];na+=z.x[L*D+3][i];}double v=na?u/sqrt(na*8):0;if(v>best+1e-9)best=v,bi=p,tie=1;else if(v>0&&fabs(v-best)<1e-9)tie++;}ok+=tie==1&&bi==q[L];}return ok/4.;};
 auto train=[&](G&z,vector<int>ms,int E){vector<vector<int>>L;for(int m:ms)for(auto&q:M[m])L.push_back(q);for(int e=0;e<E;e++){vector<int>o(L.size());iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),z.g);
   for(int q:o){if(GATE==2){memset(RT,0,sizeof RT);int u=3+rg()%6,v=3+rg()%5;v+=v>=u;RT[u]=RT[v]=1;}z.learn1(SS(L[q]));}}};
 rt=.0625;GATE=1;z=a;
 // 인자: 시드, 실제로 겪는 에포크, 쉬는 동안의 되풀이 수, 되풀이 방식, 이름 값 ...
 int EX=atoi(av[2]),RE=atoi(av[3]),RM=atoi(av[4]);int NS=4;map<string,double*>pm{{"ETA",&st::ETA},{"DEC",&st::DEC},{"GE",&st::GE},{"ED",&st::ED},{"FZ",&st::FZ},{"FD",&st::FD},{"NO",&st::NO},{"TH",&st::TH},{"GF",&st::GF},{"GD",&st::GD}};
 for(int q=5;q+1<ac;q+=2){string k=av[q];double b0=atof(av[q+1]);if(k=="M")st::M=b0;else if(k=="KA")st::KA=b0;else if(k=="LK")st::LK=b0;else if(k=="NS")NS=b0;else if(k=="CH")CH=b0;else if(k=="RU")RU=b0;else if(k=="TAU")TAU=b0;else if(k=="US")US=b0;else if(k=="TT")st::TT=b0;else if(k=="XT")st::XT=b0;else if(k=="HT")st::HT=b0;else if(k=="RD")st::RD=b0;else if(k=="WI")WI=b0;else if(k=="RC")RC=b0;else if(k=="PL")PL=b0;else if(k=="FL")FL=b0;else if(k=="CP")CP=b0;else if(k=="MX")MX=b0;else if(k=="XR")st::XR=b0;else if(k=="TL")TL=b0;else if(k=="VR")VR=b0;else if(k=="FX")FX=b0;else *pm.at(k)=b0;}
 auto id=[&](const It&o){int na=0;for(char b:o)na+=b;double b=0;int bi=-1;for(int e=0;e<NP;e++){double u=0;for(int c=0;c<SN;c++)u+=o[c]*P[e][c];if(na)u/=sqrt(na*8.);if(u>b)b=u,bi=e;}return b<.7?-1:bi;};
 st::ST t;t.init(st::M,seed*31+7);
 for(int s=0;s<NS;s++){z.g.seed(seed+6666+100000*s);
  for(int e=0;e<EX;e++){int o=z.g()%2;for(int q=0;q<2;q++){auto S=SS(M[s][q^o]);VL=VR;z.learn1(S);VL=0;t.rest();if(VR){for(int u=0;u<EN;u++)t.tick(&S[sg[u]],true);}else for(int u=0;u<3*D;u++)t.tick(&S[u/D],true);t.fade();}}
  printf("S,%d,%d,0",seed,s);for(int m=0;m<4;m++)printf(",%.2f",step(z,m));puts("");
  // 무리만의 되켜짐: 조용한 상태에서 50틱씩 20번
  {st::ST y=t;double rec=0,old=0,ok=0,nf=0,jp=0,on=0,ex=0,sil=0;double dn=0,d1=0,ds=0,dq=0;int dw=0;set<int>it,tr;for(int q=0;q<20;q++){y.rest();int last=-1;for(int u=0;u<50;u++){y.tick(0,false);int c=0;for(char b:y.x)c+=b;on+=c;sil+=c==0;auto oo=y.out();int i=id(oo);if(!c)last=-1;if(i<0)continue;ex+=oo==P[i];if(i/6==s)rec++,it.insert(i);else if(i/6<s)old++;if(i==last)dw++;else{if(last>=0)dn++,d1+=dw==1,ds+=dw,dq+=dw*dw;dw=1;}if(last>=0&&i!=last){if(last%3==2)jp++;else{nf++;if(i==last+1){ok++;if(i/6==s)tr.insert(i);}}}last=i;}}
   printf("R,%d,%d,%.3f,%.3f,%.0f,%.0f,%.0f,%zu,%zu,%.3f,%.3f,%.3f,%.3f,%.3f\n",seed,s,rec/1000,old/1000,ok,nf,jp,it.size(),tr.size(),ex/max(1.,rec+old),sil/1000,ds/max(1.,dn),d1/max(1.,dn),sqrt(max(0.,dq/max(1.,dn)-pow(ds/max(1.,dn),2))));}
  // 쉬는 동안: RM 1 무리가 만든 활동, 2 같은 활동의 순서를 섞은 것, 3 실제 경험을 더 겪음
  t.rest();mt19937 u0(seed*17+s);for(int e=0;e<RE;e++){if(RM==3){VL=VR;z.learn1(SS(M[s][u0()%2]));VL=0;continue;}
   vector<It>S;vector<int>L;int bu=0;for(int u=0;u<200&&bu<24;u++){t.tick(0,false);It o=t.out();int na=0;for(char b:o)na+=b;if(!na){if(bu)break;continue;}bu++;if(S.empty()||!(S.back()==o))S.push_back(o),L.push_back(1);else L.back()++;}
   if(RM>3){vector<It>A;vector<int>B;int p=-9;for(size_t i=0;i<S.size();i++){int c=id(S[i]);if(A.size()&&c!=p){if(p>=0&&p%3==2)break;if(RM==5&&c!=p+1)break;}A.push_back(RM==5&&c>=0?P[c]:S[i]);B.push_back(L[i]);p=c;}S=A;L=B;}
   if(S.size()<2)continue;if(RM==2)for(int i=S.size()-1;i>0;i--){int j=u0()%(i+1);swap(S[i],S[j]);}
   // 바뀐 순간: 앞 틱에 켜진 감각 세포와 겹치는 비율이 CH보다 작을 때. FX>0이면 덩어리마다 FX틱으로 맞춤(진단)
   {vector<It>X;vector<int>B;for(size_t q=0;q<S.size();q++)for(int u=0;u<L[q];u++){bool nw=X.empty();if(!nw){int a=0,c=0,d=0;for(int i=0;i<SN;i++)a+=X.back()[i]&&S[q][i],c+=X.back()[i],d+=S[q][i];nw=a<=CH*max(c,d);if(CH>1)nw=u==0;}X.push_back(S[q]);B.push_back(nw);}
    if(TL>1)for(size_t t=0;t<X.size();){size_t e=t+1;while(e<X.size()&&!B[e])e++;if(e-t<(size_t)TL&&t)B[t]=0;t=e;}
    if(FL||CP<99||MX){vector<It>Y;vector<int>C;int sq=u0()%2,c0=MX==2?s*6+3*sq:-1,nn=0;for(size_t t=0;t<X.size();){size_t e=t+1;while(e<X.size()&&!B[e])e++;int len=min(CP,max(FL,(int)(e-t)));if(MX==2&&nn==3)break;for(int u=0;u<len;u++){It o=X[min(t+u,e-1)];if(MX==1){int q=id(X[t+(e-t)/2]);if(q>=0)o=P[q];}if(MX==2)o=P[c0+nn];Y.push_back(o);C.push_back(u==0);}nn++;t=e;}X=Y;B=C;}
    if(FX){vector<It>Y;vector<int>C;for(size_t t=0;t<X.size();){size_t e=t+1;while(e<X.size()&&!B[e])e++;for(int u=0;u<FX;u++)Y.push_back(X[t+(e-t)/2]),C.push_back(u==0);t=e;}X=Y;B=C;}
    S=X;int en=0,n=0;for(;en<(int)X.size()&&en<70;en++){bool b=B[en];if(b){int v=0;while(en-1-v>=0){v++;if(B[en-v])break;}n++;sg[en]=en;s0[en]=n<=1;st0[en]=v>=PL;}else sg[en]=en,st0[en]=0,s0[en]=n<=1;}if(n<2)continue;PE=en;}
   z.learn1(S);PE=0;}
  printf("S,%d,%d,1",seed,s);for(int m=0;m<4;m++)printf(",%.2f",step(z,m));puts("");}
}

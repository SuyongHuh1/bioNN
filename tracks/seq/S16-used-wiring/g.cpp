
#include <bits/stdc++.h>
using namespace std;
const int N=512,K=24,TM=80,SN=32,U=1;char FZ[N*K];double INC=1,DEC=exp(-1/16.),rt;int D=4,HID=1,LV=3;
int sen[N],sgn[N];typedef array<char,SN> It;vector<It> P;
struct G{int src[N][K],del[N][K],w[N][K];float th[N];int x[TM][N],pr[TM][N],v[TM][N];float te[TM][N];mt19937 g;long W=0;
 void run(const vector<It>&S,int clampT,int end){memset(x,0,sizeof(int)*3*N);static float z[N];memset(z,0,sizeof z);
  for(int t=0;t<end;t++)for(int i=0;i<N;i++){int y=0;for(int k=0;k<K;k++)y+=w[i][k]*x[t+3-del[i][k]][src[i][k]];v[t+3][i]=y;te[t+3][i]=th[i]+z[i];int p=y>=te[t+3][i];pr[t+3][i]=p;int o=sen[i]>=0&&t<clampT?S[t/D][sen[i]]:p;x[t+3][i]=o;if(sen[i]<0)z[i]=z[i]*DEC+INC*o;}}
 int learn1(const vector<It>&S){int end=S.size()*D;run(S,end,end);static float back[TM][N],up[N*K],dn[N*K];memset(back,0,sizeof back);memset(up,0,sizeof up);memset(dn,0,sizeof dn);auto mg=[](float a,float b){return a+(1.f-a)*b;};int err=0;
  for(int t=end-1;t>=0;t--)for(int i=0;i<N;i++){float a=back[t+3][i];bool s=sen[i]>=0;if(s){if(t<D||pr[t+3][i]==x[t+3][i])continue;a=1;err++;}if(a<1e-4)continue;
   float V=v[t+3][i],T_=te[t+3][i];int y=pr[t+3][i];float mr=max(0.f,y?V-T_:T_-V-1),soft=a/((1+mr)*(1+mr));
   for(int k=0;k<K;k++){int j=src[i][k],p=t+3-del[i][k],b=x[p][j],ww=w[i][k];
    if(HID&&p>=3&&sen[j]<0){bool hit=(V+(1-2*b)*ww*sgn[j]*sgn[j]>=T_)!=y;back[p][j]=mg(back[p][j],hit?a:soft*.25f*(ww!=0));}
    if(!b||(!HID&&!s))continue;int dv=y?-1:1,m=abs(ww)+dv*sgn[j];if(m<0||m>LV)continue;float u=(V+dv>=T_)!=y?a:soft*.25f;auto&Q=dv*sgn[j]>0?up:dn;Q[i*K+k]=mg(Q[i*K+k],u);}}
  for(int q=0;q<N*K;q++){float h=max(up[q],dn[q]);if(h>0&&!FZ[q]&&double(g())/4294967296.<-expm1(-rt*h)){int i=q/K,k=q%K;w[i][k]=sgn[src[i][k]]*(abs(w[i][k])+(up[q]>=dn[q]?1:-1));W++;}}return err;}
};
struct R{double f1,item;int full;double act;};
int dec(const double*c){double best=-1;int bi=-1;for(size_t p=0;p<P.size();p++){double a=0,na=0;for(int i=0;i<SN;i++)a+=c[i]*P[p][i],na+=c[i]*c[i];double q=na>0?a/sqrt(na*8):0;if(q>best+1e-9)best=q,bi=p;}return best>0?bi:-1;}
R recall(G&z,vector<vector<int>>&M){R r{0,0,0,0};double tp=0,er=0;int ni=0;double h=0;int hc=0;for(auto&s:M){vector<It>S;for(int q:s)S.push_back(P[q]);int L=S.size();z.run(S,L*D,L*D);
  for(int t=D;t<L*D;t++)for(int i=0;i<N;i++)if(sen[i]>=0){int a=z.pr[t+3][i],b=S[t/D][sen[i]];tp+=2*(a&&b);er+=a!=b;}else if(i<96||i>N-32)h+=z.x[t+3][i],hc++;
  z.run(S,D,L*D);bool all=true;for(int q=1;q<L;q++){double c[SN]={};for(int t=q*D;t<q*D+D;t++)for(int i=0;i<N;i++)if(sen[i]>=0)c[sen[i]]+=z.x[t+3][i];bool ok=dec(c)==s[q];r.item+=ok;ni++;all&=ok;}r.full+=all;}
 r.f1=tp/(tp+er);r.item/=ni;r.act=h/hc;return r;}
typedef vector<char> Mask; const int E_=N*K;
// 떠올리는 동안 감각 세포의 결과를 만든 신호를 뒤로 따라가 쓰인 횟수를 센다
vector<int> trace(G&z,const vector<vector<int>>&M){vector<int>c(E_);static char nd[TM][N];
 for(auto&s:M){vector<It>S;for(int q:s)S.push_back(P[q]);int e=S.size()*D;z.run(S,D,e);memset(nd,0,sizeof nd);
  for(int t=e-1;t>=0;t--)for(int i=0;i<N;i++){if(sen[i]>=0){if(t<D)continue;}else if(!nd[t+3][i])continue;
   int ex=0;for(int k=0;k<K;k++){int w=z.w[i][k];if(w>0)ex+=w*z.x[t+3-z.del[i][k]][z.src[i][k]];}
   bool f=z.pr[t+3][i];if(!f&&ex<z.te[t+3][i])continue;            // 흥분만으로도 안 켜질 세포는 막은 신호가 없다
   for(int k=0;k<K;k++){int p=t+3-z.del[i][k],j=z.src[i][k],w=z.w[i][k];if(!w||!z.x[p][j]||(w>0)!=f)continue;c[i*K+k]++;nd[p][j]=1;}}}
 return c;}
double strict(G&z,const vector<vector<int>>&M){double tp=0,er=0;for(auto&s:M){vector<It>S;for(int q:s)S.push_back(P[q]);int e=S.size()*D;z.run(S,D,e);
 for(int t=D;t<e;t++)for(int i=0;i<N;i++)if(sen[i]>=0){int a=z.x[t+3][i],b=S[t/D][sen[i]];tp+=2*(a&&b);er+=a!=b;}}return tp+er>0?tp/(tp+er):0;}
int*W(G&z){return &z.w[0][0];}
Mask topk(const vector<int>&c,int n){vector<int>o;for(int q=0;q<E_;q++)if(c[q])o.push_back(q);stable_sort(o.begin(),o.end(),[&](int a,int b){return c[a]>c[b];});Mask m(E_);for(int i=0;i<n&&i<(int)o.size();i++)m[o[i]]=1;return m;}
int cnt(const Mask&m){return accumulate(m.begin(),m.end(),0);}
Mask percell(G&z,const Mask&m,mt19937&g){Mask r(E_);for(int i=0;i<N;i++)for(int sg:{-1,1}){vector<int>v;int n=0;for(int k=0;k<K;k++){int w=z.w[i][k];if(w*sg>0){v.push_back(i*K+k);n+=m[i*K+k];}}shuffle(v.begin(),v.end(),g);for(int q=0;q<n;q++)r[v[q]]=1;}return r;}
Mask strong(G&z,int n,mt19937&g){vector<int>o;for(int q=0;q<E_;q++)if(W(z)[q])o.push_back(q);shuffle(o.begin(),o.end(),g);stable_sort(o.begin(),o.end(),[&](int a,int b){return abs(W(z)[a])>abs(W(z)[b]);});Mask m(E_);for(int i=0;i<n;i++)m[o[i]]=1;return m;}
Mask sub(const Mask&m,int n,mt19937&g){vector<int>o;for(int q=0;q<E_;q++)if(m[q])o.push_back(q);shuffle(o.begin(),o.end(),g);Mask r(E_);for(int i=0;i<n&&i<(int)o.size();i++)r[o[i]]=1;return r;}
int main(int ac,char**av){int seed=atoi(av[1]);rt=atof(av[2]);HID=atoi(av[3]);D=atoi(av[4]);int cap=atoi(av[5]);LV=atoi(av[6]);
 mt19937 g(77000+seed);static G a,z;for(int i=0;i<N;i+=16){int p[16];iota(p,p+16,i);shuffle(p,p+16,g);for(int k=0;k<16;k++)sgn[p[k]]=k<3?-1:1;}
 for(int i=0;i<N;i++){sen[i]=i<2*SN&&i%2==0?i/2:-1;a.th[i]=3;vector<int>c;for(int d=-32;d<=32;d++)if(d)c.push_back((i+d+N)%N);shuffle(c.begin(),c.end(),g);for(int k=0;k<K;k++){a.src[i][k]=c[k];a.del[i][k]=1+g()%3;a.w[i][k]=sgn[c[k]];}}
 mt19937 gen(seed+578654);while(P.size()<12){It p;for(int i=0;i<SN;i++)p[i]=i<8;shuffle(p.begin(),p.end(),gen);bool ok=true;for(auto&q:P){int ip=0;for(int i=0;i<SN;i++)ip+=p[i]&&q[i];ok&=ip<=4;}if(ok)P.push_back(p);}
 vector<vector<vector<int>>>M={{{0,1,2},{3,4,5}},{{1,0,5},{4,3,2}},{{6,7,8},{9,10,11}}};
 for(int b=0;b<10;b++){int o[]={0,1,2,3,4,5};shuffle(o,o+6,g);for(int q:o){vector<It>S;for(int s:M[q/2][q%2])S.push_back(P[s]);int E=3*D;a.run(S,E,E);for(int i=0;i<N;i++){int s=0;for(int t=2;t<E;t++)s+=a.pr[t+3][i];a.th[i]=clamp(a.th[i]+1.f*(s/float(E-2)-(sen[i]>=0?.25f:.15f)),1.f,12.f);}}}

 auto SS=[&](const vector<int>&q){vector<It>S;for(int x:q)S.push_back(P[x]);return S;};
 auto next=[&](G&z,int cue){vector<It>S={P[cue]};z.run(S,D,2*D);double c[SN]={};for(int t=D;t<2*D;t++)for(int i=0;i<N;i++)if(sen[i]>=0)c[sen[i]]+=z.x[t+3][i];return dec(c);};
 auto train=[&](G&z,vector<int>ms,int E,vector<int>crit,string*cv){int first=-1;vector<vector<int>>L,C;for(int m:ms)for(auto&q:M[m])L.push_back(q);for(int m:crit)for(auto&q:M[m])C.push_back(q);
  for(int e=1;e<=E;e++){vector<int>o(L.size());iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),z.g);for(int q:o)z.learn1(SS(L[q]));
   if(first<0&&(e<=16||e%4==0)&&recall(z,C).full==(int)C.size())first=e;
   if(cv&&(e==1||e==4||e==16||e==64||e==256||e==512)){char b[40];sprintf(b,",%.2f",recall(z,M[0]).item);*cv+=b;}}return first;};
 auto spont=[&](G&z){int k=0;k+=next(z,1)==2;k+=next(z,4)==5;return k/2.;};
 mt19937 gg(seed+909090);static G y,u;
 for(int h:{0,1}){HID=h;z=a;z.g.seed(seed+6666);train(z,{0},cap,{0},nullptr);auto r1=recall(z,M[0]);auto ca=trace(z,M[0]);
  int nz=0,s0=0,sz=0,up=0,snz=0;for(int q=0;q<E_;q++){int w=abs(W(z)[q]);nz+=w>0;up+=w>1;if(sen[q/K]>=0){s0++;snz+=w>0;}}
  int nt=0;for(int v:ca)nt+=v>0;Mask core=topk(ca,nt);int sc=0;for(int q=0;q<E_;q++)sc+=core[q]&&sen[q/K]>=0;
  cout<<"N,"<<seed<<','<<h<<','<<r1.item<<','<<r1.full<<','<<nz<<','<<up<<','<<snz<<','<<nt<<','<<sc<<','<<strict(z,M[0])<<endl;
  auto keep=[&](const Mask&m){y=z;for(int q=0;q<E_;q++)if(!m[q])W(y)[q]=0;return recall(y,M[0]);};auto pr=[&](const char*nm,double f,const Mask&m){auto p=keep(m);cout<<"K,"<<seed<<','<<h<<','<<nm<<','<<f<<','<<cnt(m)<<','<<p.item<<','<<p.full<<','<<strict(y,M[0])<<endl;};
  Mask st(E_),bo(E_);for(int q=0;q<E_;q++)st[q]=abs(W(z)[q])>1,bo[q]=st[q]&&core[q];
  for(double f:{1.,.7,.5,.35,.25,.125}){Mask m=topk(ca,int(nt*f));pr("used",f,m);pr("cell",f,percell(z,m,gg));pr("strong",f,strong(z,cnt(m),gg));}
  pr("grown",1,st);pr("growncell",1,percell(z,st,gg));pr("both",1,bo);
  for(int m:{1,2}){u=z;u.g.seed(seed+106666);train(u,{m},cap,{m},nullptr);auto cb=trace(u,M[m]);
   Mask in(E_),of(E_);int ov=0,nb=0;for(int q=0;q<E_;q++){if(W(u)[q]!=W(z)[q])(core[q]?in:of)[q]=1;nb+=cb[q]>0;ov+=cb[q]&&core[q];}
   auto A0=recall(u,M[0]),B0=recall(u,M[m]);int ni=cnt(in),no=cnt(of),n=min(ni,no);
   cout<<"B,"<<seed<<','<<h<<','<<m<<','<<A0.item<<','<<A0.full<<','<<B0.item<<','<<B0.full<<','<<nt<<','<<nb<<','<<ov<<','<<ni<<','<<no;
   auto back=[&](const Mask&r){y=u;for(int q=0;q<E_;q++)if(r[q])W(y)[q]=W(z)[q];auto p=recall(y,M[0]),q=recall(y,M[m]);cout<<','<<p.item<<','<<q.item;};
   Mask all(E_);for(int q=0;q<E_;q++)all[q]=in[q]||of[q];
   back(in);back(of);back(sub(all,ni,gg));back(sub(all,no,gg));back(all);cout<<endl;}
  Mask rc=percell(z,core,gg),no(E_);
  for(int m:{1,2})for(int r=0;r<4;r++){const Mask&f=r==0?no:r==1?core:r==2?st:rc;copy(f.begin(),f.end(),FZ);u=z;u.W=0;u.g.seed(seed+106666);int e=train(u,{m},cap,{m},nullptr);memset(FZ,0,sizeof FZ);
   auto p=recall(u,M[0]),q=recall(u,M[m]);cout<<"F,"<<seed<<','<<h<<','<<m<<','<<r<<','<<cnt(f)<<','<<p.item<<','<<p.full<<','<<q.item<<','<<q.full<<','<<strict(u,M[0])<<','<<strict(u,M[m])<<','<<e<<','<<u.W<<endl;}
 }
}

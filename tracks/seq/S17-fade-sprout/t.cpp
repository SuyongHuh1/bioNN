
#include <bits/stdc++.h>
using namespace std;
const int N=512,K=24,TM=80,SN=32,U=1;char FZ[N*K];int ARM=0;double FD=0,SP=0;long NF=0,NS=0;double INC=1,DEC=exp(-1/16.),rt;int D=4,HID=1,LV=3;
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
// ARM 0 없음, 1 약해짐, 2 약해짐+새 연결, 3 아무거나 같은 수 약해짐, 4 아무거나 같은 수+새 연결. 한 번 겪을 때마다 한 번.
void turnover(G&z,int end){if(!ARM)return;static char ar[N*K],hp[N*K];memset(ar,0,sizeof ar);memset(hp,0,sizeof hp);
 for(int t=0;t<end;t++)for(int i=0;i<N;i++){int on=z.x[t+3][i],ex=0;for(int k=0;k<K;k++){int w=z.w[i][k];if(w>0)ex+=w*z.x[t+3-z.del[i][k]][z.src[i][k]];}
  bool stop=!on&&ex>=z.te[t+3][i];for(int k=0;k<K;k++){int w=z.w[i][k];if(!w||!z.x[t+3-z.del[i][k]][z.src[i][k]])continue;ar[i*K+k]=1;if(w>0?on:stop)hp[i*K+k]=1;}}
 auto U01=[&]{return z.g()/4294967296.;};int*w=&z.w[0][0];int n=0;vector<int>v;
 for(int q=0;q<N*K;q++)if(w[q]&&ar[q]&&!hp[q]&&U01()<FD){n++;if(ARM<=2)w[q]-=w[q]>0?1:-1;}
 if(ARM>2){for(int q=0;q<N*K;q++)if(w[q])v.push_back(q);for(int a=0;a<n&&a<(int)v.size();a++){swap(v[a],v[a+z.g()%(v.size()-a)]);int q=v[a];w[q]-=w[q]>0?1:-1;}}
 NF+=n;
 if(ARM==2||ARM==4)for(int q=0;q<N*K;q++)if(!w[q]&&U01()<SP){int i=q/K,k=q%K,j;bool ok;do{j=(i+int(z.g()%65)-32+N)%N;ok=j!=i;for(int r=0;r<K;r++)ok&=r==k||z.src[i][r]!=j;}while(!ok);z.src[i][k]=j;z.del[i][k]=1+z.g()%3;w[q]=sgn[j];NS++;}
}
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
  for(int e=1;e<=E;e++){vector<int>o(L.size());iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),z.g);for(int q:o){z.learn1(SS(L[q]));turnover(z,3*D);}
   if(first<0&&(e<=16||e%4==0)&&recall(z,C).full==(int)C.size())first=e;
   if(cv&&(e==1||e==4||e==16||e==64||e==256||e==512)){char b[40];sprintf(b,",%.2f",recall(z,M[0]).item);*cv+=b;}}return first;};
 auto spont=[&](G&z){int k=0;k+=next(z,1)==2;k+=next(z,4)==5;return k/2.;};
 mt19937 gg(seed+909090);static G y,u;
 FD=atof(av[7]);SP=atof(av[8]);auto live=[&](G&z){int n=0;for(int q=0;q<E_;q++)n+=W(z)[q]!=0;return n;};
 // 연결의 정체 = (받는 세포, 보내는 세포, 지연)
 auto road=[&](G&z,int m){set<array<int,3>>s;auto c=trace(z,M[m]);for(int q=0;q<E_;q++)if(c[q])s.insert({q/K,z.src[q/K][q%K],z.del[q/K][q%K]});return s;};
 auto common=[&](const set<array<int,3>>&a,const set<array<int,3>>&b){int n=0;for(auto&e:a)n+=b.count(e);return n;};
 int HH=atoi(av[9]),QK=atoi(av[10]);for(int h=0;h<=HH;h++)for(int arm=0;arm<5;arm++){HID=h;ARM=arm;z=a;z.W=0;NF=NS=0;z.g.seed(seed+6666);string cv;train(z,{0},cap,{0},&cv);auto r=recall(z,M[0]);auto ra=road(z,0);
  cout<<"A,"<<seed<<','<<h<<','<<arm<<','<<r.item<<','<<r.full<<','<<strict(z,M[0])<<','<<live(z)<<','<<ra.size()<<','<<r.act<<','<<z.W<<','<<NF<<','<<NS<<cv<<endl;
  for(int m:{1,2}){u=z;u.W=0;u.g.seed(seed+106666);train(u,{m},cap,{m},nullptr);auto p=recall(u,M[0]),q=recall(u,M[m]);double sA=strict(u,M[0]),sB=strict(u,M[m]);auto rb=road(u,m);
   int left=0;{set<array<int,3>>s;for(int e=0;e<E_;e++)if(W(u)[e])s.insert({e/K,u.src[e/K][e%K],u.del[e/K][e%K]});left=common(ra,s);}
   int lu=live(u),wu=u.W;R nb{},mx{},my{};if(!QK){y=a;y.g.seed(seed+306666);train(y,{m},cap,{m},nullptr);nb=recall(y,M[m]);y=a;y.g.seed(seed+6666);train(y,{0,m},cap,{0,m},nullptr);mx=recall(y,M[0]),my=recall(y,M[m]);}
   cout<<"B,"<<seed<<','<<h<<','<<arm<<','<<m<<','<<p.item<<','<<p.full<<','<<q.item<<','<<q.full<<','<<sA<<','<<sB<<','<<lu<<','<<ra.size()<<','<<rb.size()<<','<<common(ra,rb)<<','<<left<<','<<nb.item<<','<<mx.item<<','<<my.item<<','<<(mx.full==2&&my.full==2)<<endl;}
 }
}

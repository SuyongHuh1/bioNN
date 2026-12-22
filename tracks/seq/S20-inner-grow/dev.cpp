
#include <bits/stdc++.h>
using namespace std;
const int N=512,K=24,TM=80,SN=32,U=1;float ZS[N];int PERM[N],TARM=0;double DS=1,AMP=0;double INC=1,DEC=exp(-1/16.),rt;int D=4,HID=1,LV=3;
int sen[N],sgn[N];typedef array<char,SN> It;vector<It> P;
struct G{int src[N][K],del[N][K],w[N][K];float th[N];int x[TM][N],pr[TM][N],v[TM][N];float te[TM][N];mt19937 g;long W=0;
 void run(const vector<It>&S,int clampT,int end){memset(x,0,sizeof(int)*3*N);static float z[N];memset(z,0,sizeof z);
  for(int t=0;t<end;t++)for(int i=0;i<N;i++){int y=0;for(int k=0;k<K;k++)y+=w[i][k]*x[t+3-del[i][k]][src[i][k]];v[t+3][i]=y;te[t+3][i]=th[i]+z[i]+(sen[i]<0?ZS[i]:0);int p=y>=te[t+3][i];pr[t+3][i]=p;int o=sen[i]>=0&&t<clampT?S[t/D][sen[i]]:p;x[t+3][i]=o;if(sen[i]<0)z[i]=z[i]*DEC+INC*o;}}
 int learn1(const vector<It>&S){int end=S.size()*D;run(S,end,end);static float back[TM][N],up[N*K],dn[N*K];memset(back,0,sizeof back);memset(up,0,sizeof up);memset(dn,0,sizeof dn);auto mg=[](float a,float b){return a+(1.f-a)*b;};int err=0;
  for(int t=end-1;t>=0;t--)for(int i=0;i<N;i++){float a=back[t+3][i];bool s=sen[i]>=0;if(s){if(t<D||pr[t+3][i]==x[t+3][i])continue;a=1;err++;}if(a<1e-4)continue;
   float V=v[t+3][i],T_=te[t+3][i];int y=pr[t+3][i];float mr=max(0.f,y?V-T_:T_-V-1),soft=a/((1+mr)*(1+mr));
   for(int k=0;k<K;k++){int j=src[i][k],p=t+3-del[i][k],b=x[p][j],ww=w[i][k];
    if(HID&&p>=3&&sen[j]<0){bool hit=(V+(1-2*b)*ww*sgn[j]*sgn[j]>=T_)!=y;back[p][j]=mg(back[p][j],hit?a:soft*.25f*(ww!=0));}
    if(!b||(!HID&&!s))continue;int dv=y?-1:1,m=abs(ww)+dv*sgn[j];if(m<0||m>LV)continue;float u=(V+dv>=T_)!=y?a:soft*.25f;auto&Q=dv*sgn[j]>0?up:dn;Q[i*K+k]=mg(Q[i*K+k],u);}}
  for(int q=0;q<N*K;q++){float h=max(up[q],dn[q]);if(h>0&&double(g())/4294967296.<-expm1(-rt*h)){int i=q/K,k=q%K;w[i][k]=sgn[src[i][k]]*(abs(w[i][k])+(up[q]>=dn[q]?1:-1));W++;}}return err;}
};
// 느린 피로: 한 번 겪을 때마다 이번에 켜진 비율만큼 문턱이 오르고 천천히 회복한다. TARM 0 없음, 1 켜진 세포가 지침, 2 같은 양을 엉뚱한 세포에
void tire(G&z,int end){if(!TARM)return;for(int i=0;i<N;i++){int s=TARM==1?i:PERM[i],n=0;for(int t=0;t<end;t++)n+=z.x[t+3][s];ZS[i]=ZS[i]*DS+(1-DS)*AMP*n/end;}}
void rest(double presentations){for(float&v:ZS)v*=pow(DS,presentations);}
// 안쪽 세포가 켜진 틱에 신호를 보낸 흥분 연결은 자라고(GR 1,2), GR 2는 그때 신호를 보내지 않은 흥분 연결이 준다. GR 3은 2와 같은 수의 변화를 안쪽 세포의 아무 흥분 연결에
int GR=0;double GP=0;long NG=0;
void grow(G&z,int end){if(!GR)return;static vector<int>hx;vector<int>pool;auto U01=[&]{return z.g()/4294967296.;};
 if(GR==3)for(int i=0;i<N;i++)if(sen[i]<0)for(int k=0;k<K;k++)if(sgn[z.src[i][k]]>0)pool.push_back(i*K+k);
 for(int i=0;i<N;i++){if(sen[i]>=0)continue;int n=0;int h[K]={};for(int t=0;t<end;t++)if(z.x[t+3][i]){n++;for(int k=0;k<K;k++)h[k]+=z.x[t+3-z.del[i][k]][z.src[i][k]];}
  if(!n)continue;for(int k=0;k<K;k++){if(sgn[z.src[i][k]]<0)continue;int d=h[k]?1:(GR>=2?-1:0);if(!d||U01()>=GP)continue;int*w=&z.w[i][k];if(GR==3){int q=pool[z.g()%pool.size()];w=&z.w[q/K][q%K];}int v=*w+d;if(v<0||v>LV)continue;*w=v;NG++;}}}
struct R{double f1,item;int full;double act;};
int dec(const double*c){double best=-1;int bi=-1;for(size_t p=0;p<P.size();p++){double a=0,na=0;for(int i=0;i<SN;i++)a+=c[i]*P[p][i],na+=c[i]*c[i];double q=na>0?a/sqrt(na*8):0;if(q>best+1e-9)best=q,bi=p;}return best>0?bi:-1;}
R recall(G&z,vector<vector<int>>&M){R r{0,0,0,0};double tp=0,er=0;int ni=0;double h=0;int hc=0;for(auto&s:M){vector<It>S;for(int q:s)S.push_back(P[q]);int L=S.size();z.run(S,L*D,L*D);
  for(int t=D;t<L*D;t++)for(int i=0;i<N;i++)if(sen[i]>=0){int a=z.pr[t+3][i],b=S[t/D][sen[i]];tp+=2*(a&&b);er+=a!=b;}else if(i<96||i>N-32)h+=z.x[t+3][i],hc++;
  z.run(S,D,L*D);bool all=true;for(int q=1;q<L;q++){double c[SN]={};for(int t=q*D;t<q*D+D;t++)for(int i=0;i<N;i++)if(sen[i]>=0)c[sen[i]]+=z.x[t+3][i];bool ok=dec(c)==s[q];r.item+=ok;ni++;all&=ok;}r.full+=all;}
 r.f1=tp/(tp+er);r.item/=ni;r.act=h/hc;return r;}
int main(int ac,char**av){int seed=atoi(av[1]);rt=atof(av[2]);HID=atoi(av[3]);D=atoi(av[4]);int cap=atoi(av[5]);LV=atoi(av[6]);
 mt19937 g(77000+seed);static G a,z;for(int i=0;i<N;i+=16){int p[16];iota(p,p+16,i);shuffle(p,p+16,g);for(int k=0;k<16;k++)sgn[p[k]]=k<3?-1:1;}
 for(int i=0;i<N;i++){sen[i]=i<2*SN&&i%2==0?i/2:-1;a.th[i]=3;vector<int>c;for(int d=-32;d<=32;d++){int j=(i+d+N)%N;if(d&&!(sen[i]>=0&&j<2*SN&&j%2==0))c.push_back(j);}shuffle(c.begin(),c.end(),g);for(int k=0;k<K;k++){a.src[i][k]=c[k];a.del[i][k]=1+g()%3;a.w[i][k]=sgn[c[k]];}}
 mt19937 gen(seed+578654);while(P.size()<12){It p;for(int i=0;i<SN;i++)p[i]=i<8;shuffle(p.begin(),p.end(),gen);bool ok=true;for(auto&q:P){int ip=0;for(int i=0;i<SN;i++)ip+=p[i]&&q[i];ok&=ip<=4;}if(ok)P.push_back(p);}
 vector<vector<vector<int>>>M={{{0,1,2},{3,4,5}},{{1,0,5},{4,3,2}},{{6,7,8},{9,10,11}}};
 for(int b=0;b<10;b++){int o[]={0,1,2,3,4,5};shuffle(o,o+6,g);for(int q:o){vector<It>S;for(int s:M[q/2][q%2])S.push_back(P[s]);int E=3*D;a.run(S,E,E);for(int i=0;i<N;i++){int s=0;for(int t=2;t<E;t++)s+=a.pr[t+3][i];a.th[i]=clamp(a.th[i]+1.f*(s/float(E-2)-(sen[i]>=0?.25f:.15f)),1.f,12.f);}}}

 auto SS=[&](const vector<int>&q){vector<It>S;for(int x:q)S.push_back(P[x]);return S;};
 auto next=[&](G&z,int cue){vector<It>S={P[cue]};z.run(S,D,2*D);double c[SN]={};for(int t=D;t<2*D;t++)for(int i=0;i<N;i++)if(sen[i]>=0)c[sen[i]]+=z.x[t+3][i];return dec(c);};
 auto train=[&](G&z,vector<int>ms,int E,vector<int>crit,string*cv){int first=-1;vector<vector<int>>L,C;for(int m:ms)for(auto&q:M[m])L.push_back(q);for(int m:crit)for(auto&q:M[m])C.push_back(q);
  for(int e=1;e<=E;e++){vector<int>o(L.size());iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),z.g);for(int q:o){z.learn1(SS(L[q]));tire(z,3*D);grow(z,3*D);}
   if(first<0&&(e<=16||e%4==0)&&recall(z,C).full==(int)C.size())first=e;
   if(cv&&(e==1||e==4||e==16||e==64||e==256||e==512)){char b[40];sprintf(b,",%.2f",recall(z,M[0]).item);*cv+=b;}}return first;};
 auto spont=[&](G&z){int k=0;k+=next(z,1)==2;k+=next(z,4)==5;return k/2.;};
 double tau=atof(av[7]);DS=exp(-1/tau);AMP=atof(av[8]);{vector<int>h;for(int i=0;i<N;i++)if(sen[i]<0)h.push_back(i);auto p=h;shuffle(p.begin(),p.end(),g);for(int i=0;i<N;i++)PERM[i]=i;for(size_t i=0;i<h.size();i++)PERM[h[i]]=p[i];}
 static float K0[N];
 // 실제로 겪는 동안(감각 고정) 감각 세포에 직접 이어진 안쪽 세포별 발화 수
 auto fires=[&](G&z,int m){vector<double>c(N);for(auto&q:M[m]){z.run(SS(q),3*D,3*D);for(int t=0;t<3*D;t++)for(int i=0;i<N;i++)if(sen[i]<0)c[i]+=z.x[t+3][i];}return c;};
 auto share=[&](const vector<double>&a,const vector<double>&b){double t=0,u=0;for(int i=0;i<N;i++)t+=b[i],u+=b[i]*(a[i]>0);return t>0?u/t:0;};
 auto tot=[&](const vector<double>&a){return accumulate(a.begin(),a.end(),0.);};
 auto cosn=[&](const vector<double>&a,const vector<double>&b){double x=0,y=0,q=0;for(int i=0;i<N;i++)x+=a[i]*b[i],y+=a[i]*a[i],q+=b[i]*b[i];return x/sqrt(y*q+1e-9);};
 GP=atof(av[10]);for(int arm=0;arm<4;arm++){HID=atoi(av[9]);TARM=0;GR=arm;NG=0;fill(ZS,ZS+N,0);z=a;z.g.seed(seed+6666);train(z,{0},cap,{0},nullptr);
  double rt_=recall(z,M[0]).item;auto ft=fires(z,0);copy(ZS,ZS+N,K0);double zm=0;for(float v:ZS)zm=max(zm,(double)v);fill(ZS,ZS+N,0);auto r=recall(z,M[0]);auto fr=fires(z,0);
  cout<<"A,"<<seed<<','<<arm<<','<<rt_<<','<<r.item<<','<<r.full<<','<<tot(ft)<<','<<tot(fr)<<','<<cosn(ft,fr)<<','<<zm<<endl;
  static G b;for(double gap:{0.,1.,4.})for(int m:{1,2}){if(gap>0)continue;b=z;b.g.seed(seed+106666);copy(K0,K0+N,ZS);rest(gap*tau);auto f1=fires(b,m);train(b,{m},cap,{m},nullptr);auto f2=fires(b,m);
   double an=recall(b,M[0]).item;fill(ZS,ZS+N,0);auto p=recall(b,M[0]),q=recall(b,M[m]);
   cout<<"B,"<<seed<<','<<arm<<','<<gap<<','<<m<<','<<share(ft,f1)<<','<<share(ft,f2)<<','<<cosn(ft,f1)<<','<<cosn(ft,f2)<<','<<tot(f1)<<','<<an<<','<<p.item<<','<<p.full<<','<<q.item<<','<<q.full;
   // 진단: B가 바꾼 연결 중 감각에서 온 것만 / 안쪽에서 온 것만 A 직후로 되돌림
   for(int side:{1,0}){int n=0;static G y;y=b;for(int i=0;i<N;i++)for(int k=0;k<K;k++)if((sen[b.src[i][k]]>=0)==side&&b.w[i][k]!=z.w[i][k])y.w[i][k]=z.w[i][k],n++;cout<<','<<n<<','<<recall(y,M[0]).item<<','<<recall(y,M[m]).item;}
   cout<<endl;}}
}

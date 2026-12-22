
#include <bits/stdc++.h>
using namespace std;
const int N=512,K=24,TM=80,SN=32,U=1;double INC=1,DEC=exp(-1/16.),rt;int D=4,HID=1,LV=3;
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
  for(int q=0;q<N*K;q++){float h=max(up[q],dn[q]);if(h>0&&double(g())/4294967296.<-expm1(-rt*h)){int i=q/K,k=q%K;w[i][k]=sgn[src[i][k]]*(abs(w[i][k])+(up[q]>=dn[q]?1:-1));W++;}}return err;}
};
struct R{double f1,item;int full;double act;};
int dec(const double*c){double best=-1;int bi=-1;for(size_t p=0;p<P.size();p++){double a=0,na=0;for(int i=0;i<SN;i++)a+=c[i]*P[p][i],na+=c[i]*c[i];double q=na>0?a/sqrt(na*8):0;if(q>best+1e-9)best=q,bi=p;}return best>0?bi:-1;}
R recall(G&z,vector<vector<int>>&M){R r{0,0,0,0};double tp=0,er=0;int ni=0;double h=0;int hc=0;for(auto&s:M){vector<It>S;for(int q:s)S.push_back(P[q]);int L=S.size();z.run(S,L*D,L*D);
  for(int t=D;t<L*D;t++)for(int i=0;i<N;i++)if(sen[i]>=0){int a=z.pr[t+3][i],b=S[t/D][sen[i]];tp+=2*(a&&b);er+=a!=b;}else if(i<96||i>N-32)h+=z.x[t+3][i],hc++;
  z.run(S,D,L*D);bool all=true;for(int q=1;q<L;q++){double c[SN]={};for(int t=q*D;t<q*D+D;t++)for(int i=0;i<N;i++)if(sen[i]>=0)c[sen[i]]+=z.x[t+3][i];bool ok=dec(c)==s[q];r.item+=ok;ni++;all&=ok;}r.full+=all;}
 r.f1=tp/(tp+er);r.item/=ni;r.act=h/hc;return r;}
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
 for(int h:{0,1}){HID=h;z=a;z.g.seed(seed+6666);auto r0=recall(z,M[0]);double s0=spont(z);int ea=train(z,{0},cap,{0},nullptr);auto r1=recall(z,M[0]);
  cout<<"A,"<<seed<<','<<h<<','<<r0.item<<','<<r1.item<<','<<r1.full<<','<<ea<<','<<s0<<','<<spont(z)<<','<<z.W<<','<<r1.act<<endl;
  static G b;for(int m:{1,2}){b=z;b.W=0;b.g.seed(seed+106666);string cv;int eb=train(b,{m},cap,{m},&cv);auto x=recall(b,M[0]),y=recall(b,M[m]);long wb=b.W;b.g.seed(seed+206666);int er=train(b,{0},cap,{0},nullptr);
   b=a;b.W=0;b.g.seed(seed+306666);int en=train(b,{m},cap,{m},nullptr);b=a;b.g.seed(seed+6666);train(b,{0,m},cap,{0,m},nullptr);auto mx=recall(b,M[0]),my=recall(b,M[m]);
   cout<<"B,"<<seed<<','<<h<<','<<m<<','<<x.item<<','<<x.full<<','<<y.item<<','<<y.full<<','<<eb<<','<<er<<','<<en<<','<<mx.full<<','<<my.full<<','<<wb<<cv<<endl;}
 }
}

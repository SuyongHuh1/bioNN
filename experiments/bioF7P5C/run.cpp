
#include <bits/stdc++.h>
using namespace std;
char RT[80];const int N=512,K=24,TM=80,SN=32,U=1;double INC=1,DEC=exp(-1/16.),rt;int D=4,HID=1,LV=3;
int GATE=1;int sen[N],sgn[N];typedef array<char,SN> It;vector<It> P;
struct G{int src[N][K],del[N][K],w[N][K];float th[N];int x[TM][N],pr[TM][N],v[TM][N];float te[TM][N];mt19937 g;long W=0;
 void run(const vector<It>&S,int clampT,int end){memset(x,0,sizeof(int)*3*N);static float z[N];memset(z,0,sizeof z);
  for(int t=0;t<end;t++)for(int i=0;i<N;i++){int y=0;for(int k=0;k<K;k++)y+=w[i][k]*x[t+3-del[i][k]][src[i][k]];v[t+3][i]=y;te[t+3][i]=th[i]+z[i];int p=y>=te[t+3][i];pr[t+3][i]=p;int o=sen[i]>=0&&t<clampT?S[t/D][sen[i]]:p;x[t+3][i]=o;if(sen[i]<0)z[i]=z[i]*DEC+INC*o;}}
 int learn1(const vector<It>&S){int end=S.size()*D;run(S,end,end);static float back[TM][N],up[N*K],dn[N*K];memset(back,0,sizeof back);memset(up,0,sizeof up);memset(dn,0,sizeof dn);auto mg=[](float a,float b){return a+(1.f-a)*b;};int err=0;
  for(int t=end-1;t>=0;t--)for(int i=0;i<N;i++){float a=back[t+3][i];bool s=sen[i]>=0;if(s){if(t<D||(GATE==1&&t%D)||(GATE==2&&!RT[t])||pr[t+3][i]==x[t+3][i])continue;a=1;err++;}if(a<1e-4)continue;
   float V=v[t+3][i],T_=te[t+3][i];int y=pr[t+3][i];float mr=max(0.f,y?V-T_:T_-V-1),soft=a/((1+mr)*(1+mr));
   for(int k=0;k<K;k++){int j=src[i][k],p=t+3-del[i][k],b=x[p][j],ww=w[i][k];
    if(HID&&p>=3&&sen[j]<0){bool hit=(V+(1-2*b)*ww*sgn[j]*sgn[j]>=T_)!=y;back[p][j]=mg(back[p][j],hit?a:soft*.25f*(ww!=0));}
    if(!b||(!HID&&!s))continue;int dv=y?-1:1,m=abs(ww)+dv*sgn[j];if(m<0||m>LV)continue;float u=(V+dv>=T_)!=y?a:soft*.25f;auto&Q=dv*sgn[j]>0?up:dn;Q[i*K+k]=mg(Q[i*K+k],u);}}
  for(int q=0;q<N*K;q++){float h=max(up[q],dn[q]);if(h>0&&double(g())/4294967296.<-expm1(-rt*h)){int i=q/K,k=q%K;w[i][k]=sgn[src[i][k]]*(abs(w[i][k])+(up[q]>=dn[q]?1:-1));W++;}}return err;}
};
// 안쪽 연결 규칙 0 고정, 1 켜진 세포가 자기를 켠 흥분을 키움, 2 1+켜지지 못한 세포가 자기를 막은 억제를 키움,
// 3 무리(둘레 32칸 안쪽 세포 중 GM개 이상)가 함께 켜진 틱에만 키움, 4 3+억제, 5 4와 같은 수를 아무 안쪽 연결에
int RL=0,GM=6;double GE=0,GI=0;long NG=0;
void inner(G&z,int end){if(!RL)return;auto U=[&]{return z.g()/4294967296.;};static int cnt_[TM][N];bool grp=RL>=3;
 if(grp)for(int t=0;t<end;t++){auto*x=z.x[t+3];int c=0;for(int d=-32;d<=32;d++){int j=(d+N)%N;c+=sen[j]<0&&x[j];}for(int i=0;i<N;i++){cnt_[t][i]=c;int a=(i-32+N)%N,b=(i+33)%N;c+=(sen[b]<0&&x[b])-(sen[a]<0&&x[a]);}}
 vector<int>pool;if(RL==5)for(int i=0;i<N;i++)if(sen[i]<0)for(int k=0;k<K;k++)pool.push_back(i*K+k);
 for(int i=0;i<N;i++){if(sen[i]>=0)continue;for(int k=0;k<K;k++){int j=z.src[i][k],d=z.del[i][k],s=sgn[j];if(s<0&&(RL==1||RL==3))continue;bool h=false;
   for(int t=0;t<end&&!h;t++){if(!z.x[t+3-d][j])continue;bool on=z.x[t+3][i];if(grp&&cnt_[t][i]-(on?1:0)<GM)continue;h=s>0?on:!on;}
   if(!h||U()>=(s>0?GE:GI))continue;int*w=&z.w[i][k];if(RL==5){int q=pool[z.g()%pool.size()];w=&z.w[q/K][q%K];s=sgn[z.src[q/K][q%K]];}if(abs(*w)>=LV)continue;*w+=s;NG++;}}}
// 6 옮기기: 세포가 켜진 틱에 신호를 보낸 흥분 하나를 1 키우고, 그 세포에서 신호를 보내지 않은 흥분 하나를 1 줄인다(합은 그대로)
// 7 무리가 함께 켜진 틱에만 옮기기, 8 6과 같은 수를 아무 세포에서 아무 짝으로. HM: 자주 켜진 세포는 문턱이 오르고 드물면 내린다
int HM=0;double ETA=.02,TG=.1;
void move_(G&z,int end){auto U=[&]{return z.g()/4294967296.;};static int gc_[TM][N];
 if(RL==7)for(int t=0;t<end;t++){auto*x=z.x[t+3];int c=0;for(int d=-32;d<=32;d++){int j=(d+N)%N;c+=sen[j]<0&&x[j];}for(int i=0;i<N;i++){gc_[t][i]=c;int a=(i-32+N)%N,b=(i+33)%N;c+=(sen[b]<0&&x[b])-(sen[a]<0&&x[a]);}}
 for(int i=0;i<N;i++){if(sen[i]>=0)continue;int n=0;for(int t=0;t<end;t++){if(!z.x[t+3][i])continue;n++;if(RL<6||(RL==7&&gc_[t][i]-1<GM)||U()>=GE)continue;
   int I=i;if(RL==8){do I=z.g()%N;while(sen[I]>=0);}vector<int>up,dn;for(int k=0;k<K;k++){if(sgn[z.src[I][k]]<0)continue;bool h=z.x[t+3-z.del[I][k]][z.src[I][k]];if(RL==8)h=z.g()&1;if(h&&z.w[I][k]<LV)up.push_back(k);if(!h&&z.w[I][k]>0)dn.push_back(k);}
   if(up.empty()||dn.empty())continue;z.w[I][up[z.g()%up.size()]]++;z.w[I][dn[z.g()%dn.size()]]--;NG++;}
  if(HM)z.th[i]=clamp(z.th[i]+float(ETA*(n/double(end)-TG)),1.f,20.f);}}
struct R{double f1,item;int full;double act;};
int dec(const double*c){double best=-1;int bi=-1;for(size_t p=0;p<P.size();p++){double a=0,na=0;for(int i=0;i<SN;i++)a+=c[i]*P[p][i],na+=c[i]*c[i];double q=na>0?a/sqrt(na*8):0;if(q>best+1e-9)best=q,bi=p;}return best>0?bi:-1;}
R recall(G&z,vector<vector<int>>&M){R r{0,0,0,0};double tp=0,er=0;int ni=0;double h=0;int hc=0;for(auto&s:M){vector<It>S;for(int q:s)S.push_back(P[q]);int L=S.size();z.run(S,L*D,L*D);
  for(int t=D;t<L*D;t++)for(int i=0;i<N;i++)if(sen[i]>=0){int a=z.pr[t+3][i],b=S[t/D][sen[i]];tp+=2*(a&&b);er+=a!=b;}else if(i<96||i>N-32)h+=z.x[t+3][i],hc++;
  z.run(S,D,L*D);bool all=true;for(int q=1;q<L;q++){double c[SN]={};for(int t=q*D;t<q*D+D;t++)for(int i=0;i<N;i++)if(sen[i]>=0)c[sen[i]]+=z.x[t+3][i];bool ok=dec(c)==s[q];r.item+=ok;ni++;all&=ok;}r.full+=all;}
 r.f1=tp/(tp+er);r.item/=ni;r.act=h/hc;return r;}
mt19937 rg;
int main(int ac,char**av){int seed=atoi(av[1]);rt=atof(av[2]);HID=atoi(av[3]);D=atoi(av[4]);int cap=atoi(av[5]);LV=atoi(av[6]);
 mt19937 g(77000+seed);static G a,z;for(int i=0;i<N;i+=16){int p[16];iota(p,p+16,i);shuffle(p,p+16,g);for(int k=0;k<16;k++)sgn[p[k]]=k<3?-1:1;}
 for(int i=0;i<N;i++){sen[i]=i<2*SN&&i%2==0?i/2:-1;a.th[i]=3;vector<int>c;for(int d=-32;d<=32;d++){int j=(i+d+N)%N;if(d&&!(sen[i]>=0&&j<2*SN&&j%2==0))c.push_back(j);}shuffle(c.begin(),c.end(),g);for(int k=0;k<K;k++){a.src[i][k]=c[k];a.del[i][k]=1+g()%3;a.w[i][k]=sgn[c[k]];}}
 mt19937 gen(seed+578654);while(P.size()<12){It p;for(int i=0;i<SN;i++)p[i]=i<8;shuffle(p.begin(),p.end(),gen);bool ok=true;for(auto&q:P){int ip=0;for(int i=0;i<SN;i++)ip+=p[i]&&q[i];ok&=ip<=4;}if(ok)P.push_back(p);}
 vector<vector<vector<int>>>M={{{0,1,2},{3,4,5}},{{1,0,5},{4,3,2}},{{6,7,8},{9,10,11}}};
 for(int b=0;b<10;b++){int o[]={0,1,2,3,4,5};shuffle(o,o+6,g);for(int q:o){vector<It>S;for(int s:M[q/2][q%2])S.push_back(P[s]);int E=3*D;a.run(S,E,E);for(int i=0;i<N;i++){int s=0;for(int t=2;t<E;t++)s+=a.pr[t+3][i];a.th[i]=clamp(a.th[i]+1.f*(s/float(E-2)-(sen[i]>=0?.25f:.15f)),1.f,12.f);}}}

 auto SS=[&](const vector<int>&q){vector<It>S;for(int x:q)S.push_back(P[x]);return S;};
 auto next=[&](G&z,int cue){vector<It>S={P[cue]};z.run(S,D,2*D);double c[SN]={};for(int t=D;t<2*D;t++)for(int i=0;i<N;i++)if(sen[i]>=0)c[sen[i]]+=z.x[t+3][i];return dec(c);};
 auto train=[&](G&z,vector<int>ms,int E,vector<int>crit,string*cv){int first=-1;vector<vector<int>>L,C;for(int m:ms)for(auto&q:M[m])L.push_back(q);for(int m:crit)for(auto&q:M[m])C.push_back(q);
  for(int e=1;e<=E;e++){vector<int>o(L.size());iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),z.g);for(int q:o){if(GATE==2){memset(RT,0,sizeof RT);int u=3+rg()%6,v=3+rg()%5;v+=v>=u;RT[u]=RT[v]=1;}z.learn1(SS(L[q]));if(RL<6)inner(z,3*D);if(RL>5||HM)move_(z,3*D);}
   if(first<0&&(e<=16||e%4==0)&&recall(z,C).full==(int)C.size())first=e;
   if(cv&&(e==1||e==4||e==16||e==64||e==256||e==512)){char b[40];sprintf(b,",%.2f",recall(z,M[0]).item);*cv+=b;}}return first;};
 auto spont=[&](G&z){int k=0;k+=next(z,1)==2;k+=next(z,4)==5;return k/2.;};
 HID=0;GM=6;
 auto fires=[&](G&z,int m){vector<double>c(N);for(auto&q:M[m]){z.run(SS(q),3*D,3*D);for(int t=0;t<3*D;t++)for(int i=0;i<N;i++)if(sen[i]<0)c[i]+=z.x[t+3][i];}return c;};
 auto tot=[&](const vector<double>&a){return accumulate(a.begin(),a.end(),0.);};
 auto cosn=[&](const vector<double>&a,const vector<double>&b){double x=0,y=0,q=0;for(int i=0;i<N;i++)x+=a[i]*b[i],y+=a[i]*a[i],q+=b[i]*b[i];return x/sqrt(y*q+1e-9);};
 auto share=[&](const vector<double>&a,const vector<double>&b){double t=0,u=0;for(int i=0;i<N;i++)t+=b[i],u+=b[i]*(a[i]>0);return t>0?u/t:0;};
 // 다음 하나 맞히기: 앞을 실제로 보여 주고 바깥이 끊긴 첫 틱의 예상을 읽는다. 동률은 실패
 auto step=[&](G&z,int m){int ok=0;for(auto&q:M[m])for(int L=1;L<3;L++){vector<It>S;for(int u=0;u<L;u++)S.push_back(P[q[u]]);z.run(S,L*D,L*D+1);double best=0;int bi=-1,tie=0;
   for(size_t p=0;p<P.size();p++){double a=0,na=0;for(int i=0;i<N;i++)if(sen[i]>=0){a+=z.x[L*D+3][i]*P[p][sen[i]];na+=z.x[L*D+3][i];}double v=na?a/sqrt(na*8):0;if(v>best+1e-9)best=v,bi=p,tie=1;else if(v>0&&fabs(v-best)<1e-9)tie++;}ok+=tie==1&&bi==q[L];}return ok/4.;};
 const int CR[]={0,0,0,1,3,4,5,6,7,8},CG[]={0,1,2,1,1,1,1,1,1,1};for(int cfg=0;cfg<10;cfg++){GATE=CG[cfg];RL=CR[cfg];HM=0;GE=RL>5?.002:.0005;GI=.005;rg.seed(seed+4242);NG=0;z=a;z.g.seed(seed+6666);auto f0=fires(z,0);train(z,{0},cap,{0},nullptr);auto fa=fires(z,0);double sa=step(z,0);long ng=NG;
  printf("A,%d,%d,%.4f,%.1f,%.1f,%.4f,%ld,%ld\n",seed,cfg,sa,tot(f0),tot(fa),cosn(f0,fa),z.W,ng);
  for(int m:{1,2}){static G b;b=z;b.W=0;b.g.seed(seed+106666);auto b0=fires(b,m);train(b,{m},cap,{m},nullptr);auto fb=fires(b,m),fa2=fires(b,0);
   printf("B,%d,%d,%d,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.1f,%ld\n",seed,cfg,m,cosn(fa,b0),cosn(fa,fb),share(fa,b0),share(fa,fb),cosn(fa,fa2),step(b,0),step(b,m),tot(fb),b.W);}}
}

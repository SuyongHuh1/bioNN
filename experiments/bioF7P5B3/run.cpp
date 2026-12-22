
#include <bits/stdc++.h>
using namespace std;
const int N=512,K=24,TM=80,SN=32,U=1;double INC=1,DEC=exp(-1/16.),rt;int D=4,HID=1,LV=3;
char GT[TM][N];int sen[N],sgn[N],CUE[TM],ST=0,SP[N];char cc[N];typedef array<char,SN> It;vector<It> P;
struct G{int src[N][K],del[N][K],w[N][K];float th[N];int x[TM][N],pr[TM][N],v[TM][N];float te[TM][N];mt19937 g;long W=0;
 void run(const vector<It>&S,int clampT,int end){memset(x,0,sizeof(int)*3*N);static float z[N];memset(z,0,sizeof z);
  for(int t=0;t<end;t++){if(ST==2&&t)for(int i=0;i<N;i++)if(sen[i]>=0)z[i]=z[i]*DEC+INC*x[t+2][SP[i]];for(int i=0;i<N;i++){int y=0;for(int k=0;k<K;k++)y+=w[i][k]*x[t+3-del[i][k]][src[i][k]];v[t+3][i]=y;te[t+3][i]=th[i]+z[i];int p=y>=te[t+3][i];pr[t+3][i]=p;int o=cc[i]?CUE[t]:sen[i]>=0&&t<clampT?S[t][sen[i]]:p;x[t+3][i]=o;if(sen[i]<0||ST==1)z[i]=z[i]*DEC+INC*o;}}}
 int learn1(const vector<It>&S){int end=S.size();run(S,end,end);static float back[TM][N],up[N*K],dn[N*K];memset(back,0,sizeof back);memset(up,0,sizeof up);memset(dn,0,sizeof dn);auto mg=[](float a,float b){return a+(1.f-a)*b;};int err=0;
  for(int t=end-1;t>=0;t--)for(int i=0;i<N;i++){float a=back[t+3][i];bool s=sen[i]>=0;if(s){if(t<3||!GT[t][i]||pr[t+3][i]==x[t+3][i])continue;a=1;err++;}if(a<1e-4)continue;
   float V=v[t+3][i],T_=te[t+3][i];int y=pr[t+3][i];float mr=max(0.f,y?V-T_:T_-V-1),soft=a/((1+mr)*(1+mr));
   for(int k=0;k<K;k++){int j=src[i][k],p=t+3-del[i][k],b=x[p][j],ww=w[i][k];
    if(HID&&p>=3&&sen[j]<0){bool hit=(V+(1-2*b)*ww*sgn[j]*sgn[j]>=T_)!=y;back[p][j]=mg(back[p][j],hit?a:soft*.25f*(ww!=0));}
    if(!b||(!HID&&!s))continue;int dv=y?-1:1,m=abs(ww)+dv*sgn[j];if(m<0||m>LV)continue;float u=(V+dv>=T_)!=y?a:soft*.25f;auto&Q=dv*sgn[j]>0?up:dn;Q[i*K+k]=mg(Q[i*K+k],u);}}
  for(int q=0;q<N*K;q++){float h=max(up[q],dn[q]);if(h>0&&double(g())/4294967296.<-expm1(-rt*h)){int i=q/K,k=q%K;w[i][k]=sgn[src[i][k]]*(abs(w[i][k])+(up[q]>=dn[q]?1:-1));W++;}}return err;}
};
struct R{double f1,item;int full;double act;};
int dec(const double*c){double best=-1;int bi=-1;for(size_t p=0;p<P.size();p++){double a=0,na=0;for(int i=0;i<SN;i++)a+=c[i]*P[p][i],na+=c[i]*c[i];double q=na>0?a/sqrt(na*8):0;if(q>best+1e-9)best=q,bi=p;}return best>0?bi:-1;}

// 방식 0 신호 없음, 1 끝나는 순간 신호, 2 아무 때나 신호, 3 바깥 자극이 바뀐 것을 스스로 감지, 4 감각 세포도 지침, 5 1과 4 함께, 6 4와 같은 피로를 다른 감각 세포에, 7 3과 4 함께
int ARM=0,OFF=0;const int X[2][3]={{0,1,2},{3,1,5}};
vector<It> tape(int c,int L){vector<It>S;for(int t=0;t<3;t++)S.push_back(P[X[c][0]]);for(int t=0;t<L;t++)S.push_back(P[1]);for(int t=0;t<3;t++)S.push_back(P[X[c][2]]);return S;}
void setcue(int L,int when){memset(CUE,0,sizeof CUE);ST=ARM==4||ARM==5||ARM==7?1:ARM==6?2:0;if(ARM==1||ARM==5)CUE[3+L+OFF]=1;if(ARM==2)CUE[when]=1;if(ARM==3||ARM==7)CUE[3]=CUE[3+L]=1;}
int answer(G&z,int c,int L,int when){setcue(L,when);auto S=tape(c,L);z.run(S,3+L,6+L);double q[SN]={};for(int t=3+L;t<6+L;t++)for(int i=0;i<N;i++)if(sen[i]>=0)q[sen[i]]+=z.x[t+3][i];
 double best=0;int bi=-1,ties=0;for(size_t p=0;p<P.size();p++){double a=0;for(int i=0;i<SN;i++)a+=q[i]*P[p][i];if(a>best+1e-9)best=a,bi=p,ties=1;else if(a>0&&fabs(a-best)<1e-9)ties++;}return ties==1?bi:-1;}
// 배우는 순간 0 매 틱, 1 자기 바깥 자극이 바뀐 틱, 2 둘레의 바깥 자극이 바뀐 틱(모든 감각 세포), 3 1과 같은 횟수를 세포마다 아무 틱에, 4 2와 같은 횟수를 아무 틱에
void gate(const vector<It>&S,int G_,mt19937&r){int n=S.size();memset(GT,G_==0,sizeof GT);if(!G_)return;
 if(G_==4){int k=0;for(int t=3;t<n;t++)k+=S[t]!=S[t-1];vector<int>v;for(int t=3;t<n;t++)v.push_back(t);shuffle(v.begin(),v.end(),r);for(int q=0;q<k;q++)for(int i=0;i<N;i++)GT[v[q]][i]=1;return;}
 for(int i=0;i<N;i++)if(sen[i]>=0){int k=0;for(int t=3;t<n;t++){bool ch=S[t][sen[i]]!=S[t-1][sen[i]];k+=ch;if(G_==1&&ch)GT[t][i]=1;if(G_==2&&S[t]!=S[t-1])GT[t][i]=1;}
  if(G_==3){vector<int>v;for(int t=3;t<n;t++)v.push_back(t);shuffle(v.begin(),v.end(),r);for(int q=0;q<k;q++)GT[v[q]][i]=1;}}}
int main(int ac,char**av){int seed=atoi(av[1]);rt=.0625;HID=atoi(av[2]);LV=6;OFF=atoi(av[3]);D=1;
 mt19937 g(77000+seed);static G a,z;for(int i=0;i<N;i+=16){int p[16];iota(p,p+16,i);shuffle(p,p+16,g);for(int k=0;k<16;k++)sgn[p[k]]=k<3?-1:1;}
 for(int d=-32;d<96;d+=8)cc[(d+1+N)%N]=1;
 for(int i=0;i<N;i++){sen[i]=i<2*SN&&i%2==0?i/2:-1;a.th[i]=3;vector<int>c;for(int d=-32;d<=32;d++)if(d)c.push_back((i+d+N)%N);shuffle(c.begin(),c.end(),g);for(int k=0;k<K;k++){a.src[i][k]=c[k];a.del[i][k]=1+g()%3;a.w[i][k]=sgn[c[k]];}}
 mt19937 gen(seed+578654);while(P.size()<12){It p;for(int i=0;i<SN;i++)p[i]=i<8;shuffle(p.begin(),p.end(),gen);bool ok=true;for(auto&q:P){int ip=0;for(int i=0;i<SN;i++)ip+=p[i]&&q[i];ok&=ip<=4;}if(ok)P.push_back(p);}
 for(int b=0;b<60;b++){auto S=tape(b%2,3);a.run(S,9,9);for(int i=0;i<N;i++){int s=0;for(int t=2;t<9;t++)s+=a.pr[t+3][i];a.th[i]=clamp(a.th[i]+1.f*(s/7.f-(sen[i]>=0?.25f:.15f)),1.f,12.f);}}
 {vector<int>s;for(int i=0;i<N;i++)if(sen[i]>=0)s.push_back(i);auto p=s;mt19937 q(seed+31337);shuffle(p.begin(),p.end(),q);for(size_t i=0;i<s.size();i++)SP[s[i]]=p[i];}
 // 훈련 길이: 3~12틱 중 5, 8, 11을 뺀 일곱. 감각 피로가 없을 때(ARM 0)와 있을 때(ARM 4)
 const int TR[]={3,4,6,7,9,10,12},TE[]={3,4,5,6,7,8,9,10,11,12,16,20};int EP=atoi(av[4]);
 for(int F:{0,4})for(int G_=0;G_<5;G_++){ARM=F;z=a;z.g.seed(seed+6666);mt19937 od(seed+9999),gr(seed+4242);z.W=0;
  for(int e=1;e<=EP;e++){int f=od()%2;for(int q:{f,1-f}){int L=TR[od()%7];od();setcue(L,3);auto S=tape(q,L);gate(S,G_,gr);z.learn1(S);}
   if(e==EP/4||e==EP)for(int M:TE){int x=answer(z,0,M,3),y=answer(z,1,M,3);int sw=0,rep=0;for(int v:{x,y})sw+=v==2||v==5,rep+=v==1;
    printf("G,%d,%d,%d,%d,%d,%d,%.4f,%.4f,%.4f,%ld\n",seed,F>0,G_,e,M,x==2&&y==5,sw/2.,((x==2)+(y==5))/2.,rep/2.,z.W);}}}
}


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
double QR=0;int MG=1;long NQ=0;
void firm(G&z,int from,int end,int only){for(int i=0;i<N;i++)if(sen[i]>=0)for(int k=0;k<K;k++){int j=z.src[i][k],s=sgn[j],up=0,dn=0;for(int t=from;t<end;t++){if(only&&t%D)continue;if(!z.x[t+3-z.del[i][k]][j])continue;float V=z.v[t+3][i],T=z.te[t+3][i];bool on=z.x[t+3][i];
   if(on!=(V>=T))continue;if((on?V-T:T-V)>=MG)continue;(on==(s>0)?up:dn)++;}
  if(!up&&!dn)continue;if(z.g()/4294967296.>=QR)continue;int d=up>=dn?1:-1,m=abs(z.w[i][k])+d;if(m<0||m>LV)continue;z.w[i][k]=s*m;NQ++;}}
mt19937 rg;
int main(int ac,char**av){int seed=atoi(av[1]),EP=atoi(av[2]);HID=0;D=3;LV=6;const int NP=24;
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
 GATE=1;rt=.0625;QR=atof(av[3]);MG=atoi(av[4]);int QE=atoi(av[5]),QN=atoi(av[6]);const int QT=15;
 auto noise=[&](mt19937&r,int kind){It p{};if(kind<2){vector<int>o(SN);iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),r);for(int q=0;q<(kind?4:8);q++)p[o[q]]=1;}return p;};
 auto name=[&](G&z,int t){double best=0;int bi=-1;int na=0;for(int i=0;i<N;i++)if(sen[i]>=0)na+=z.x[t+3][i];if(na<4)return -1;for(int p=0;p<NP;p++){double u=0;for(int i=0;i<N;i++)if(sen[i]>=0)u+=z.x[t+3][i]*P[p][sen[i]];double v=u/sqrt(na*8.);if(v>best)best=v,bi=p;}return best>=.8?bi:-1;};
 // 이어짐: 잡음 3틱 뒤 자유 12틱에서 알아볼 수 있는 자극이 나온 비율(경험별), 배운 다음 자극으로 이어진 횟수, 배우지 않은 이어짐 횟수
 auto flow=[&](G&z,int tag,int st){for(int kind=0;kind<2;kind++){mt19937 r(seed+31+kind);double rec[4]={},ok[4]={},bad=0,act=0;for(int q=0;q<200;q++){vector<It>S(5,noise(r,kind));z.run(S,D,QT);int last=-1;for(int t=D;t<QT;t++){int a=name(z,t);for(int i=0;i<N;i++)if(sen[i]>=0)act+=z.x[t+3][i];if(a<0)continue;rec[a/6]++;if(last>=0&&a!=last){bool L=a==last+1&&last%3!=2;if(L)ok[a/6]++;else bad++;}last=a;}}
   printf("F,%d,%d,%d,%d",seed,tag,st,kind);for(int m=0;m<4;m++)printf(",%.4f",rec[m]/2400);for(int m=0;m<4;m++)printf(",%.4f",ok[m]/200);printf(",%.4f,%.3f\n",bad/200,act/2400);}};
 // 방식 0 조용한 때 없음, 1 조용한 때 저절로 흐른 활동으로 다짐, 2 같은 활동의 틱 순서를 섞어 다짐, 3 깨어 겪는 바뀐 순간에 다짐
 for(int c=0;c<4;c++){z=a;z.W=0;NQ=0;mt19937 qr(seed+55);if(c==0)flow(z,0,0);
  for(int s=0;s<4;s++){z.g.seed(seed+6666+100000*s);
   for(int e=0;e<EP;e++){train(z,{s},1);if(c==3)for(auto&q:M[s]){z.run(SS(q),3*D,3*D);firm(z,D,3*D,1);}
    if((c==1||c==2)&&e%QE==QE-1)for(int q=0;q<QN;q++){vector<It>S(5,noise(qr,0));z.run(S,D,QT);if(c==1)firm(z,D,QT,0);else{vector<It>F;vector<int>o;for(int t=D;t<QT;t++)o.push_back(t);shuffle(o.begin(),o.end(),qr);for(int t:o){It p;for(int i=0;i<N;i++)if(sen[i]>=0)p[sen[i]]=z.x[t+3][i];F.push_back(p);}int d=D;D=1;z.run(F,12,12);firm(z,3,12,0);D=d;}}}
   printf("S,%d,%d,%d",seed,c,s);for(int m=0;m<4;m++)printf(",%.2f",step(z,m));printf(",%ld,%ld\n",z.W,NQ);if(c<2)flow(z,c,s+1);}}
}

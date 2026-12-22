
#include <bits/stdc++.h>
using namespace std;
char RT[80];const int N=512,K=24,TM=80,SN=32,U=1;double INC=1,DEC=exp(-1/16.),rt;int D=4,HID=1,LV=3;
int GATE=1,HL=0,PV=0,PA=0,PT=1,TR=0;double PB=0,PD=.5,CI=0;float hm[N];int VL=0,sg[TM],st0[TM],SE=0;int sen[N],sgn[N];typedef array<char,SN> It;vector<It> P;
struct G{int src[N][K],del[N][K],w[N][K];float th[N];int x[TM][N],pr[TM][N],v[TM][N];float te[TM][N];mt19937 g;long W=0;
 void run(const vector<It>&S,int clampT,int end){memset(x,0,sizeof(int)*3*N);static float z[N],h[N];memset(z,0,sizeof z);memset(h,0,sizeof h);bool on=PV&&(PT||!TR);
  for(int t=0;t<end;t++){float H=0;if(on&&CI>0){for(int i=0;i<N;i++)if(sen[i]>=0&&x[t+2][i])H+=h[i];H*=CI/8;}for(int i=0;i<N;i++){int y=0;for(int k=0;k<K;k++)y+=w[i][k]*x[t+3-del[i][k]][src[i][k]];v[t+3][i]=y;{float q=0;if(on&&(PA||sen[i]>=0)){if(x[t+2][i])q=-h[i];else{if(PV==2||PV==3)q=h[i];if(sen[i]>=0)q+=H;}}te[t+3][i]=th[i]+z[i]+q;}int p=y>=te[t+3][i];pr[t+3][i]=p;int o=sen[i]>=0&&t<clampT?S[SE?sg[t]:t/D][sen[i]]:p;if(HL&&sen[i]>=0&&t>=clampT&&(t-clampT)%HL)o=x[t+2][i];x[t+3][i]=o;h[i]=o!=x[t+2][i]?PB:PV==3?h[i]*hm[i]:h[i]*PD;if(sen[i]<0)z[i]=z[i]*DEC+INC*o;}}}
 int learn1(const vector<It>&S){int end=S.size()*D;if(VL){end=0;for(int q=0;q<(int)S.size();q++){int d=2+g()%4;for(int u=0;u<d;u++)sg[end]=q,st0[end++]=u==0;}SE=1;}TR=1;run(S,end,end);TR=0;SE=0;static float back[TM][N],up[N*K],dn[N*K];memset(back,0,sizeof back);memset(up,0,sizeof up);memset(dn,0,sizeof dn);auto mg=[](float a,float b){return a+(1.f-a)*b;};int err=0;
  for(int t=end-1;t>=0;t--)for(int i=0;i<N;i++){float a=back[t+3][i];bool s=sen[i]>=0;if(s){if((VL?sg[t]==0:t<D)||(GATE==1&&(VL?!st0[t]:t%D))||(GATE==2&&!RT[t])||pr[t+3][i]==x[t+3][i])continue;a=1;err++;}if(a<1e-4)continue;
   float V=v[t+3][i],T_=te[t+3][i];int y=pr[t+3][i];float mr=max(0.f,y?V-T_:T_-V-1),soft=a/((1+mr)*(1+mr));
   for(int k=0;k<K;k++){int j=src[i][k],p=t+3-del[i][k],b=x[p][j],ww=w[i][k];
    if(HID&&p>=3&&sen[j]<0){bool hit=(V+(1-2*b)*ww*sgn[j]*sgn[j]>=T_)!=y;back[p][j]=mg(back[p][j],hit?a:soft*.25f*(ww!=0));}
    if(!b||(!HID&&!s))continue;int dv=y?-1:1,m=abs(ww)+dv*sgn[j];if(m<0||m>LV)continue;float u=(V+dv>=T_)!=y?a:soft*.25f;auto&Q=dv*sgn[j]>0?up:dn;Q[i*K+k]=mg(Q[i*K+k],u);}}
  for(int q=0;q<N*K;q++){float h=max(up[q],dn[q]);if(h>0&&double(g())/4294967296.<-expm1(-rt*h)){int i=q/K,k=q%K;w[i][k]=sgn[src[i][k]]*(abs(w[i][k])+(up[q]>=dn[q]?1:-1));W++;}}return err;}
};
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
 rt=.0625;
 GATE=atoi(av[2]);z=a;
 HL=atoi(av[3]);PV=atoi(av[4]);PB=atof(av[5]);PD=atof(av[6]);PA=atoi(av[7]);PT=atoi(av[8]);int SM=atoi(av[10]);CI=atof(av[9]);VL=atoi(av[11]);{mt19937 u(seed+5);for(int i=0;i<N;i++)hm[i]=PD*(.6+.8*(u()/4294967296.));}
 // 매 틱 읽어 같은 자극은 접는다. 바깥이 끊긴 뒤 새로 나온 자극의 순서를 본다
 for(int s=0;s<SM;s++){z.g.seed(seed+6666+100000*s);train(z,{s},EP);printf("S,%d,%d",seed,s);for(int m=0;m<4;m++)printf(",%.2f",step(z,m));puts("");
  for(int m=0;m<=s;m++){double n1=0,n2=0,wr=0,act=0,dur=0,d2=0,c2=0;for(auto&q:M[m]){vector<It>S(9,P[q[0]]);z.run(S,D,27);vector<int>L;vector<int>T;for(int t=3;t<27;t++){int na=0;double b=0;int bi=-1;for(int i=0;i<N;i++)if(sen[i]>=0)na+=z.x[t+3][i];act+=na/24.;for(int e=0;e<NP;e++){double u=0;for(int i=0;i<N;i++)if(sen[i]>=0)u+=z.x[t+3][i]*P[e][sen[i]];if(na)u/=sqrt(na*8.);if(u>b)b=u,bi=e;}if(b<.7)continue;if(bi==q[0]&&L.empty())continue;if(L.empty()||L.back()!=bi)L.push_back(bi),T.push_back(1);else T.back()++;}
    bool a=L.size()&&L[0]==q[1],b=a&&L.size()>1&&L[1]==q[2];n1+=a;n2+=b;if(a)dur+=T[0],c2++;if(b)d2+=T[1];wr+=L.size()>(size_t)(a+b);}
   printf("F,%d,%d,%d,%.1f,%.1f,%.1f,%.1f,%.2f,%.1f\n",seed,s,m,n1/2,n2/2,wr/2,c2?dur/c2:0,act/2,d2);}}
}

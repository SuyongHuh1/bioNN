// F7-P5J. 규칙 하나: 이어 켜질 때마다 남은 만큼 강해지고, 시간이 지나면 풀린다. 연결마다 빠르기 s만 다르다
#include <bits/stdc++.h>
using namespace std;
const int SN=32,D=3;typedef array<char,SN> It;vector<It> P;
int M=512,KA=8,NE=16,NX=16,REST=0,RL=1,SP=0,EX=0,LC=1,OV=4,MS=0,IM=0,RP=16,CN=0,CV=0,LO=0;double ETA=.3,DEL=.02,SMIN=1./256,S0=1,FZ=1,FD=.95,NO=1,GE=1,ED=.05,TH=0,BAD=0;
struct Net{int M;vector<vector<int>> in;vector<float> w,sw,v,sv,e,z;vector<char> x,mw,mv;mt19937 g,gn;
 double U(){return gn()/4294967296.;}
 float spd(){double u=g()/4294967296.;if(SP==0)return S0;if(SP==1)return u<.5?1:SMIN;return exp(log(SMIN)*u);} // 0 한 가지, 1 둘, 2 연속(로그 고르게)
 void init(int m,int seed){M=m;g.seed(seed);gn.seed(seed+99);in.assign(M,{});for(auto&a:in){vector<int>o(SN);iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),g);a.assign(o.begin(),o.begin()+8);}w.assign(M*M,0);sw.resize(M*M);for(auto&a:sw)a=spd();v.assign(SN*M,0);sv.resize(SN*M);for(auto&a:sv)a=spd();mw.assign(M*M,1);mv.assign(SN*M,1);auto cutm=[&](vector<char>&m,int R,int C,bool post,int n){fill(m.begin(),m.end(),0);vector<int>o(M);iota(o.begin(),o.end(),0);for(int a=0;a<R;a++){shuffle(o.begin(),o.end(),g);for(int q=0;q<n;q++)m[post?o[q]*M+a:a*M+o[q]]=1;}};if(CN)cutm(mw,M,M,true,CN);if(CV)cutm(mv,SN,M,false,CV);e.assign(M,0);z.assign(M,0);x.assign(M,0);}
 void still(){fill(z.begin(),z.end(),0);fill(x.begin(),x.end(),0);}
 void tick(const It*ext,bool learn,bool use=true){static vector<pair<float,int>> s;s.resize(M);static vector<float>d;d.assign(M,0);
  for(int j=0;j<M;j++)if(x[j]){const float*a=&w[j*M];for(int i=0;i<M;i++)d[i]+=a[i];} // w[j*M+i]: j에서 i로
  for(int i=0;i<M;i++){d[i]+=GE*e[i]-z[i]+NO*U();if(ext)for(int c:in[i])d[i]+=5*(*ext)[c];s[i]={d[i],i};}
  nth_element(s.begin(),s.begin()+KA,s.end(),greater<>()); // 경주: 가장 세게 밀린 KA개가 먼저 도착
  static vector<char>y;y.assign(M,0);for(int q=0;q<KA;q++)if(s[q].first>TH)y[s[q].second]=1;
  if(learn){for(int j=0;j<M;j++)if(x[j])for(int q=0;q<KA;q++){int i=s[q].second;if(y[i]&&i!=j&&mw[j*M+i]){auto&a=w[j*M+i];a+=ETA*(LC?sw[j*M+i]:1)*(1-a);}}
   if(ext)for(int q=0;q<KA;q++){int i=s[q].second;if(y[i])for(int c=0;c<SN;c++)if((*ext)[c]&&mv[c*M+i]){auto&a=v[c*M+i];a+=ETA*(LC?sv[c*M+i]:1)*(1-a);}}}
  for(int i=0;i<M;i++){z[i]=z[i]*FD+(y[i]?FZ:0);if(use&&y[i])e[i]=1;}x.swap(y);}
 void fade(){for(size_t q=0;q<w.size();q++)w[q]*=1-DEL*sw[q];for(size_t q=0;q<v.size();q++)v[q]*=1-DEL*sv[q];for(auto&a:e)a*=1-ED;}
 It out(){float s[SN],t[SN];int n=0;for(int i=0;i<M;i++)n+=x[i];It o{};if(!n)return o;for(int c=0;c<SN;c++){s[c]=0;for(int i=0;i<M;i++)if(x[i])s[c]+=v[c*M+i];t[c]=s[c];}nth_element(t,t+7,t+SN,greater<>());for(int c=0;c<SN;c++)o[c]=s[c]>=t[7]&&s[c]>0;return o;}
};
int id(const It&o){int na=0;for(char b:o)na+=b;double b=0;int bi=-1;for(size_t e=0;e<P.size();e++){double u=0;for(int c=0;c<SN;c++)u+=o[c]&&P[e][c];if(na)u/=sqrt(na*8.);if(u>b)b=u,bi=e;}return b<.7?-1:bi;}
int main(int ac,char**av){int seed=atoi(av[1]);map<string,double*>pm{{"ETA",&ETA},{"DEL",&DEL},{"SMIN",&SMIN},{"S0",&S0},{"FZ",&FZ},{"FD",&FD},{"NO",&NO},{"GE",&GE},{"ED",&ED},{"TH",&TH},{"BAD",&BAD}};map<string,int*>pi{{"M",&M},{"KA",&KA},{"NE",&NE},{"NX",&NX},{"REST",&REST},{"RL",&RL},{"SP",&SP},{"EX",&EX},{"LC",&LC},{"OV",&OV},{"MS",&MS},{"IM",&IM},{"RP",&RP},{"CN",&CN},{"CV",&CV},{"LO",&LO}};
 for(int a=2;a+1<ac;a+=2){string k=av[a];double b=atof(av[a+1]);if(pi.count(k))*pi[k]=b;else *pm.at(k)=b;}
 mt19937 gen(seed+578654);while((int)P.size()<6*NE){It p;for(int i=0;i<SN;i++)p[i]=i<8;shuffle(p.begin(),p.end(),gen);bool ok=true;for(auto&q:P){int ip=0;for(int i=0;i<SN;i++)ip+=p[i]&&q[i];ok&=ip<=OV;}if(ok)P.push_back(p);}
 Net n;n.init(M,seed*31+7);mt19937 g(seed+5);
 // 떠올리기: 자극을 3틱 주고 끊은 뒤 12틱 안에 처음 나온 다른 자극들
 auto recall=[&](Net&z,int a,int len){vector<int>L;z.still();for(int u=0;u<D;u++)z.tick(&P[a],false,false);for(int u=0;u<12*len;u++){z.tick(0,false,false);int i=id(z.out());if(i<0||i==(L.empty()?a:L.back()))continue;L.push_back(i);if((int)L.size()==len)break;}L.resize(2,-9);return L;};
 for(int s=0;s<NE;s++){
  for(int e=0;e<(IM&&s%IM==0?NX*RP:NX);e++){int b=s*6+3*(g()%2);n.still();int it[3]={b,b+1,b+2};if(g()/4294967296.<BAD)it[1+g()%2]=s*6+g()%6;for(int u=0;u<3*D;u++)n.tick(&P[it[u/D]],true);n.fade();}
  auto meas=[&](int tag){Net z=n;printf("S,%d,%d,%d",seed,s,tag);for(int m=0;m<=s;m++){double o1=0,o2=0;for(int q=0;q<2;q++){int b=m*6+3*q;auto L=recall(z,b,2);o1+=L[0]==b+1;o2+=L[0]==b+1&&L[1]==b+2;o1+=recall(z,b+1,1)[0]==b+2;}printf(",%.2f/%.1f",o1/4,o2/2);}puts("");};
  if(s==0||s==3||s==NE-1||(MS&&(s+1)%MS==0))meas(0);
  if(REST){n.still();map<int,int>rc;int ok=0,nf=0,last=-1;for(int u=0;u<REST;u++){n.tick(0,RL,EX);if(u%9==8)n.fade();int i=id(n.out());if(i<0)continue;rc[i/6]++;if(last>=0&&i!=last&&last%3<2)nf++,ok+=i==last+1;last=i;}
   if(s==0||s==3||s==NE-1||(MS&&(s+1)%MS==0)){printf("R,%d,%d,%d,%d",seed,s,ok,nf);for(int m=0;m<=s;m++)printf(",%.3f",rc[m]/double(REST));puts("");meas(1);}}
 }
 int a=0,b=0;for(float q:n.w)a+=q>.1;for(float q:n.v)b+=q>.1;printf("C,%d,%d,%d\n",seed,a,b);
}

#include <bits/stdc++.h>
using namespace std;
// 단기기억 무리. 감각 32개, 무리 세포 M개. 시간 한 틱.
const int SN=32,NP=24;typedef array<char,SN> It;vector<It> P;
int M=128,KA=8;double ETA=.3,DEC=.02,GE=1,ED=.05,FZ=1,FD=.7,NO=1,TH=2;
struct ST{int M;vector<vector<int>> in;vector<vector<float>> w,v;vector<float> e,z;vector<char> x;mt19937 g;
 void init(int m,int seed){M=m;g.seed(seed);in.assign(M,{});for(auto&a:in){vector<int>o(SN);iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),g);a.assign(o.begin(),o.begin()+8);}w.assign(M,vector<float>(M));v.assign(SN,vector<float>(M));e.assign(M,0);z.assign(M,0);x.assign(M,0);}
 double U(){return g()/4294967296.;}
 void rest(){fill(z.begin(),z.end(),0);fill(x.begin(),x.end(),0);}
 // ext가 있으면 바깥이 켜는 틱
 void tick(const It*ext,bool learn){vector<pair<float,int>> s(M);for(int i=0;i<M;i++){float d=GE*e[i]-z[i]+NO*U();for(int j=0;j<M;j++)if(x[j])d+=w[i][j];if(ext)for(int c:in[i])d+=5*(*ext)[c];s[i]={d,i};}
  // 공통 억제: 가장 세게 받은 KA개까지, 문턱을 넘은 것만
  nth_element(s.begin(),s.begin()+KA,s.end(),greater<>());vector<char>y(M,0);for(int q=0;q<KA;q++)if(s[q].first>TH)y[s[q].second]=1;
  if(learn){for(int i=0;i<M;i++)if(y[i]){for(int j=0;j<M;j++)if(x[j]&&i!=j)w[i][j]+=ETA*(1-w[i][j]);if(ext)for(int c=0;c<SN;c++)v[c][i]+=ETA*((*ext)[c]-v[c][i]);}}
  for(int i=0;i<M;i++){z[i]=z[i]*FD+(y[i]?FZ:0);if(learn&&y[i])e[i]=1;}x=y;}
 void fade(){for(auto&a:w)for(auto&b:a)b*=1-DEC;for(auto&b:e)b*=1-ED;}
 It out(){It o{};int na=0;for(char b:x)na+=b;if(na)for(int c=0;c<SN;c++){float s=0;for(int i=0;i<M;i++)if(x[i])s+=v[c][i];o[c]=s>na*.5;}return o;}};
int id(const It&o){int na=0;for(char b:o)na+=b;double b=0;int bi=-1;for(int e=0;e<NP;e++){double u=0;for(int c=0;c<SN;c++)u+=o[c]*P[e][c];if(na)u/=sqrt(na*8.);if(u>b)b=u,bi=e;}return b<.7?-1:bi;}
int main(int ac,char**av){int seed=atoi(av[1]);map<string,double*>pm{{"ETA",&ETA},{"DEC",&DEC},{"GE",&GE},{"ED",&ED},{"FZ",&FZ},{"FD",&FD},{"NO",&NO},{"TH",&TH}};int EP=16,D=3;
 for(int a=2;a+1<ac;a+=2){string k=av[a];double b=atof(av[a+1]);if(k=="M")M=b;else if(k=="KA")KA=b;else if(k=="EP")EP=b;else *pm.at(k)=b;}
 mt19937 gen(seed+578654);while(P.size()<NP){It p;for(int i=0;i<SN;i++)p[i]=i<8;shuffle(p.begin(),p.end(),gen);bool ok=true;for(auto&q:P){int ip=0;for(int i=0;i<SN;i++)ip+=p[i]&&q[i];ok&=ip<=4;}if(ok)P.push_back(p);}
 ST t;t.init(M,seed*31+7);
 for(int s=0;s<4;s++){for(int e=0;e<EP;e++){int o=t.g()%2;for(int q=0;q<2;q++){int b=s*6+3*(q^o);t.rest();for(int u=0;u<3*D;u++)t.tick(&P[b+u/D],true);t.fade();}}
  ST z=t;double rec[4]={},ok=0,bad=0,on=0;set<int>it,tr;const int Q=20,L=50;for(int q=0;q<Q;q++){z.rest();int last=-1;for(int u=0;u<L;u++){z.tick(0,false);int c=0;for(char b:z.x)c+=b;on+=c;int i=id(z.out());if(i>=0){rec[i/6]++;if(i/6==s)it.insert(i);if(last>=0&&i!=last){if(i==last+1&&last%3!=2){ok++;if(i/6==s)tr.insert(i);}else bad++;}last=i;}}}
  double n=Q*L;printf("R,%d,%d",seed,s);for(int m=0;m<4;m++)printf(",%.3f",rec[m]/n);printf(",%.2f,%.2f,%zu,%zu,%.1f\n",ok/Q,bad/Q,it.size(),tr.size(),on/n);}
}

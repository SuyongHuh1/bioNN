#include <bits/stdc++.h>
using namespace std; typedef vector<double> V; typedef vector<int> I;
// 연결 하나(w), 규칙 하나. mode: 0 같은 연결로 되돌아 흐름, 1 되돌아온 신호를 같은 자극 세포끼리 뒤섞음, 2 따로 있는 무작위 고정 연결로 되돌아 흐름
int P=4,K=2,M=8,Vn=1,R=64,D=99,mode=0,cons=1,PRE=3,SUF=3,inb=0,ph=0; double eta=.1;
int main(int c,char**v){int seed=atoi(v[1]);map<string,int*>m{{"P",&P},{"K",&K},{"M",&M},{"V",&Vn},{"R",&R},{"D",&D},{"mode",&mode},{"cons",&cons},{"PRE",&PRE},{"SUF",&SUF},{"in",&inb}};
 for(int i=2;i+1<c;i+=2){if(!strcmp(v[i],"eta"))eta=atof(v[i+1]);else *m.at(v[i])=atoi(v[i+1]);}
 mt19937 g(seed);uniform_real_distribution<double>U(0,1);
 // 자극 번호: 쌍 p, 쪽 h. 앞 PRE, 공유 K(변형 V), 뒤 SUF
 int per=2*PRE+K*Vn+2*SUF,S=P*per,N=S*M;
 auto seq=[&](int p,int h){I s;int b=p*per;for(int i=0;i<PRE;i++)s.push_back(b+h*PRE+i);for(int i=0;i<K;i++)s.push_back(b+2*PRE+i*Vn+g()%Vn);for(int i=0;i<SUF;i++)s.push_back(b+2*PRE+K*Vn+h*SUF+i);return s;};
 V w(N*N);for(int j=0;j<N;j++){double t=0;for(int i=0;i<N;i++)t+=w[j*N+i]=.5+U(g);for(int i=0;i<N;i++)w[j*N+i]/=t;} V w0=w;
 auto pick=[&](const V&p){double t=0;for(double x:p)t+=x;if(!(t>0))return int(g()%p.size());double r=U(g)*t;for(size_t i=0;i<p.size();i++)if((r-=p[i])<=0)return int(i);return int(p.size()-1);};
 auto test=[&](int ep){int own=0,par=0,one=0,on=0,n=0,wo=0;for(int p=0;p<P;p++)for(int h=0;h<2;h++)for(int r=0;r<(Vn>1?20:1);r++){I s=seq(p,h);V a(M,1./M);int win=g()%M;for(int t=0;t+1<(int)s.size();t++){int best=-1;double bv=-1,wv=-1;int wb=-1;for(int q=0;q<S;q++){double x=0,y=0;for(int i=0;i<M;i++){for(int j=0;j<M;j++)x+=a[j]*w[(s[t]*M+j)*N+q*M+i];y+=w[(s[t]*M+win)*N+q*M+i];}if(x>bv)bv=x,best=q;if(y>wv)wv=y,wb=q;}
    int nx=s[t+1];if(t==PRE+K-1){own+=best==nx;int b=p*per+2*PRE+K*Vn;par+=best==b+(1-h)*SUF;wo+=wb==nx;n++;}else if(t+1<PRE||t>=PRE+K){one+=best==nx;on++;}
    V z(M,0);double tot=0;for(int i=0;i<M;i++){for(int j=0;j<M;j++)z[i]+=a[j]*w[(s[t]*M+j)*N+nx*M+i];tot+=z[i];}for(double&x:z)x/=tot>0?tot:1;a=z;int k=0;for(int i=1;i<M;i++)if(w[(s[t]*M+win)*N+nx*M+i]>w[(s[t]*M+win)*N+nx*M+k])k=i;win=k;}}
  printf("%d,%.1f,%.1f,%.1f,%.1f\n",ep,100.*own/n,100.*par/n,100.*wo/n,100.*one/max(1,on));};
 I o;for(int r=0;r<R;r++){I b;for(int i=0;i<2*P;i++)b.push_back(i);shuffle(b.begin(),b.end(),g);o.insert(o.end(),b.begin(),b.end());}
 for(int e=0;e<(int)o.size();e++){I s=seq(o[e]/2,o[e]%2);int T=s.size();const V&W=mode==2?w0:w;
  vector<V> B(T,V(M,1));auto back=[&](int t,const V&nx){V b(M,0);double tot=0;for(int j=0;j<M;j++){for(int i=0;i<M;i++)b[j]+=W[(s[t]*M+j)*N+s[t+1]*M+i]*nx[i];tot+=b[j];}for(double&x:b)x=tot>0?x*M/tot:1;return b;};
  if(D>=T){for(int t=T-2;t>=0;t--)B[t]=back(t,B[t+1]);}else for(int t=0;t<T;t++){V b(M,1);for(int u=min(T-2,t+D-1);u>=t;u--)b=back(u,b);B[t]=b;}
  if(mode==1)for(auto&b:B)shuffle(b.begin(),b.end(),g);
  int j=pick(B[0])+s[0]*M;for(int t=1;t<T;t++){V p(M);for(int i=0;i<M;i++)p[i]=w[j*N+s[t]*M+i]*B[t][i];int i=s[t]*M+pick(p);if(cons)for(int q=0;q<N;q++)w[j*N+q]*=1-eta;else w[j*N+i]*=1-eta;w[j*N+i]+=eta;if(inb)for(int q=0;q<N;q++)if(q!=j)w[q*N+i]*=1-eta;j=i;}}
 test(R);}

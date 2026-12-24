#include <bits/stdc++.h>
using namespace std; typedef vector<double> V; typedef vector<int> I;
// t.cpp와 같은 연결과 규칙. 같은 자극의 세포가 두 무리(남은 활동 A, B)이고 무리마다 하나씩 켜진다. dual 0이면 한 무리(A)
int P=4,K=2,M=8,Vn=1,R=128,PRE=3,SUF=3,inb=1,outb=1,mix=0,cut=0,SEQ=0,ft=1,dual=1,zap=0; double eta=.1,A=.95,Bz=0;
int main(int c,char**v){int seed=atoi(v[1]);map<string,int*>m{{"P",&P},{"K",&K},{"M",&M},{"V",&Vn},{"R",&R},{"in",&inb},{"out",&outb},{"mix",&mix},{"cut",&cut},{"SEQ",&SEQ},{"ft",&ft},{"dual",&dual},{"zap",&zap}};
 for(int i=2;i+1<c;i+=2){string k=v[i];if(k=="eta")eta=atof(v[i+1]);else if(k=="A")A=atof(v[i+1]);else if(k=="B")Bz=atof(v[i+1]);else *m.at(k)=atoi(v[i+1]);}
 mt19937 g(seed);uniform_real_distribution<double>U(0,1);int per=2*PRE+K*Vn+2*SUF,S=P*per,N=S*M,Q=dual?2:1,H=M/Q;
 V lam(N);for(int i=0;i<N;i++)lam[i]=(i%M)/H==0?A:Bz;
 auto seq=[&](int p,int h){I s;int b=p*per;for(int i=0;i<PRE;i++)s.push_back(b+h*PRE+i);for(int i=0;i<K;i++)s.push_back(b+2*PRE+i*Vn+g()%Vn);for(int i=0;i<SUF;i++)s.push_back(b+2*PRE+K*Vn+h*SUF+i);return s;};
 V w(N*N);for(double&x:w)x=(.5+U(g))/N;
 auto pick=[&](const double*p,int n){double t=0;for(int i=0;i<n;i++)t+=p[i];double r=U(g)*t;for(int i=0;i<n;i++)if((r-=p[i])<=0)return i;return n-1;};
 auto test=[&](int lo,int hi,const char*nm){int own=0,par=0,wo=0,one=0,on=0,n=0,full=0;for(int p=lo;p<hi;p++)for(int h=0;h<2;h++)for(int r=0;r<(Vn>1?20:4);r++){I s=seq(p,h);V a(N,0),b(N,0);for(int i=0;i<M;i++)a[s[0]*M+i]=1./H;for(int q=0;q<Q;q++)b[s[0]*M+q*H+g()%H]=1;
   bool ok=true;for(int t=0;t+1<(int)s.size();t++){int nx=s[t+1],ch[2];if((zap==1&&t==PRE+K-1)||(zap==2&&t==PRE))for(int u=0;u<PRE;u++)for(int i=0;i<M;i++)a[s[u]*M+i]=b[s[u]*M+i]=0;V z[2];V*ab[2]={&a,&b};for(int e=0;e<2;e++){V q(N,0);for(int j=0;j<N;j++){double x=(*ab[e])[j];if(x>1e-6)for(int i=0;i<N;i++)q[i]+=x*w[j*N+i];}V raw(q.begin()+nx*M,q.begin()+nx*M+M);if(ft)for(int k=0;k<S;k++){double y=0;for(int i=0;i<M;i++)y=max(y,(*ab[e])[k*M+i]);if(ft==2){y=0;for(int i=0;i<M;i++)y+=(*ab[e])[k*M+i];y=min(1.,y/Q);for(int i=0;i<M;i++)q[k*M+i]*=1-y;}else for(int i=0;i<M;i++)q[k*M+i]*=max(0.,1-(*ab[e])[k*M+i]);}int best=0;double bv=-1;for(int k=0;k<S;k++){double y=0;for(int i=0;i<M;i++)y+=q[k*M+i];if(y>bv)bv=y,best=k;}ch[e]=best;z[e]=raw;}
    if(t==PRE+K-1){own+=ch[0]==nx;par+=ch[0]==p*per+2*PRE+K*Vn+(1-h)*SUF;wo+=ch[1]==nx;n++;}else if(t+1<PRE||t>=PRE+K){one+=ch[0]==nx;on++;}
    for(int i=0;i<N;i++)a[i]*=lam[i],b[i]*=lam[i];for(int q=0;q<Q;q++){double tt=0;int k=q*H;for(int i=q*H;i<q*H+H;i++){tt+=z[0][i];if(z[1][i]>z[1][k])k=i;}for(int i=q*H;i<q*H+H;i++)a[nx*M+i]+=z[0][i]/tt;b[nx*M+k]+=1;}}}
  int lk=0;for(double x:w)lk+=x>.05;printf("%s,%.1f,%.1f,%.1f,%.1f,%d\n",nm,100.*own/n,100.*par/n,100.*wo/n,100.*one/on,lk);};
 I o;for(int bl=0;bl<(SEQ?2:1);bl++)for(int r=0;r<R;r++){I b;for(int i=0;i<2*P;i++)if(!SEQ||(i/2<P/2)==(bl==0))b.push_back(i);shuffle(b.begin(),b.end(),g);o.insert(o.end(),b.begin(),b.end());}
 for(int e:o){I s=seq(e/2,e%2);I ac,bn;V x;for(int q=0;q<Q;q++)ac.push_back(s[0]*M+q*H+g()%H),x.push_back(1),bn.push_back(0);
  for(int t=1;t<(int)s.size();t++){I nw;V p(M,0);for(size_t u=0;u<ac.size();u++)if(!(cut&&t>=PRE&&bn[u]<PRE&&bn[u]<t-1))for(int i=0;i<M;i++)p[i]+=x[u]*w[ac[u]*N+s[t]*M+i];
   for(int q=0;q<Q;q++)nw.push_back(s[t]*M+q*H+pick(&p[q*H],H));double X=0;for(double y:x)X+=y;
   for(int i0:nw){int tg=mix?i0/H*H+g()%H:i0;if(inb)for(int q=0;q<N;q++)w[q*N+tg]*=1-eta;for(size_t u=0;u<ac.size();u++)if(x[u]>1e-3){double y=x[u]/X;int j=ac[u];if(outb){double old=w[j*N+tg];for(int q=0;q<N;q++)w[j*N+q]*=1-eta*y;if(inb)w[j*N+tg]=old;}w[j*N+tg]+=eta*y;}}
   for(size_t u=0;u<ac.size();u++)x[u]*=lam[ac[u]];for(int i:nw)ac.push_back(i),x.push_back(1),bn.push_back(t);I a2,b2;V x2;for(size_t u=0;u<ac.size();u++)if(x[u]>1e-3)a2.push_back(ac[u]),b2.push_back(bn[u]),x2.push_back(x[u]);ac=a2;bn=b2;x=x2;}}
 if(SEQ){test(0,P/2,"old");test(P/2,P,"new");}else test(0,P,"all");}

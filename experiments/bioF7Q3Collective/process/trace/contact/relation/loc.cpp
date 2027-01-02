#include "gen.hpp"
// relation rules with only the two ends of one contact. structures: 0 chain,1 pair,2 none,3 triangle
struct Str{vector<int>x,w;};
Str mk(int s,int env,int str,int mult){
  mt19937 g(7000000+s*31+str);auto U=[&]{return g()/4294967296.;};vector<int>st{0};
  if(str==0){for(int m=0;m<mult;m++){auto p=itinerary(600000+s*16+m);for(int i=1;i<513;i++)st.push_back(p[i]);}}
  else for(int i=0;i<512*mult;i++){int b=g()%8;if(str==1){b&=5;int a=b&1;b|=(U()<.75?a:!a)<<1;} if(str==3)b=U()<.5?(g()%2?7:0):int(g()%8);st.push_back(st.back()^b);}
  int F=st.size();Str o;int pm[3]={0,1,2};shuffle(pm,pm+3,g);double pr[3]={1/3.,1/3.,1/3.};if(env==3||env==5){pr[pm[0]]=.1;pr[pm[1]]=.3;pr[pm[2]]=.6;}
  for(int f=0;f<F;f++){int h=f;if(env==2&&f%2&&f+1<F)h=f-1+2*(g()%2);for(int j=0;j<3;j++){double u=U();int v=u<pr[0]?0:u<pr[0]+pr[1]?1:2;if(env>=4&&o.x.size()&&U()<.85)v=o.x.back();o.x.push_back(v);o.w.push_back(st[h]);}}
  return o;}
const int NR=5;const char*rn[NR]={"global scene","pair scene +1/-1","pair scene +1/-.5","nested fair","nested+2way"};
void run(const Str&d,double w[NR][3],double lk){
  int now[3]={-1,-1,-1},ref[3]={-1,-1,-1};
  struct C{int n[2]={-1,-1},r[2]={-1,-1};int first[2]={-1,-1},lastv[2]={-1,-1};}c[3];
  auto side=[](int p,int q){return p<q?0:1;};
  for(size_t k=0;k<d.x.size();k++){int p=d.x[k],y=d.w[k]>>p&1;for(int r=0;r<NR;r++)for(int e=0;e<3;e++)w[r][e]*=lk;
    if(now[p]>=0&&now[p]!=y)for(int i=0;i<3;i++){ref[i]=now[i];now[i]=-1;}
    if(now[p]<0){now[p]=y;for(int q=0;q<3;q++)if(q!=p&&now[q]>=0&&ref[q]>=0&&ref[p]>=0)w[0][E(p,q)]+=(now[p]!=ref[p])==(now[q]!=ref[q])?1:-1;}
    for(int q=0;q<3;q++)if(q!=p){int e=E(p,q);auto&z=c[e];int a=side(p,q),b=1-a;
      if(z.n[a]>=0&&z.n[a]!=y){for(int i:{0,1}){z.r[i]=z.n[i];z.n[i]=-1;}}
      if(z.n[a]<0){z.n[a]=y;if(z.n[b]>=0&&z.r[a]>=0&&z.r[b]>=0){bool same=(z.n[a]!=z.r[a])==(z.n[b]!=z.r[b]);w[1][e]+=same?1:-1;w[2][e]+=same?1:-.5;}}
      // nested: other end changed while this end was silent
      if(z.lastv[a]>=0&&z.first[b]>=0&&z.first[b]!=z.lastv[b]){int v=y!=z.lastv[a]?1:-1;w[3][e]+=v;w[4][e]+=v;}
      z.lastv[a]=y;if(z.first[a]<0)z.first[a]=y;z.first[b]=-1; // a's run begins anew for b side
    }
  }}
int main(){int NS=400;
 for(int env:{1,2,3,4})for(int mult:{1,4,16}){printf("%s x%d\n",en[env],mult);double lk=1-1/65536.;
  static double W[NR][4][400][3];for(int str=0;str<4;str++)for(int s=0;s<NS;s++){double w[NR][3]={};auto d=mk(s,env,str,mult);run(d,w,lk);for(int r=0;r<NR;r++)for(int e=0;e<3;e++)W[r][str][s][e]=w[r][e];}
  auto st=[&](int r,int str,vector<int>es){double a=0,b=0,n=0;for(int s=0;s<NS;s++)for(int e:es){double v=W[r][str][s][e];a+=v;b+=v*v;n++;}a/=n;return make_pair(a,sqrt(b/n-a*a));};
  // edges: 0=01 1=02 2=12 ; chain direct 0,2 ; pair direct 0
  for(int r=0;r<NR;r++){auto A=st(r,0,{0,2}),B=st(r,0,{1}),C=st(r,1,{0}),D=st(r,2,{0,1,2}),T=st(r,3,{0,1,2});int ok=0;for(int s=0;s<NS;s++)ok+=min(W[r][0][s][0],W[r][0][s][2])>W[r][0][s][1];
   printf("  %-18s direct %6.1f(%.1f) indirect %6.1f(%.1f) | pair %6.1f none %6.1f(%.1f) tri %6.1f | min-rel %.3f\n",rn[r],A.first,A.second,B.first,B.second,C.first,D.first,D.second,T.first,ok/double(NS));}}
}

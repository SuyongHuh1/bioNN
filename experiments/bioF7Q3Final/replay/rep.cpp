#include "gen.hpp"
#define main main_old
#include "loc.cpp"
#undef main
// record-side traces only: act[a] my last visit, chg[a] the visit before my last change (both leak); pair keeps w alone
struct Rel{double w[3]={};double R=128,l=.8;int n=0;
 struct Rec{int y=-1;double act=0,chg=0;};
 void visit(Rec*r,int p,int y,double sgn=1){for(int q=0;q<3;q++)r[q].act*=l,r[q].chg*=l;
  bool e=r[p].y>=0&&y!=r[p].y;
  if(r[p].y>=0)for(int q=0;q<3;q++)if(q!=p&&r[q].chg>r[p].act*1.0000001){double v=e?1:-1;double&x=w[E(p,q)];x+=r[p].act*(v-x)/R;n++;}
  if(e)r[p].chg=r[p].act;r[p].act=1;r[p].y=y;}
};
int main(){int NS=400;bool want[4][3]={{1,0,1},{1,0,0},{0,0,0},{1,1,1}};
 for(int env:{2,1,3,4}){printf("%s   (chain/pair/none/tri exact)\n",en[env]);
  struct M{const char*n;int ctx,mult,pass,shuf;double frac;};
  for(M c:vector<M>{{"1x",1,1,1,0,1},{"1x replay x16",1,1,16,0,1},{"1x shuffled replay x16",1,1,16,1,1},{"16x one context",1,16,1,0,1},{"16 contexts, 1x each",16,1,1,0,1},{"32 contexts, 1x each",32,1,1,0,1},{"32 contexts, 1/2x",32,1,1,0,.5},{"64 contexts, 1/4x each",64,1,1,0,.25},{"16 ctx 1/4x, replay x4",16,1,4,0,.25},{"16 ctx 1/4x",16,1,1,0,.25}}){
   double ok[4]={},m[2]={},v[2]={};for(int str=0;str<4;str++)for(int s=0;s<NS;s++){Rel z;mt19937 g(s);vector<Str> d;for(int k=0;k<c.ctx;k++)d.push_back(mk(s*64+k+20000,env,str,c.mult));
     int L=d[0].x.size()*c.frac;
     for(int ps=0;ps<c.pass;ps++){vector<Rel::Rec> r(c.ctx*3);vector<int> ix(L);iota(ix.begin(),ix.end(),0);if(c.shuf&&ps)shuffle(ix.begin(),ix.end(),g);
       for(int i=0;i<L;i++)for(int k=0;k<c.ctx;k++){auto&q=d[k];int t=ix[i];z.visit(&r[3*k],q.x[t],q.w[t]>>q.x[t]&1);}}
     bool h=true;for(int e=0;e<3;e++)h&=(z.w[e]>.1)==want[str][e];ok[str]+=h;if(str==1||str==2){m[str-1]+=z.w[0];v[str-1]+=z.w[0]*z.w[0];}}
   double a=m[0]/NS,b=m[1]/NS;printf("  %-24s %.2f/%.2f/%.2f/%.2f  w direct %.3f none %.3f sd %.3f\n",c.n,ok[0]/NS,ok[1]/NS,ok[2]/NS,ok[3]/NS,a,b,sqrt(v[1]/NS-b*b));}
 }}

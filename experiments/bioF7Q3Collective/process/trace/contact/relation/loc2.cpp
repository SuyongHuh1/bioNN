#include "gen.hpp"
#define main main_old
#include "loc.cpp"
#undef main
int main(){int NS=300;
 // vote-clocked average
 for(int env:{0,1,2,3,4,5}){vector<int> mults{1,2,4,8,16,32};
  printf("%s\n",en[env]);
  for(int R:{128,256,512})for(double th:{.06,.08,.10}){ if(!((R==256)||(R==512&&th<.09)||(R==128&&th>.09)))continue;
   printf(" R%d th%.2f |",R,th);
   double cd=0,cn=0,nv=0;
   map<int,array<double,5>> out;
   for(int str=0;str<4;str++)for(int s=0;s<NS;s++){Str d=mk(s,env,str,32);
     if(env==0){mt19937 g(s*7+str);int pm[3]={0,1,2};vector<int>st;for(size_t f=0;f<d.x.size()/3;f++)st.push_back(d.w[3*f]);for(size_t f=0;f<st.size();f++){shuffle(pm,pm+3,g);for(int j=0;j<3;j++){d.x[3*f+j]=pm[j];d.w[3*f+j]=st[f];}}}
     struct C{int first[2]={-1,-1},lastv[2]={-1,-1};double w=0;int n=0;}c[3];size_t k=0;
     for(int m:mults){for(;k<size_t(1539*m);k++){int p=d.x[k],y=d.w[k]>>p&1;for(int q=0;q<3;q++)if(q!=p){auto&z=c[E(p,q)];int a=p<q?0:1,b=1-a;
         if(z.lastv[a]>=0&&z.first[b]>=0&&z.first[b]!=z.lastv[b]){double v=y!=z.lastv[a]?1:-1;z.w+=(v-z.w)/R;z.n++;}
         z.lastv[a]=y;z.lastv[a]=y;if(z.first[a]<0)z.first[a]=y;z.first[b]=-1;}}
       bool o[3];for(int e=0;e<3;e++)o[e]=c[e].w>th;
       bool want[4][3]={{1,0,1},{1,0,0},{0,0,0},{1,1,1}};out[m][str]+=(o[0]==want[str][0]&&o[1]==want[str][1]&&o[2]==want[str][2])/double(NS);
       if(m==32){if(str==0)cd+=c[0].w/NS;if(str==2)cn+=c[0].w/NS;nv+=c[0].n/4./NS;}
     }}
   for(int m:mults)printf(" x%d %.2f/%.2f/%.2f/%.2f |",m,out[m][0],out[m][1],out[m][2],out[m][3]);
   printf(" c %.3f none %.3f votes/1539 %.1f\n",cd,cn,nv/32);}
 }}

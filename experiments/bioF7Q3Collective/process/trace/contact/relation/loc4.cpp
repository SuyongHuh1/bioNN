#include "gen.hpp"
#define main main_old
#include "loc.cpp"
#undef main
int main(){int NS=200;vector<int> mults{1,2,4,8,16,32};
 struct P{double R,th,l;};vector<P> ps;for(double R:{32.,64.,128.})for(double th:{.125,.15,.1875})ps.push_back({R,th,.8});ps.push_back({64,.15,.75});ps.push_back({128,.125,.75});ps.push_back({128,.1,.8});ps.push_back({128,.15,.75});
 vector<array<array<array<double,4>,6>,6>> O(ps.size());
 for(int env:{1,2,3,4,5})for(int str=0;str<4;str++)for(int s=0;s<NS;s++){Str d=mk(s+1000,env,str,32);
   for(size_t r=0;r<ps.size();r++){auto P0=ps[r];struct C{int first[2]={-1,-1},lastv[2]={-1,-1};double tr[2]={};double w=0;}c[3];int k=0;
    for(int mi=0;mi<6;mi++){for(;k<1539*mults[mi];k++){int p=d.x[k],y=d.w[k]>>p&1;for(auto&z:c)for(double&t:z.tr)t*=P0.l;
      for(int q=0;q<3;q++)if(q!=p){auto&z=c[E(p,q)];int i=p<q?0:1,j=1-i;
        if(z.lastv[i]>=0&&z.first[j]>=0&&z.first[j]!=z.lastv[j]){double v=y!=z.lastv[i]?1:-1;z.w+=z.tr[i]*(v-z.w)/P0.R;}
        z.lastv[i]=y;if(z.first[i]<0)z.first[i]=y;z.first[j]=-1;z.tr[i]=1;}}
     bool o[3];for(int e=0;e<3;e++)o[e]=c[e].w>P0.th;bool want[4][3]={{1,0,1},{1,0,0},{0,0,0},{1,1,1}};
     O[r][env][mi][str]+=(o[0]==want[str][0]&&o[1]==want[str][1]&&o[2]==want[str][2])/double(NS);}}}
 for(int env:{1,2,3,4,5}){printf("%s\n",en[env]);for(size_t r=0;r<ps.size();r++){printf(" R%3.0f th%.3f l%.2f",ps[r].R,ps[r].th,ps[r].l);for(int m=0;m<6;m++)printf(" |x%d %.2f/%.2f/%.2f/%.2f",mults[m],O[r][env][m][0],O[r][env][m][1],O[r][env][m][2],O[r][env][m][3]);puts("");}}
}

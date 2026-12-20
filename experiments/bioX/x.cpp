#define NO_MAIN
#include "follow.cpp"
#include <cassert>
using Word=uint16_t;
struct State{Word s,f;};
State judge(State a,Word y){
 if(!y)return a;
 return {Word((a.s&a.f)|(a.s&y)|(a.f&y)),y};
}
State cells(State a,Word y){
 if(!y)return a;
 Word s=0;
 for(int j=0;j<16;j++){
 int x=1<<j;
 if(((a.s&x)>0)+((a.f&x)>0)+((y&x)>0)>=2)s|=x;
 }
 return {s,y};
}
const string names[]={"U","instant","local","threshold","confirm","leak","context"};
struct Bank{
 Data d; Net n;vector<array<State,7>> mem;vector<State> ctx;
 Bank(int seed):d(seed,12),n(d,8,1,7){
 for(int i=0;i<M;i++)n.present(d.t[i],d.t[i].y,seed*100000+i);
 for(auto &e:n.edges){
 Word y=1<<e.first;array<State,7> a;a.fill({y,y});mem.push_back(a);ctx.push_back({});
 }
 }
};
int main(){
 vector<Bank> b;b.reserve(16);for(int i=400;i<416;i++)b.emplace_back(i);
 cout<<"seed,stage,mode,acc,silent,multiple,hit_branches,extra_contexts\n";
 Word shared=0;int step=0;
 auto run=[&](string stage,int cnt,int start,int feedback,int want,bool context=false){
 double a[16][7][4]={};
 for(int j=start;j<start+cnt;j++)for(int i=0;i<16;i++){
 auto &u=b[i];auto t=u.d.t[u.d.order[j]];
 auto res=u.n.present(t,-1,60000000+step++);
 array<bool,P*C> on{};for(int id:res.code)on[id]=1;
 Word y=feedback<0?0:1<<((t.y+feedback)%16);
 Word target=1<<((t.y+want)%16);
 Word out[7]={};int hit=0;
 for(size_t h=0;h<u.mem.size();h++){
 int k=0;for(int id:u.n.edges[h].second)k+=on[id];
 if(k<16)continue;
 hit++;auto &m=u.mem[h];
 for(int z=0;z<7;z++)out[z]|=(z==6&&context?u.ctx[h]:m[z]).s;
 if(!y)continue;
 m[0].s|=y;m[1]={y,y};
 m[2]=judge(m[2],y);m[3]=cells(m[3],y);
 assert(m[2].s==m[3].s&&m[2].f==m[3].f);
 if(m[4].f==y)m[4].s=y;
 m[4].f=y;
 m[5]=judge({m[5].s,shared},y);shared=y;
 State &c=context?u.ctx[h]:m[6];c=c.f?judge(c,y):State{y,y};
 }
 for(int z=0;z<7;z++){
 auto &r=a[i][z];int k=__builtin_popcount(out[z]);
 if(out[z]&target)r[0]+=1./k;
 r[1]+=k==0;r[2]+=k>1;r[3]+=hit;
 }
 }
 for(int i=0;i<16;i++)for(int z=0;z<7;z++){
 cout<<400+i<<','<<stage<<','<<names[z];for(double v:a[i][z])cout<<','<<v/cnt;
 int extra=0;if(z==6)for(auto c:b[i].ctx)extra+=c.f!=0;cout<<','<<extra<<'\n';
 }
 };
 run("base",800,0,-1,0);
 for(int r=1;r<=32;r++)run("read"+to_string(r),80,0,-1,0);
 auto snap=b; // Net::data points at the live bank's Data, restored in place
 auto reset=[&](){for(int i=0;i<16;i++)b[i]=snap[i];shared=0;};
 run("showY",80,0,1,0);
 run("one",80,0,-1,0);
 run("repeatY",80,0,1,1);
 run("two",80,0,-1,1);
 run("other",720,80,-1,0);
 run("back1",80,0,0,0);run("back2",80,0,0,0);run("back",80,0,-1,0);
 reset();run("err1",80,0,1,0);run("err2",80,0,2,0);run("different_errors",80,0,-1,0);
 reset();run("teachB",80,0,1,1,true);
 for(int r=1;r<=8;r++){
 run("A"+to_string(r),80,0,0,0);run("B"+to_string(r),80,0,1,1,true);
 }
}

#include "../competition/model.hpp"
using Counts=array<int,4>;
using Limits=array<float,4>;
const int N[]={576,1344,84,1372};
struct Task{
 int seed,kind;
 vector<int> seq,labels,p;
 bitset<12> addr;
 bitset<7> sym;
 World w;
 Analog base;
 Task(int s,int k):seed(s),kind(k),w(s),base(s,settings(),3){
    if(kind==3){
        seq=w.events;
        int n=0;for(int i:seq){labels.push_back(w.T[i]);base.see(i/7,i%7,w.T[i]);if(++n%77==0)base.rest();}
        for(int j=0;j<20;j++)base.rest();
        addr.set();sym.set();
    }else{
        p={0,1,2,3};mt19937 r(seed);shuffle(p.begin(),p.end(),r);
        if(kind==1)p={p[0],p[1],p[0],p[2]};
        if(kind==2)p={p[0],p[3],p[1],p[0],p[3],p[2]};
        for(int a:p)addr[a]=1;
        sym[6]=1;
        for(int i=0;i<16*(int)p.size();i++)base.see(at(i),6,at(i+1));
        for(int i=0;i<5;i++)base.rest();
        for(int i=0;i<12;i++){seq.push_back(at(i)*7+6);labels.push_back(at(i+1));}
    }
 }
 int at(int i)const{return p[i%p.size()];}
 bool used(int k,int i)const{
    if(k==0)return addr[i/48];
    if(k==1)return sym[i/192];
    if(k==2)return addr[i/7]&&sym[i%7];
    return sym[i/196];
 }
};
struct Circuit{
 Model m;
 unsigned char count[4][1372]{};
 Circuit(Task &t):m(t.base,'H',t.seed,1,0){}
 float &aux(int i){
    auto &h=m.h[i/196];int v=i/49%4;
    return i%49==48?h.b[v]:h.R[v][i%49];
 }
 float size(int k,int i){
    if(k==0)return abs(m.base.u[i]);
    if(k==1)return abs(m.base.W[i]);
    if(k==3)return abs(aux(i));
    auto &q=m.base.m[i];int b=q.best();return b>=0&&q.c[b]>.2f?q.c[b]:0;
 }
 void erase(int k,int i){
    if(k==0)m.base.u[i]=0;
    if(k==1)m.base.W[i]=0;
    if(k==2)fill_n(m.base.m[i].c,4,0.f);
    if(k==3)aux(i)=0;
 }
 void hit(int k,int i){if(count[k][i]<4)count[k][i]++;}
 void learn(Task &t,int epochs){
    while(epochs--){
        State z{};
        for(int j=0;j<(int)t.seq.size();j++){
            int i=t.seq[j],a=i/7,g=i%7;
            auto past=z;
            int v=m.step(a,g,z,t.labels[j]);
            if(m.base.m[i].best()==v)hit(2,i);
            hit(3,(4*g+v)*49+48);
            for(int d=0;d<48;d++){
                float u=m.base.u[a*48+d];
                if(u>.2f){hit(0,a*48+d);hit(1,(4*g+v)*48+d);}
                if(u+past[d]>.2f)hit(3,(4*g+v)*49+d);
            }
        }
    }
 }
 void rest(Limits cut,bool protect){
    for(int k=0;k<4;k++)for(int i=0;i<N[k];i++){
        float v=size(k,i);
        if(v>0&&v<=cut[k]*(protect&&count[k][i]>=4?.5f:1.f))erase(k,i);
    }
    memset(count,0,sizeof(count));
 }
 Counts live(Task &t,bool used=false){
    Counts n{};for(int k=0;k<4;k++)for(int i=0;i<N[k];i++)
        if((!used||t.used(k,i))&&size(k,i)>0)n[k]++;
    return n;
 }
 void match(Task &t,Counts target,bool weak){
    for(int k=0;k<4;k++){
        vector<int> ids;
        for(int i=0;i<N[k];i++)if(size(k,i)>0)ids.push_back(i);
        mt19937 r(t.seed*103+N[k]);shuffle(ids.begin(),ids.end(),r);
        if(weak)stable_sort(ids.begin(),ids.end(),[&](int i,int j){return size(k,i)<size(k,j);});
        for(int j=0;j<(int)ids.size()-target[k];j++)erase(k,ids[j]);
    }
    assert(live(t)==target);
 }
 void eval(Task &t,string rule,int q){
    auto n=live(t),u=live(t,true);
    cout<<t.seed<<','<<t.kind<<','<<rule<<','<<q;
    for(auto v:{n,u})for(int x:v)cout<<','<<x;
    if(t.kind!=3){
        int a=t.at(0),pair=1,run=1,twelve=0;State z{};
        for(int j=0;j<120;j++){
            a=m.step(a,6,z);if(a!=t.at(j+1)){run=0;break;}
            if(j==11)twelve=1;
        }
        int h=t.p.size()/2;
        for(int i:{h-1,2*h-1}){
            a=t.at(i);z.fill(0);
            for(int j=1;j<=h;j++){a=m.step(a,6,z);pair&=a==t.at(i+j);}
        }
        cout<<','<<pair<<','<<twelve<<','<<run<<",0,0,0,0,0,0\n";
        return;
    }
    int ev=0,rel=0,fin=0,all=0,rare=0,hit=0;
    for(int i=0;i<28;i++){
        int votes=0;
        for(int j:{i,i+28,i+56}){
            State z{};int v=m.step(j/7,j%7,z);
            ev+=v==t.w.T[j];votes+=v==t.w.typ[j];
        }
        rel+=votes>=2;
    }
    auto walk=[&](auto &&rec,int c,int pred,int truth,State z,int depth,bool ok,bool ex)->void{
        for(int g=0;g<6;g++){
            auto x=z;int v=m.step(4*c+pred,g,x);
            int i=idx(c,truth,g),y=t.w.T[i];bool r=ex||y!=t.w.typ[i];
            if(depth==3){fin+=v==y;all+=ok&&v==y;rare+=r;hit+=r&&v==y;}
            else rec(rec,c,v,y,x,depth+1,ok&&v==y,r);
        }
    };
    for(int c=0;c<3;c++)for(int a=0;a<4;a++)walk(walk,c,a,a,State{},1,true,false);
    cout<<",0,0,0,"<<ev<<','<<rel<<','<<fin<<','<<all<<','<<hit<<','<<rare<<'\n';
 }
};
#ifndef FOLLOW
int main(int argc,char**argv){
 if(argc==1){
    vector<float> s[4];
    for(int seed=251;seed<=300;seed++)for(int k=0;k<4;k++){
        Task t(seed,k);Circuit h(t);h.learn(t,k==3?4:40);
        for(int j=0;j<4;j++)for(int i=0;i<N[j];i++)if(h.size(j,i)>0)s[j].push_back(h.size(j,i));
    }
    for(auto &v:s)sort(v.begin(),v.end());
    for(int p:{10,25,50,75,90}){
        cout<<p<<setprecision(10);
        for(auto &v:s)cout<<' '<<(v.empty()?0:v[(v.size()-1)*p/100]);
        cout<<'\n';
    }return 0;
 }
 map<int,Limits> cuts;int p;Limits cut;
 while(cin>>p>>cut[0]>>cut[1]>>cut[2]>>cut[3])cuts[p]=cut;
 assert(cuts.size()==5);
 cout<<"seed,kind,rule,q,U,W,C,R,usedU,usedW,usedC,usedR,pair,run12,run120,event,relation,final,exact,rareHit,rare\n";
 for(int seed=atoi(argv[1]);seed<=atoi(argv[2]);seed++)for(int k=0;k<4;k++){
    Task t(seed,k);int epochs=k==3?4:40;
    Circuit h(t);h.learn(t,epochs);h.eval(t,"H",0);
    for(auto [q,v]:cuts){
        for(string r:{"L","T"}){
            auto d=h;d.rest(v,r=="T");d.eval(t,r,q);
            for(bool weak:{false,true}){
                auto b=h;b.match(t,d.live(t),weak);b.eval(t,r+(weak?"G":"N"),q);
            }
        }
        Circuit b(t);for(int j=0;j<4;j++){b.learn(t,epochs/4);b.rest(v,true);}
        b.eval(t,"P",q);
    }
 }
 return 0;
}
#endif

#include "history.hpp"

// Cached up to E2 only. As in selective/return.cpp the G forecast in
// Q22 is recomputed before each read or write, never shown as a teacher.
Pair at(Model&m,const Task&t,const Pair&p,bool dynamic){
    if(!dynamic)return p;
    Pair r=p;
    for(int i:{0,1}){
        auto a=pass(m,t,i,false);
        int prior=m.step(a.x,t.g[FORK],a.z);
        auto& b=r[i];
        int q=m.step(b.x,t.g[CHANGE],b.z);
        for(int x:{q,prior})for(int j=0;j<2;j++)m.step(x,t.g[MERGE],b.z);
    }
    return r;
}
void assay(const Task&t,const Run&init,const vector<int>&hist,string name){
    Run r=init;auto&m=r.m;const int g=t.g[CHANGE],y0=t.out[2],y2=t.out[3];
    bool dyn=name=="Q22";
    auto p=prefix(m,t,dyn?"E2":name);
    bool ctrl=controls(m,t);
    auto read=[&](){return at(m,t,p,dyn);};
    auto write=[&](int i,int y){train(r,t,read(),i,y,1);};
    mt19937 gen(t.seed+37293);
    vector<int> first(513+128);
    for(int& v:first)v=gen()%2;
    for(int a:{0,1})for(int dep:{0,1}){
        m.h[g]=init.m.h[g];
        int b=1-a,clock=0;
        auto visit=[&](int v){
            int j=first.at(clock++);
            for(int e:{j,1-j})write(e?b:a,symbol(t,v,e?2-dep:0));
        };
        for(int v:hist)visit(v);
        int done=0;
        for(int suffix:{0,4,32,128}){
            while(done<suffix){visit(0);done++;}
            Head saved=m.h[g];
            auto pre=read();
            bool ok=both(m,t,pre,y0);
            auto margin=[&](const Pair&u,int i){return gap(m,t,CHANGE,y2,y0,u[i].z);};
            double ma=margin(pre,a),mb=margin(pre,b),ka=inn(m,t,pre,a,a),kb=inn(m,t,pre,b,a);
            for(int k=0;k<=6;k++){
                if(k)write(a,y2);
                if(k>1&&k<6)continue;
                auto post=read();
                bool aa=check(m,t,post,a,y2),bb=check(m,t,post,b,y2),old=check(m,t,post,b,y0);
                double m2=margin(post,b),q=(1-pow(1-ka/32,k))*kb/ka;
                double err=dyn?0:abs(m2-mb-q*(1-ma));
                assert(err<1e-5);
                cout<<t.seed<<','<<t.L<<','<<arm<<','<<name<<','<<suffix<<','<<k<<','<<a<<','<<dep
                    <<','<<ctrl<<','<<ok<<','<<aa<<','<<bb<<','<<old<<','<<ma<<','<<mb<<','<<m2
                    <<','<<(dyn?0:q)<<','<<err<<'\n';
            }
            same(m,init.m,g);
            assert(controls(m,t)==ctrl);
            m.h[g]=saved;
        }
    }
}
int main(int argc,char**argv){
    assert(argc==3);setup();
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++){
        auto hist=history(s);
        for(int d:{0,1})for(char a:string("LT")){
            arm=a;Task t(s,d);auto init=initial(t);
            for(auto name:{"B","E2","E4","Q22"})assay(t,init,hist,name);
        }
    }
}


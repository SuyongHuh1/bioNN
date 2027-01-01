bool mixedLeak=false;
#include "protocol.hpp"

enum Rule{FIXED,MID,ADAPT,DELAY};
const string labels[]={"fixed","mid","adapt","lag"};
struct Local:Branch{
    Rule rule;
    float rate[4]{};
    explicit Local(Rule k):Branch(PULSE),rule(k){}
    void event(int p,int y){
        if(rule==FIXED){observe(p,y,0);return;}
        auto e=last[p]<0?Event{}:Event{p,last[p]!=y};
        last[p]=y;
        int k=rule==DELAY?4:0;
        Event prev=trace[k];
        for(int j=k;j>0;j--)trace[j]=trace[j-1];
        trace[0]=e;
        for(float& x:w)x*=2047.f/2048.f;
        if(e.p<0)return;
        if(prev.p>=0&&prev.p!=p){
            float& link=w[edge(p,prev.p)];
            if(rule==MID){
                int n=int(e.flip)+int(prev.flip);
                link+=n==2?1.75f:-float(n);
            }else{
                if(e.flip)link+=float(prev.flip)-rate[prev.p]-.125f;
                if(prev.flip)link+=float(e.flip)-rate[p]-.125f;
            }
        }
        if(rule!=MID)rate[p]+=(float(e.flip)-rate[p])/32.f;
    }
};
void update(Model&m,int g,const Visit&v,Local&l,int y){
    auto z=v.a.z;
    stepG(m,g,v,l,z,y);
    l.event(v.p,y);
}
struct Geometry{double mid,small,residual;};
Geometry geometry(Model&m,const Task&t){
    auto a=pass(m,t,0,false),b=pass(m,t,1,false);
    Arrived c{t.sym[0],{},true};
    for(int k=0;k<int(t.moves[0].size());k++){
        int op=k<2?int(SET_A):t.moves[0][k];int y=m.step(c.x,t.g[op],c.z);
        c.ok&=y==t.rule[op][c.x];c.x=y;
    }
    double u=0,v=0,w=0,middle=0,err=0;
    for(int d=0;d<48;d++){
        double x=double(a.z[d])-c.z[d],y=double(b.z[d])-c.z[d];
        double coef=mixedLeak?((d/4)%2?.75:.25):.5;
        u+=x*x;v+=y*y;w+=x*y;
        middle+=pow(y-.5*x,2);
        err=max(err,abs(y-coef*x));
    }
    if(a.ok&&b.ok&&c.ok)assert(err<1e-6);
    return {sqrt(middle),sqrt(max(0.,(u+v-hypot(u-v,2*w))*.5)),err};
}
void evaluate(const Task&t,Run r,int n,const vector<int>&h,const vector<int>&fast){
    Model&m=r.m;int g=t.g[CHANGE],y0=t.out[2],y2=t.out[3];
    Geometry geom{};
    if(n==3)geom=geometry(m,t);
    bool ctrl=n==3?control3(r,t):controls(m,t);
    Model init=m;
    Visit v[3]{};
    set<int> pulses;
    for(int i=0;i<n;i++){v[i]=arrive(m,t,i);pulses.insert(v[i].p);}
    for(int high:{0,1}){
        auto frames=timeline(t.seed,high?fast:h,n);
        auto trial=[&](Indices ix,int dep){
            auto&a=v[ix[0]];
            for(Rule kind:{FIXED,MID,ADAPT,DELAY}){
                Local l(kind);m.h[g]=init.h[g];
                for(auto&frame:frames)for(int j=0;j<n;j++){
                    int col=frame.order[j],bit=n==2&&col?2-dep:col;
                    update(m,g,v[ix[col]],l,symbol(t,frame.state,bit));
                }
                bool ready=true;
                for(int j=0;j<n;j++)ready&=full(m,t,v[j],l,y0);
                auto before=l.w;
                for(int k=0;k<6;k++)update(m,g,a,l,y2);
                same(m,init,g);
                bool changed=full(m,t,a,l,y2);
                auto emit=[&](const Visit&o,int coupled){
                    bool hit=full(m,t,o,l,y2),keep=full(m,t,o,l,y0);
                    bool flip=a.p!=o.p&&((before[l.edge(a.p,o.p)]>0)!=l.open(a.p,o.p));
                    cout<<t.seed<<','<<t.L<<','<<n<<','<<high<<','<<mixedLeak<<','<<labels[kind]
                        <<','<<ix[0]<<','<<ix[1]<<','<<coupled<<','<<ctrl<<','<<ready<<','<<changed
                        <<','<<hit<<','<<keep<<','<<l.open(a.p,o.p)<<','<<q6(l,a,o)<<','<<flip
                        <<','<<pulses.size()<<','<<geom.mid<<','<<geom.small<<','<<geom.residual<<'\n';
                };
                emit(v[ix[1]],dep);
                if(n==3)emit(v[ix[2]],0);
            }
        };
        if(n==2)for(int i:{0,1})for(int dep:{0,1})trial({i,1-i,2},dep);
        else{
            Indices ix{0,1,2};
            do{trial(ix,1);}while(next_permutation(ix.begin(),ix.end()));
        }
    }
}
int main(int argc,char**argv){
    assert(argc==3);setup();arm='L';
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++){
        auto h=history(s),fast=fastHistory(s);
        for(int d:{0,1})for(bool mix:{false,true}){
            mixedLeak=mix;
            Task t(s,d);auto r=initial(t);
            for(int n:{2,3})evaluate(t,r,n,h,fast);
        }
    }
}

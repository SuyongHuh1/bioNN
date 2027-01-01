// Only task orchestration and measurement. The previous L,T learners are unchanged.
char arm;
#include "knockout.hpp"
#include "task.hpp"
void monitor(const Vec&){}
void measureBase(Model&,const Task&,int){}
namespace bench {
bool common(Model&m,const Task&t){
    for(int j=0;j<5;j++)for(int x=0;x<4;x++){
        State z{};
        if(m.step(x,t.g[j],z)!=t.rule[j][x])return false;
    }
    return true;
}
Pair prefix(Model&m,const Task&t,string name){
    Pair p=pairAt(m,t,false);
    if(name=="D2"){
        for(int i:{0,1}){
            Arrived a{t.sym[0],{},true};
            for(size_t k=0;k<t.moves[i].size();k++){
                int x=a.x;
                a.x=m.step(x,t.g[t.moves[i][k]],a.z);
                a.ok&=a.x==t.truth[i][k+1];
                m.step(x,t.g[MERGE],a.z);
            }
            p[i]=a;
        }
    } else if(name!="B"){
        for(auto& a:p){
            int y=m.step(a.x,t.g[FORK],a.z);
            for(int j=0;j<name[1]-'0';j++)m.step(name=="C2"?a.x:y,t.g[MERGE],a.z);
        }
    }
    return p;
}
bool check(Model&m,const Task&t,const Pair&p,int i,int y,int op=CHANGE){
    if(!p[i].ok)return false;
    State z=p[i].z;
    if(m.step(p[i].x,t.g[op],z)!=y)return false;
    return probe(m,t,p,i,op,y,'N').all();
}
bool both(Model&m,const Task&t,const Pair&p,int y){
    return check(m,t,p,0,y)&&check(m,t,p,1,y);
}
void train(Run&r,const Task&t,const Pair&p,int side,int y,int n,char mode='N'){
    for(int j=0;j<n;j++){
        auto z=changed(p,side,mode);
        r.teach(p[side].x,t.g[CHANGE],y,z);
    }
}
double inn(Model&m,const Task&t,const Pair&p,int i,int j){
    return 1+dotp(feature(m,t.target,p[i].z),feature(m,t.target,p[j].z));
}
void same(const Model&a,const Model&b,int g){
    assert(a.base.W==b.base.W&&a.base.u==b.base.u);
    for(size_t i=0;i<a.base.m.size();i++)assert(equal(a.base.m[i].c,a.base.m[i].c+4,b.base.m[i].c));
    for(int k=0;k<7;k++)if(k!=g)assert(a.h[k].R==b.h[k].R&&a.h[k].b==b.h[k].b);
}
void prove(Model&m,const Task&t,const Pair&p,string name,const Model&origin){
    same(m,origin,t.g[CHANGE]);
    auto q=prefix(m,t,name);
    for(int j:{0,1})assert(q[j].x==p[j].x&&q[j].ok==p[j].ok&&q[j].z==p[j].z);
}
struct Trial{
    bool all=true,sameSide=true,otherSide=true,wx=true,wz=true,rx=true,rz=true,pre=true;
    double changed=0,retained=0;
};
struct Record{
    bool start=true,share=true,positive=true;
    double spill=0,alignment=0,diff=0,err=0,ratioErr=0,active=0,margin=0;
    int ties=0;
    Trial cold,warm;
    array<int,5> plain{1,1,1,1,1};
};
bool outcome(Model&m,const Task&t,Pair p,int i,int ynew,int ykeep,bool flip,bool erase=false){
    if(flip)swap(p[0].z,p[1].z);
    if(erase)p[0].z=p[1].z=State{};
    return check(m,t,p,i,ynew)&&check(m,t,p,1-i,ykeep);
}
void exceptions(Run& r,const Run&init,const Task&t,const Pair&p,const Head&h,
                string name,int source,int side,bool prior,bool warm,Record&rec){
    auto& m=r.m;auto& g=m.h[t.g[CHANGE]];
    auto& e=warm?rec.warm:rec.cold;
    int y1=t.out[0],y2=t.out[3];
    e.pre&=prior;
    for(char how:string("NXZ")){
        g=h;
        train(r,t,p,side,y2,6,how);
        if(how=='N'){
            prove(m,t,p,name,init.m);
            bool edited=check(m,t,p,side,y2),held=check(m,t,p,1-side,y1);
            bool ok=prior&&edited&&held;
            e.all&=ok;
            (source==side?e.sameSide:e.otherSide)&=ok;
            e.changed+=edited*.25;e.retained+=held*.25;
            e.rx&=prior&&outcome(m,t,p,1-side,y2,y1,true);
            e.rz&=prior&&outcome(m,t,p,side,y2,y1,false,true);
            if(!warm&&source==side&&prior){
                double a=gap(m,t,CHANGE,y2,y1,p[side].z);
                double b=gap(m,t,CHANGE,y2,y1,p[1-side].z);
                double k=inn(m,t,p,side,1-side)/inn(m,t,p,side,side);
                rec.ratioErr=max(rec.ratioErr,abs(b-k*a));
                rec.ties+=min(abs(a),abs(b))<1e-5;
                rec.margin+=.5*b;
            }
        }
        if(how=='X')e.wx&=prior&&outcome(m,t,p,1-side,y2,y1,false);
        if(how=='Z')e.wz&=prior&&outcome(m,t,p,side,y2,y1,false);
    }
}
Record test(const Run&init,const Task&t,string name){
    Run r=init; auto&m=r.m;
    auto& g=m.h[t.g[CHANGE]]; Head zero=g;
    assert(zero.R==Head{}.R && zero.b==Head{}.b);
    Pair p=prefix(m,t,name),q=pairAt(m,t,false);
    int y0=t.out[2],y1=t.out[0],y2=t.out[3];
    Record x;
    x.start=common(m,t)&&both(m,t,p,y0);
    for(int i:{0,1})x.start&=check(m,t,q,i,t.out[i],FORK);
    // These quantities are diagnostics. They do not enter step or teach.
    double k01=inn(m,t,p,0,1);
    x.alignment=k01/sqrt(inn(m,t,p,0,0)*inn(m,t,p,1,1));
    x.positive=k01>0;
    x.diff=distanceZ(p[0].z,p[1].z);
    for(int i:{0,1}){
        g=zero;
        int a=0,b=0;
        for(int n:{1,2,3,6,16}){
            train(r,t,p,i,y2,n-a);
            x.plain[b++]&=x.start&&outcome(m,t,p,i,y2,y0,false); a=n;
        }
        g=zero;
        train(r,t,p,i,y1,6);
        bool transfer=x.start&&both(m,t,p,y1);
        x.share&=transfer;
        double kii=inn(m,t,p,i,i);
        double coeff=(1-pow(1-kii/32,6))*k01/kii;
        x.spill+=coeff*.5;
        if(x.start){
            auto scoresB=scores(m,t.target,t.g[CHANGE],p[1-i].z);
            x.err=max(x.err,abs(scoresB[y1]-coeff));
        }
        for(int d=0;d<DIM;d++)x.active+=.5*(abs(g.R[y1][d])>1e-7);
        Head one=g;
        for(int j:{0,1})exceptions(r,init,t,p,one,name,i,j,transfer,false,x);
        g=one;
        for(int n=0;n<32;n++)for(int s:{i,1-i})train(r,t,p,s,y1,1);
        bool ready=transfer&&both(m,t,p,y1);
        Head two=g;
        for(int j:{0,1})exceptions(r,init,t,p,two,name,i,j,ready,true,x);
    }
    assert(!x.cold.wz&&!x.cold.rz&&!x.warm.wz&&!x.warm.rz);
    assert(x.err<1e-5&&x.ratioErr<1e-5);
    return x;
}
void emit(int seed,int d,string name,const Record&x){
    cout<<seed<<','<<d<<','<<arm<<','<<name<<','<<x.start<<','<<x.share<<','<<x.positive;
    for(double a:{x.spill,x.alignment,x.diff,x.active,x.err,x.ratioErr,x.margin})cout<<','<<a;
    cout<<','<<x.ties;
    for(auto a:x.plain)cout<<','<<a;
    for(auto& e:{x.cold,x.warm}){
        for(bool v:{e.pre,e.all,e.sameSide,e.otherSide,e.wx,e.wz,e.rx,e.rz})cout<<','<<v;
        cout<<','<<e.changed<<','<<e.retained;
    }
    cout<<'\n';
}
void setup(){
    gate='K';setMode(-2);
    int q=0;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
    assert(q==50);cout<<setprecision(11);
}
}
#ifndef EXTRA
int main(int argc,char**argv){
    using namespace bench;
    assert(argc==3);setup();
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1,2})for(char a:string("LT")){
        arm=a;Task t(s,d);Run r=initial(t);
        for(auto name:{"B","E1","E2","E4","C2","D2"})emit(s,d,name,test(r,t,name));
    }
}
#endif

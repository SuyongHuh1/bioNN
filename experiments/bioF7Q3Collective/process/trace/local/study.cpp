// Evaluation only. The agent's forward/learning methods are built separately.
char arm;
#if LOCAL
#include "contacts_model.hpp"
#else
#include "reference_model.hpp"
#endif
#include "task.hpp"

double largest;
void monitor(const Vec& f){
    largest=max(largest,(1.+dotp(f,f))/32.);
}
struct Basis{ double W=0,base=0,step=0,c=0; };
Basis history[3];
void measureBase(Model&m,const Task&t,int phase){
    Basis b;
    for(int j=0;j<5;j++)for(int i=0;i<4;i++){
        int answer=t.rule[j][i],g=t.g[j];
        auto& q=m.base.m[i*7+g]; int v=q.best(); float xx[4]; State z{};
        b.W+=m.base.said(i,g,xx)==answer;
        b.base+=m.base.ask(i,g)==answer;
        b.c+=v>=0&&q.c[v]>.2f;
        b.step+=m.step(i,g,z)==answer;
    }
    history[phase]=b;
}
bool ok(const Pair&p){return p[0].ok&&p[1].ok;}
bool complete(Model&m,const Task&t,const Pair&p,int i,int op,int y,char how='N'){
    if(!p[i].ok)return false;
    auto z=changed(p,i,how);
    if(m.step(p[i].x,t.g[op],z)!=y)return false;
    return probe(m,t,p,i,op,y,how).all();
}
bool bothF(Model&m,const Task&t,const Pair&p,bool flip=false,char how='N'){
    return complete(m,t,p,0,FORK,t.out[flip],how)&&complete(m,t,p,1,FORK,t.out[!flip],how);
}
bool oldG(Model&m,const Task&t,const Pair&p){
    return complete(m,t,p,0,CHANGE,t.out[2])&&complete(m,t,p,1,CHANGE,t.out[2]);
}
void invariant(const Model&a,const Model&b,int g){
    assert(a.base.u==b.base.u&&a.base.W==b.base.W);
    for(int v=0;v<7;v++)if(v!=g)assert(a.h[v].R==b.h[v].R&&a.h[v].b==b.h[v].b);
    for(int j=0;j<84;j++)assert(equal(a.base.m[j].c,a.base.m[j].c+4,b.base.m[j].c));
}
struct Effects{
    double self=0,cross=0,error=0;
};
struct Writer{
    Twin N,Z,X;
    Writer(Run&r):N(r),Z(r),X(r){}
    void apply(const Task&t,Pair p,bool single,bool loop,Effects&e){
        // Same observable value sequence in the two counterfactuals.
        mt19937 random(t.seed+(loop?35354:7901));
        int g=t.g[CHANGE];
        assert(N.left.m.h[g].R==Head{}.R && N.left.m.h[g].b==Head{}.b);
        int old=N.left.m.base.ask(t.target,g);
        for(int n=0;n<(single?6:640);n++){
            int first=random()%2;
            for(int side:{0,1})for(int s=0;s<(single?1:2);s++){
                // release.cpp uses first as the new flag, loop.cpp as its position.
                bool fresh=single||(loop?s==first:s!=first);
                int i=fresh?side:1-side, a=p[i].x, o=t.out[2+fresh];
                auto z=p[i].z,other=p[1-i].z;State empty{};
                N.at(side).teach(a,g,o,z);
                Z.at(side).teach(a,g,o,empty);
                X.at(side).teach(a,g,o,other);
                if(single && !n && !loop){
                    auto&m=N.at(side).m;
                    for(int j:{0,1}){
                        double diff=gap(m,t,CHANGE,t.out[3],t.out[2],p[j].z)
                                    -((old==t.out[3])-(old==t.out[2]));
                        (j==i?e.self:e.cross)+=diff/2;
                        if(LOCAL && arm!='Z'&&arm!='H'&&old==t.out[2]){
                            double theory=2.*(1+dotp(feature(m,a,p[i].z),feature(m,a,p[j].z)))/32.;
                            e.error=max(e.error,abs(diff-theory));assert(e.error<2e-6);
                        }
                    }
                }
            }
        }
        for(auto*u:{&N,&Z,&X})for(int i:{0,1})invariant(N.left.m,u->at(i).m,g);
    }
    void snapshot(int seed){
        for(auto*u:{&N,&Z,&X})for(int i:{0,1})age(u->at(i).m,seed);
    }
};
struct G{
    double normal=0,swapped=0,cut=0,legacy=0,legacyX=0,changed=0,held=0,alone=0,read0=0;
    void eval(Writer&w,const Task&t,const Pair&p,bool f,bool old,bool single,double unit,bool trainOK){
        if(!trainOK||!ok(p))return;
        bool a=true,b=true,c=true,d=true;
        for(int i:{0,1})for(int j:{0,1}){
            int y=t.out[2+(i==j)],reverse=t.out[2+(i!=j)];
            bool good=complete(w.N.at(i).m,t,p,j,CHANGE,y);
            a&=good;
            b&=complete(w.X.at(i).m,t,p,j,CHANGE,reverse);
            c&=complete(w.Z.at(i).m,t,p,j,CHANGE,y);
            d&=complete(w.N.at(i).m,t,p,j,CHANGE,y,'Z');
            (i==j?changed:held)+=good*unit/2;
        }
        assert(!c&&!d);
        alone+=a*unit;legacy+=(a&&f)*unit;legacyX+=(b&&f)*unit;
        if(f&&(!single||old)){
            normal+=a*unit;swapped+=b*unit;cut+=c*unit;read0+=d*unit;
        }
    }
};
struct Report{
    G i,r;
    double pre=0,f=0,x=0,z=0,opp=0,old=0,no=0,fixed=0,hit=0,dz=0,end=0;
    bool trainOK=false;
    void test(Model&m,Task&t,Pair p,bool useG,double unit,Writer&I,Writer&R){
        bool correct=bothF(m,t,p),orig=oldG(m,t,p);
        pre+=ok(p)*unit; f+=correct*unit; old+=orig*unit;
        opp+=bothF(m,t,p,true)*unit;
        dz+=distanceZ(p[0].z,p[1].z)*unit;
        for(int j:{0,1}){
            auto a=probe(m,t,p,j,FORK,t.out[j],'N');
            hit+=unit*a.branch/2;end+=unit*a.end/16;
        }
        if(useG){
            i.eval(I,t,p,correct,orig,true,unit,trainOK);
            r.eval(R,t,p,correct,orig,false,unit,trainOK);
        }
    }
};
void row(const Task&t,char prior,int d,int ab,Report&s,Effects e,Model&m){
    measureBase(m,t,2);
    auto b=history[2];double norm=0;
    for(int k=0;k<4*DIM;k++)norm+=double(m.base.u[k])*m.base.u[k]/4;
    cout<<arm<<','<<t.seed<<','<<prior<<','<<d<<','<<ab;
    for(double v:vector<double>{history[0].W/20,history[1].W/20,history[1].base/20,
           b.W/20,b.base/20,b.c/20,b.step/20,double(b.step==20),norm,s.pre,s.f,s.x,s.z,s.no,s.fixed,
           s.opp,s.old,s.hit,s.end,s.dz,double(s.trainOK),s.i.normal,s.i.swapped,s.i.cut,s.i.legacy,
           s.i.legacyX,s.i.changed,s.i.held,s.i.alone,s.r.normal,s.r.swapped,s.r.cut,s.r.alone,
           e.self,e.cross,e.self-e.cross,e.error,largest}){
        assert(isfinite(v));cout<<','<<v;
    }
    cout<<'\n';
}
void study(Task t,char prior,bool noise){
    largest=0;
    Run origin=initial(t);
    bool loop=prior!='S';
    auto cmds=makeCommands(t.seed,32);
    auto training=[&](Model&m){return loop?walkPair(m,t,cmds[0],'R'):pairAt(m,t,true);};
    Pair p=training(origin.m);
    bool ready=!loop||(ok(p)&&p[0].x==t.target&&p[1].x==t.target);
    Effects e;
    Writer I(origin),R(origin);
    I.apply(t,p,true,loop,e); R.apply(t,p,false,loop,e);
    for(auto* w:{&I,&R})for(auto* tw:{&w->N,&w->X,&w->Z})for(int side:{0,1}){
        auto& m=tw->at(side).m;
        invariant(origin.m,m,t.g[CHANGE]);
        auto fresh=training(m);
        for(int j:{0,1})assert(fresh[j].x==p[j].x&&fresh[j].ok==p[j].ok&&fresh[j].z==p[j].z);
    }
    for(int ab=0;ab<=int(noise);ab++){
        auto m=origin.m;
        if(ab){age(m,t.seed);I.snapshot(t.seed);R.snapshot(t.seed);}
        if(!loop){
            Report s;s.trainOK=true;
            auto paths=pairAt(m,t,false);
            s.test(m,t,paths,true,1,I,R);
            s.x=bothF(m,t,paths,true,'X');s.z=bothF(m,t,paths,false,'Z');
            assert(!s.z);
            row(t,prior,t.L,ab,s,e,m);
        }else for(int lag:{31,32}){
            auto tests=makeCommands(t.seed,lag);
            Report s;s.trainOK=ready;
            for(int j=0;j<8;j++){
                auto& cmd=tests[j];
                auto paths=walkPair(m,t,cmd,'R');
                s.test(m,t,paths,false,.125,I,R);
                s.z+=bothF(m,t,walkPair(m,t,cmd,'R','Z'))*.125;
                s.x+=bothF(m,t,walkPair(m,t,cmd,'R','X'),true)*.125;
                s.no+=bothF(m,t,walkPair(m,t,cmd,'P'))*.125;
                s.fixed+=bothF(m,t,walkPair(m,t,cmd,'Y'))*.125;
                if(lag==32&&j){
                    bool f=bothF(m,t,paths),old=oldG(m,t,paths);
                    s.i.eval(I,t,paths,f,old,true,1./7,ready);
                    s.r.eval(R,t,paths,f,old,false,1./7,ready);
                }
            }
            assert(!s.z);
            row(t,prior,lag,ab,s,e,m);
        }
    }
}
int main(int argc,char**argv){
    assert(argc==5);
    gate='K';setMode(-2);int q=0;
    while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
    assert(q==50);
    arm=argv[1][0];assert(string(LOCAL?"LFSCHZ":"ODK").find(arm)!=string::npos);
    cout<<setprecision(12);
    for(int seed=atoi(argv[2]);seed<atoi(argv[3]);seed++){
        for(int d:{0,1,2,4,8})study(Task(seed,d),'S',atoi(argv[4]));
        for(char prior:string("NAB"))study(world(seed+300,prior),prior,atoi(argv[4]));
    }
}

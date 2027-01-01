#define EXTRA
#include "select.cpp"
using namespace bench;
// All instrumentation below is outside the learner. No rank, label or other
// trajectory enters the normal pre-observation calls.
struct Drive{Arrived at;int q;};
Drive drive(Model&m,const Task&t,int i,string kind){
    auto a=pass(m,t,i,false);
    int n=kind[1]-'0',k=kind[0]=='E'?0:kind[2]-'0';
    int p=m.step(a.x,t.g[FORK],a.z);
    if(kind[0]=='C')p=a.x;
    auto pulse=[&](int y,int count){
        for(int j=0;j<count;j++)m.step(y,t.g[MERGE],a.z);
    };
    pulse(p,n);
    int q=-1;
    if(k){
        q=m.step(a.x,t.g[CHANGE],a.z);
        if(kind[0]=='B')q=m.base.ask(a.x,t.g[CHANGE]);
        if(kind[0]=='C')q=a.x;
        pulse(q,k);pulse(p,n);
    }
    return {a,q};
}
using V49=array<double,DIM+1>;
struct Log{
    vector<int> codes;
    vector<V49> h;
    void record(Model&m,const Drive&u){
        auto f=feature(m,u.at.x,u.at.z);
        V49 a{};copy(f.begin(),f.end(),a.begin());a[DIM]=1;
        codes.push_back(u.q);h.push_back(a);
    }
    // Numerical rank of the row vectors using reorthogonalized Gram-Schmidt.
    int rank(int first)const{
        vector<V49> basis;
        auto dot=[](const V49&a,const V49&b){return inner_product(a.begin(),a.end(),b.begin(),0.);};
        for(int i=first;i<int(h.size());i++){
            auto v=h[i];
            for(int n=0;n<2;n++)for(const auto&u:basis){
                double s=dot(v,u);for(int j=0;j<=DIM;j++)v[j]-=u[j]*s;
            }
            double a=sqrt(dot(v,v));
            if(a>1e-6){for(double&x:v)x/=a;basis.push_back(v);}
        }
        return basis.size();
    }
};
struct Result{
    bool ready=true,all=true,aligned=true,cross=true,sw=true,cut=true,rx=true,rz=true;
    double target=0,other=0,opp=0,ties=0,any=0;
    void print(){
        for(auto v:{ready,all,aligned,cross,sw,cut,rx,rz})cout<<','<<v;
        for(auto v:{target,other,opp,ties,any})cout<<','<<v;
    }
};
struct Summary{
    Result score[2][2];
    double transfer=0,start=0,rk=0,rk6=0,change=0,change6=0,endChange=0,initialChange=0,strict=0;
    bool transferAll=true;
    void print(){
        for(auto v:{start,transfer,double(transferAll),rk,rk6,change,change6,initialChange,endChange,strict})cout<<','<<v;
        for(auto &stage:score)for(auto& x:stage)x.print();
        cout<<'\n';
    }
};
struct Experiment{
    Run r;
    Model& m;
    const Task&t;
    string kind;
    Head& g;
    int y0,y1,y2;
    Experiment(const Run&init,const Task&task,string name,int rev):r(init),m(r.m),t(task),kind(name),
      g(m.h[t.g[CHANGE]]),y0(t.out[2]),y1(t.out[rev?3:0]),y2(t.out[rev?0:3]){}
    Pair now(){
        return {drive(m,t,0,kind).at,drive(m,t,1,kind).at};
    }
    void learn(int i,int value,char mode,Log* log=nullptr){
        Drive u=drive(m,t,mode=='X'?1-i:i,kind);
        if(log)log->record(m,u);
        if(mode=='Z')u.at.z.fill(0);
        r.teach(u.at.x,t.g[CHANGE],value,u.at.z);
    }
    void trial(int src,int j,bool before,bool warm,const Head&prior,const Log&priorLog,Summary& b){
        for(char mode:string("NXZ")){
            g=prior;
            Log v=priorLog;
            for(int n=1;n<=6;n++){
                bool measure=mode=='N'&&!warm&&src==j;
                learn(j,y2,mode,measure?&v:nullptr);
                if(n!=1&&n!=6)continue;
                auto p=now();
                auto& x=b.score[warm][n==6];
                if(mode=='X')x.sw&=before&&outcome(m,t,p,1-j,y2,y1,false);
                if(mode=='Z')x.cut&=before&&outcome(m,t,p,j,y2,y1,false);
                if(mode!='N')continue;
                x.ready&=before;
                bool update=check(m,t,p,j,y2),keep=check(m,t,p,1-j,y1);
                bool pass=before&&update&&keep;
                x.any+=.125*pass;
                x.target+=.125*update;x.other+=.125*keep;
                x.all&=pass;
                (src==j?x.aligned:x.cross)&=pass;
                x.rx&=before&&outcome(m,t,p,1-j,y2,y1,true);
                x.rz&=before&&outcome(m,t,p,j,y2,y1,false,true);
                double margin=gap(m,t,CHANGE,y2,y1,p[1-j].z);
                x.opp+=.125*(margin>0);
                x.ties+=.125*(abs(margin)<1e-5);
                if(n==6&&measure){
                    assert(v.h.size()==12);
                    int a=v.rank(0),f=v.rank(6);
                    b.rk+=a*.25;b.rk6+=f*.25;
                    b.change+=.25*(a>1);b.change6+=.25*(f>1);
                    b.endChange+=.25*(drive(m,t,j,kind).q!=v.codes.back());
                    b.strict+=.25*pass;
                }
            }
        }
    }
    void run(Summary& b){
        Head zero=g;assert(zero.R==Head{}.R&&zero.b==Head{}.b);
        auto p=pairAt(m,t,false);
        bool valid=common(m,t)&&both(m,t,now(),y0);
        for(int i:{0,1})valid&=check(m,t,p,i,t.out[i],FORK);
        b.start+=.5*valid;
        for(int src:{0,1}){
            g=zero;Log log;
            for(int k=0;k<6;k++)learn(src,y1,'N',&log);
            bool shared=valid&&both(m,t,now(),y1);
            b.initialChange+=.25*(drive(m,t,src,kind).q!=log.codes.back());
            b.transfer+=.25*shared;b.transferAll&=shared;
            Head general=g;
            for(int j:{0,1})trial(src,j,shared,false,general,log,b);
            g=general;
            for(int n=0;n<32;n++)for(int i:{src,1-src})learn(i,y1,'N');
            bool done=shared&&both(m,t,now(),y1);
            Head learned=g;
            for(int j:{0,1})trial(src,j,done,true,learned,log,b);
        }
    }
};
int main(int argc,char**argv){
    assert(argc==3);setup();
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1})for(char a:string("LT")){
        arm=a;Task t(s,d);Run r=initial(t);
        for(string k:{"Q22","Q12","Q42","Q24","B22","C22","E2"}){
            Summary stats;
            for(int rev:{0,1}){
                Experiment e(r,t,k,rev);e.run(stats);
                same(r.m,e.m,t.g[CHANGE]);
            }
            for(auto&stage:stats.score)for(auto&x:stage){
                assert(!x.cut&&!x.rz);
                assert(x.all==x.rx&&x.all==x.sw);
            }
            if(k[0]!='Q')assert(stats.rk==1&&stats.rk6==1);
            cout<<s<<','<<d<<','<<a<<','<<k;
            stats.print();
        }
    }
}

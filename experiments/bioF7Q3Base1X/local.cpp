#include "build/probe.hpp"
struct Boost{
    float gain;
    void input(int i,float& e,float& h){if(i>=384&&i<480)e*=gain;}
    void before(int,float,float,float,float,float,float){}
};
string check(const Circuit& c,const State& n,int seed,const Set& w,float gain){
    vector<int> fired;mt19937 gen(seed+991);string out;
    for(int r=0;r<5;r++)for(auto&e:w){
        State u=n;u.rng.seed(gen());
        for(int j=0;j<50;j++)c.step(u,0,false,fired);
        int cnt[2]={};Boost boost{gain};
        for(int t=0;t<22;t++){
            c.step(u,e.signal(t,false),false,fired,boost);
            if(t>=12)for(int i:fired)if(i>=384&&i<480)cnt[i/48-8]++;
        }
        int y=e.channels[2]-8,a=cnt[y],b=cnt[1-y];
        out+=a>b?'1':a<b?'0':a?'t':'s';
    }
    return out;
}
int main(int argc,char**argv){
    int seed=stoi(argv[1]);string table=argv[2];bool joint=string(argv[3])=="O";
    auto f=pairs(table,false),b=pairs(table,true),w=f;
    if(joint)w.insert(w.end(),b.begin(),b.end());
    Circuit c(seed);State s=c.initial;c.rho=stof(argv[4]);
    bool dead=false;
    try{train(c,s,seed,w);}catch(Burst&){dead=true;}
    double mass[2][20]={};
    for(int i=0;i<384;i++)for(int j=384;j<480;j++)
        mass[i/192][c.delay[i*N+j]]+=s.w[i*N+j];
    for(auto &side:mass)for(int k=1;k<20;k++)cout<<side[k]<<',';
    cout<<dead<<'\n';
    for(float gain:{1.f,1.7f,2.f}){
        if(gain!=1&&(!joint||c.rho!=1))continue;
        cout<<gain<<',';
        try{
            if(dead)throw Burst{};
            auto x=check(c,s,seed,f,gain);
            auto y=joint?check(c,s,seed,b,gain):"";
            cout<<x<<','<<y<<",0\n";
        }catch(Burst&){cout<<",,1\n";}
    }
}

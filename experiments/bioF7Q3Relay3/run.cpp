#include "build/tasks.hpp"
using Pulse=array<array<float,96>,33>;
struct Replay:Passive{
    const Pulse* donor=nullptr;
    int t=0;
    void input(int i,float& e,float&){if(donor&&i>=384&&i<480)e+=(*donor)[t][i-384];}
};
struct Trial{
    Pulse p{};
    uint64_t mask=0;
    char answer='s';
};
unsigned signal(const Episode&e,int t,int gap,bool teach){
    if(t<3)return 1u<<e.channels[0];
    if(t>=gap&&t<gap+3)return 1u<<e.channels[1];
    if(teach&&t>=gap+9&&t<gap+12)return 1u<<e.channels[2];
    return 0;
}
void learn(const Circuit& c,State& s,int seed,int gap,const Set& w){
    vector<int> fired,ids(16);iota(ids.begin(),ids.end(),0);
    mt19937 order(seed+714);
    for(int t=0;t<200;t++)c.step(s,0,true,fired);
    for(int r=0;r<120;r++){
        shuffle(ids.begin(),ids.end(),order);
        for(int id:ids){
            int length=gap+9+30+order()%60;
            for(int t=0;t<length;t++)c.step(s,signal(w[id],t,gap,true),true,fired);
        }
    }
}
void test(const Circuit& c,const State& s,unsigned seed,int gap,const Episode& e,
          Trial& a,bool record=false,const Pulse* donor=nullptr){
    State u=s;u.rng.seed(seed);vector<int> fired;
    for(int j=0;j<50;j++)c.step(u,0,false,fired);
    int count[2]={};Replay o;o.donor=donor;
    for(int t=0;t<gap+15;t++){
        o.t=t;c.step(u,signal(e,t,gap,false),false,fired,o);
        for(int i:fired){
            if(t>=gap&&t<gap+5&&i/48==e.channels[1])a.mask|=1ULL<<(i%48);
            if(t>=gap+5&&i>=384&&i<480)count[i/48-8]++;
            if(record&&i>=192&&i<384){
                int arrival=t+c.delay[i*N+384];
                if(arrival<gap+15)for(int j=0;j<96;j++)
                    a.p[arrival][j]+=s.w[i*N+384+j]*.5f;
            }
        }
    }
    int y=e.channels[2]-8,x=count[y],z=count[1-y];
    a.answer=x>z?'1':x<z?'0':x?'t':'s';
}
int main(int argc,char**argv)try{
    int seed=stoi(argv[1]),gap=stoi(argv[3]);string table=argv[2],arm=argv[4];
    Circuit c(seed);State s=c.initial;
    if(arm=="W"||arm=="D")c.amp=.7f;
    if(arm=="C"||arm=="D")c.rho=.5f;
    auto w=pairs(table,false);
    learn(c,s,seed,gap,w);
    State nob=s;
    for(int i=192;i<384;i++)fill_n(nob.w.begin()+i*N+384,96,0.f);
    mt19937 gen(seed+991);ostringstream out;out<<setprecision(12);
    for(int r=0;r<5;r++)for(int b=0;b<4;b++){
        unsigned noise=gen();Trial orig[4];
        for(int a=0;a<4;a++)test(c,s,noise,gap,w[4*a+b],orig[a],true);
        for(int a=0;a<4;a++){
            auto play=[&](const Pulse& p){
                Trial v;test(c,nob,noise,gap,w[4*a+b],v,false,&p);
                return v.answer;
            };
            auto &x=orig[a].p;
            char R=play(x);
            for(int d=0;d<4;d++)if(a!=d){
                auto &y=orig[d].p;
                Pulse T=x,P=x,J=x,E=x;
                double total=0,common=0,err=0;int both=0,one=0;
                for(int t=0;t<33;t++){
                    auto sum=[](const auto &v){return accumulate(v.begin(),v.end(),0.);};
                    double u=sum(x[t]),v=sum(y[t]);total+=u;
                    if(u>0&&v>0){
                        common+=u;both++;J[t]=y[t];
                        for(int i=0;i<96;i++){
                            T[t][i]=x[t][i]*(v/u);
                            P[t][i]=y[t][i]*(u/v);
                        }
                        err=max({err,abs(sum(T[t])/v-1),abs(sum(P[t])/u-1)});
                    }else if(u+v>0){one++;E[t]=y[t];}
                }
                out<<r<<','<<b<<','<<a<<','<<d<<','<<orig[a].answer<<','<<R<<','
                   <<play(T)<<','<<play(P)<<','<<play(J)<<','<<play(E)<<','<<play(y)<<','
                   <<total<<','<<common<<','<<both<<','<<one<<','<<err<<'\n';
            }
        }
    }
    cout<<out.str();
}catch(Burst&){cout<<"burst\n";}

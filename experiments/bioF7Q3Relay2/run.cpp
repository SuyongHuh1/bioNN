#include "build/tasks.hpp"
using Pulse=array<array<float,96>,33>;
struct Replay:Passive{
    const Pulse* donor=nullptr;
    int t=0;
    void input(int i,float& e,float&){if(donor&&i>=384&&i<480)e+=(*donor)[t][i-384];}
};
struct Trial{
    array<bitset<5>,192> spikes{}; Pulse rest{};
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
                if(t>=18&&t<=22)a.spikes[i-192].set(t-18);
                int arrival=t+c.delay[i*N+384];
                if(arrival<gap+15)for(int j=0;j<96;j++)
                    a.p[arrival][j]+=s.w[i*N+384+j]*.5f;
                if((t<18||t>22)&&arrival<33)for(int j=0;j<96;j++)a.rest[arrival][j]+=s.w[i*N+384+j]*.5f;
            }
        }
    }
    int y=e.channels[2]-8,x=count[y],z=count[1-y];
    a.answer=x>z?'1':x<z?'0':x?'t':'s';
}
using Spikes=array<bitset<5>,192>;
Pulse pulses(const Circuit& c,const State& s,const Spikes& x){
    Pulse p{};
    for(int i=0;i<192;i++)for(int k=0;k<5;k++)if(x[i][k]){
        int idx=(192+i)*N+384,t=18+k+c.delay[idx];
        if(t<33)for(int j=0;j<96;j++)p[t][j]+=s.w[idx+j]*.5f;
    }
    return p;
}
double mass(const Pulse& p){
    double v=0;for(auto &row:p)for(float a:row)v+=a;return v;
}
double match(Pulse& p,const Pulse& ref,bool time){
    double fallback=0;
    for(int i=0;i<(time?96:33);i++){
        double a=0,b=0;
        for(int j=0;j<(time?33:96);j++){
            int t=time?j:i,q=time?i:j;
            a+=ref[t][q];b+=p[t][q];
        }
        if(!b)fallback+=a;
        for(int j=0;j<(time?33:96);j++){
            int t=time?j:i,q=time?i:j;
            p[t][q]=b?p[t][q]*(a/b):ref[t][q];
        }
    }
    return fallback;
}
int main(int argc,char**argv)try{
    int seed=stoi(argv[1]);string table=argv[2],arm=argv[3];
    Circuit c(seed);State s=c.initial;
    if(arm=="W"||arm=="D")c.amp=.7f;
    if(arm=="C"||arm=="D")c.rho=.5f;
    auto w=pairs(table,false);
    learn(c,s,seed,18,w);
    State nob=s;
    for(int i=192;i<384;i++)fill_n(nob.w.begin()+i*N+384,96,0.f);
    mt19937 gen(seed+991),rng(seed+12017);ostringstream out;
    out<<setprecision(12);
    vector<int> groups[4][20];
    for(int i=0;i<192;i++)groups[i/48][c.delay[(192+i)*N+384]].push_back(i);
    for(int r=0;r<5;r++)for(int b=0;b<4;b++){
        unsigned noise=gen();
        for(int a=0;a<4;a++){
            auto &e=w[4*a+b];Trial n,base;
            test(c,s,noise,18,e,n,true);
            test(c,nob,noise,18,e,base,false,&n.p);
            auto x=n.spikes;auto ref=pulses(c,s,x);
            double total=mass(ref);
            int count=0;for(auto z:x)count+=z.count();
            for(int rep=0;rep<4;rep++){
                Spikes T=x,I=x,J=x;
                for(int i=0;i<192;i++){
                    array<int,5> ix{0,1,2,3,4};shuffle(ix.begin(),ix.end(),rng);
                    for(int k=0;k<5;k++)T[i][k]=x[i][ix[k]];
                    assert(T[i].count()==x[i].count());
                }
                for(int g=0;g<4;g++){
                    shuffle(I.begin()+g*48,I.begin()+g*48+48,rng);
                    for(auto &ids:groups[g]){
                        auto v=ids;shuffle(v.begin(),v.end(),rng);
                        for(size_t j=0;j<v.size();j++)J[ids[j]]=x[v[j]];
                    }
                    for(int k=0;k<5;k++){
                        int m=0,l=0;
                        for(int i=g*48;i<(g+1)*48;i++){m+=int(x[i][k])-I[i][k];l+=int(x[i][k])-J[i][k];}
                        assert(!m&&!l);
                    }
                }
                out<<r<<','<<b<<','<<a<<','<<rep<<','<<n.answer<<','<<base.answer<<','<<count<<','<<total;
                for(auto z:{&T,&I,&J}){
                    int moved=0;for(int i=0;i<192;i++)moved+=(x[i]&~(*z)[i]).count();
                    Pulse p=pulses(c,s,*z);
                    auto replay=[&](Pulse q){
                        for(int t=0;t<33;t++)for(int j=0;j<96;j++)q[t][j]+=n.rest[t][j];
                        Trial v;test(c,nob,noise,18,e,v,false,&q);return v.answer;
                    };
                    out<<','<<moved<<','<<mass(p)<<','<<replay(p);
                    if(z!=&J){
                        double back=match(p,ref,z==&T);
                        out<<','<<back<<','<<mass(p)<<','<<replay(p);
                    }
                }
                out<<'\n';
            }
        }
    }
    cout<<out.str();
}catch(Burst&){cout<<"burst\n";}

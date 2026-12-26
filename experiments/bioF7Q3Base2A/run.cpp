#include "build/tasks.hpp"
string test(const Circuit& c,const State& s,int seed,const Set& w){
    mt19937 gen(seed+991);vector<int> fired;string out;
    for(int r=0;r<5;r++)for(auto &e:w){
        State u=s;u.rng.seed(gen());
        for(int j=0;j<50;j++)c.step(u,0,false,fired);
        int cnt[2]={};
        for(int t=0;t<22;t++){
            c.step(u,e.signal(t,false),false,fired);
            if(t>=12)for(int i:fired)if(i>=384&&i<480)cnt[i/48-8]++;
        }
        int y=e.channels[2]-8,a=cnt[y],b=cnt[1-y];
        out+=a>b?'1':a<b?'0':a?'t':'s';
    }
    return out;
}
int main(int argc,char**argv){
    int seed=stoi(argv[1]);string table=argv[2];bool joint=string(argv[3])=="O";
    char arm=argv[4][0];
    Circuit c(seed);State s=c.initial;
    c.target=(arm=='B'||arm=='D')?2:1;
    c.rho=(arm=='C'||arm=='D')?.5f:1;
    auto f=pairs(table,false),b=pairs(table,true),w=f;
    if(joint)w.insert(w.end(),b.begin(),b.end());
    bool dead=false;
    try{train(c,s,seed,w);}catch(Burst&){dead=true;}
    vector<int> removed[3];
    mt19937 rng(seed+2718);
    if(joint)for(int i=0;i<384;i++){
        vector<int> v[2];
        for(int j=0;j<384;j++)if(i!=j&&c.connected[i*N+j])
            v[i/192==j/192].push_back(i*N+j);
        int size=min(v[0].size(),v[1].size());
        for(int k:{0,1}){
            shuffle(v[k].begin(),v[k].end(),rng);
            removed[k+1].insert(removed[k+1].end(),v[k].begin(),v[k].begin()+size);
        }
    }
    for(int k=0;k<=(joint?2:0);k++){
        State n=s;double mass=0;
        for(int i:removed[k]){mass+=n.w[i];n.w[i]=0;}
        cout<<k<<','<<removed[k].size()<<','<<setprecision(10)<<mass<<',';
        if(dead){cout<<",,train\n";continue;}
        try{
            auto x=test(c,n,seed,f);auto y=joint?test(c,n,seed,b):"";
            cout<<x<<','<<y<<",ok\n";
        }catch(Burst&){cout<<",,test\n";}
    }
}

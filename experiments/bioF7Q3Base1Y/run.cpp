#include "build/probe.hpp"
struct Watch:Passive {
    float peak[96];
    Watch(){fill_n(peak,96,-1e9f);}
    void before(int i,float,float,float,float v,float th,float){
        if(i>=384&&i<480)peak[i-384]=max(peak[i-384],v-th);
    }
};
using Mass=array<array<double,2>,96>;
Mass bands(const Circuit& c,const State& s){
    Mass m{};
    for(int p=0;p<384;p++){
        int d=c.delay[p*N+384],k=d>=14&&d<=18?0:d>=7&&d<=11?1:-1;
        if(k<0)continue;
        for(int i=0;i<96;i++)m[i][k^(p/192)]+=s.w[p*N+384+i];
    }
    return m;
}
struct Data{
    int act[3]={};
    double pre[2]={},delta[2]={},margin[2]={},hits[2]={};
} dataY[96][2];
int main(int argc,char**argv)try{
    int seed=stoi(argv[1]);string table=argv[2];bool joint=string(argv[3])=="O";
    auto f=pairs(table,false),b=pairs(table,true),w=f;
    if(joint)w.insert(w.end(),b.begin(),b.end());
    Circuit c(seed);State s=c.initial;c.rho=stof(argv[4]);
    mt19937 order(seed+714);Mass mid{},last{};
    vector<int> fired,ids(w.size());iota(ids.begin(),ids.end(),0);
    for(int j=0;j<200;j++)c.step(s,0,true,fired);
    for(int r=0;r<120;r++){
        shuffle(ids.begin(),ids.end(),order);
        if(r==100)last=bands(c,s);
        for(int id:ids){
            auto &e=w[id];int y=e.channels[2],q=id/16;
            int length=46+order()%60;
            for(int t=0;t<length;t++){
                c.step(s,e.signal(t,true),true,fired);
                if(r>=100&&t>=12&&t<=21)for(int j:fired)
                    if(j/48==y)dataY[j-384][q].act[(t>=16)+(t>=19)]++;
            }
            if(r>=100){
                auto now=bands(c,s);
                for(int i=(y-8)*48;i<(y-7)*48;i++)for(int k:{0,1}){
                    auto &a=dataY[i][q];
                    a.pre[k]+=last[i][k^q];a.delta[k]+=now[i][k^q]-last[i][k^q];
                }
                last=now;
            }
        }
        if(r==59)mid=bands(c,s);
    }
    string score[2];
    for(int q=0;q<=joint;q++){
        mt19937 gen(seed+991);
        for(int r=0;r<5;r++)for(auto&e:(q?b:f)){
            State u=s;u.rng.seed(gen());
            for(int j=0;j<50;j++)c.step(u,0,false,fired);
            int hits[96]={},cnt[2]={},y=e.channels[2]-8;
            Watch obs;
            for(int t=0;t<12;t++)c.step(u,e.signal(t,false),false,fired);
            for(int t=12;t<22;t++){
                c.step(u,e.signal(t,false),false,fired,obs);
                for(int j:fired)if(j>=384&&j<480){hits[j-384]++;cnt[j/48-8]++;}
            }
            for(int i=0;i<96;i++){
                auto &a=dataY[i][q];int other=(i/48!=y);
                a.margin[other]+=obs.peak[i]/40.;
                a.hits[other]+=(hits[i]>0)/40.;
            }
            int x=cnt[y],z=cnt[1-y];score[q]+=x>z?'1':x<z?'0':x?'t':'s';
        }
    }
    cout<<score[0]<<','<<score[1]<<'\n'<<setprecision(10);
    for(int i=0;i<96;i++){
        cout<<384+i<<','<<mid[i][0]<<','<<mid[i][1]<<','<<last[i][0]<<','<<last[i][1];
        for(int q=0;q<=joint;q++){
            auto &a=dataY[i][q];
            for(int x:a.act)cout<<','<<x;
            for(auto v:{a.pre,a.delta,a.margin,a.hits})for(int k:{0,1})cout<<','<<v[k];
        }
        cout<<'\n';
    }
}catch(Burst&){cout<<"burst\n";}

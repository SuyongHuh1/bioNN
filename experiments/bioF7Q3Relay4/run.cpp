#include "build/tasks.hpp"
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
int main(int argc,char**argv){
    int seed=stoi(argv[1]);string table=argv[2];
    Circuit c(seed);c.rho=.5f;
    auto w=pairs(table,false);
    auto test=[&](const State&s,string label,double err=0){
        mt19937 gen(seed+991);string ans;
        try{
            for(int r=0;r<5;r++)for(int b=0;b<4;b++){
                unsigned noise=gen();
                for(int a=0;a<4;a++){
                    auto &e=w[4*a+b];State u=s;u.rng.seed(noise);
                    vector<int> fired;int count[2]={};
                    for(int t=-50;t<33;t++){
                        c.step(u,t<0?0:signal(e,t,18,false),false,fired);
                        if(t>=23)for(int i:fired)if(i>=384&&i<480)count[i/48-8]++;
                    }
                    int y=e.channels[2]-8,x=count[y],z=count[1-y];
                    ans+=x>z?'1':x<z?'0':x?'t':'s';
                }
            }
        }catch(Burst&){ans="burst";}
        cout<<seed<<','<<table<<','<<label<<','<<setprecision(12)<<err<<','<<ans<<endl;
    };
    State full,zero=c.initial;
    for(int arm:{3,0,1,2,4,5,6}){
        c.flags=arm%4;c.pay=arm>=4;
        string label=(c.pay?"P":"F")+bitset<2>(c.flags).to_string();
        State s=c.initial;
        try{learn(c,s,seed,18,w);}
        catch(Burst&){cout<<seed<<','<<table<<','<<label<<",0,burst"<<endl;continue;}
        if(!c.pay)for(int i=0;i<N;i++)for(int j=0;j<N;j++)
            if(!c.allow(i,j))assert(s.w[i*N+j]==c.initial.w[i*N+j]);
        test(s,label);
        if(arm==3)full=s;
        if(!arm)zero=s;
    }
    if(!full.tick)return 0;
    for(char op:string("RMS"))for(int k:{2,1,3}){
        if(k==3&&op=='S')continue;
        State s=full;double err=0;
        mt19937 gen(seed+1301+k);
        for(int i=0;i<384;i++){
            bool front=i<192;
            if(!(k&(front?2:1)))continue;
            vector<int> ids;
            for(int j=front?192:384;j<(front?384:480);j++)
                if(c.connected[i*N+j])ids.push_back(i*N+j);
            auto sum=[&](){double v=0;for(int j:ids)v+=s.w[j];return v;};
            double orig=sum();
            if(op=='S'){
                auto idx=ids;shuffle(idx.begin(),idx.end(),gen);
                for(size_t j=0;j<ids.size();j++)s.w[ids[j]]=full.w[idx[j]];
            }else{
                for(int j:ids)s.w[j]=zero.w[j];
                if(op=='M'){
                    double factor=orig/sum();
                    for(int j:ids)s.w[j]*=factor;
                }
            }
            if(op!='R')err=max(err,abs(sum()-orig)/max(orig,1e-300));
        }
        test(s,string(1,op)+bitset<2>(k).to_string(),err);
    }
}

#include "observer.hpp"
int main(int argc,char**argv){
    int seed=stoi(argv[1]);string task=argv[2],table=argv[3];
    Circuit c(seed);State n=c.initial;
    auto f=pairs(table,false),b=pairs(table,true);
    if(task=="S120")for(auto &e:b)e.channels[2]^=1;
    bool both=task[0]!='F';
    Set w=f;if(both)w.insert(w.end(),b.begin(),b.end());
    vector<int> ids(w.size()),fired;iota(ids.begin(),ids.end(),0);
    mt19937 order(seed+714);
    bool dead=false;
    try{
        for(int i=0;i<200;i++)c.step(n,0,true,fired);
        for(int r=0;r<stoi(task.substr(1));r++){
            shuffle(ids.begin(),ids.end(),order);
            for(int j:ids){
                int length=46+order()%60;
                for(int t=0;t<length;t++)c.step(n,w[j].signal(t,true),true,fired);
            }
        }
    }catch(Burst&){dead=true;}
    double input=accumulate(n.adapt.begin(),n.adapt.begin()+384,0.)/384;
    double output=accumulate(n.adapt.begin()+384,n.adapt.begin()+480,0.)/96;
    auto check=[&](string label,const State& q,string how){
        cout<<seed<<','<<task<<','<<table<<','<<label<<','<<input<<','<<output<<',';
        try{
            if(dead)throw Burst{};
            string x=probe(c,q,f,seed,how,false).bits;
            string y=both?probe(c,q,b,seed,how,false).bits:"";
            cout<<x<<','<<y<<",0\n";
        }catch(Burst&){cout<<",,1\n";}
    };
    check("base",n,"base");
    if(task=="O120")check("gain",n,"gain");
    if(task=="F120"){
        check("quiet",n,"quiet");check("zero",n,"weights");
        State perm=n,avg=n;mt19937 rg(seed+563);
        for(int i=0;i<=480;i+=48){
            int end=i==480?N:i+48;
            shuffle(perm.adapt.begin()+i,perm.adapt.begin()+end,rg);
            float m=accumulate(n.adapt.begin()+i,n.adapt.begin()+end,0.)/(end-i);
            fill(avg.adapt.begin()+i,avg.adapt.begin()+end,m);
        }
        check("perm",perm,"quiet");check("avg",avg,"quiet");
    }
}

#ifdef RBRANCH
#include "../bioF7S1/model.hpp"
#else
#include "build/model.hpp"
using namespace base1;
#endif
int main(int argc,char**argv)try{
    int seed=stoi(argv[1]);string table=argv[2],arm=argv[3];
#ifdef RBRANCH
    ifstream opt("../bioF7S1/dev/r10.txt");string key;double value;
    while(opt>>key>>value)P[key]=value;
    assert(P["SC"]==4.2);
    P["DM"]=arm=="R26"?26:19;P["DLY"]=0;
    if(arm=="R0")P["EP"]=0;
    Net c(seed,10,{0,0,0,0,0,0,0,0,1,1});State s=c.s0;
#else
    Circuit c(seed);c.rho=.5;c.ep=arm=="QP";State s=c.initial;
#endif
    auto sig=[&](int id,int t,bool teach)->unsigned{
        if(t<3)return 1u<<(id/4);
        if(t>=18&&t<21)return 1u<<(4+id%4);
        if(teach&&t>=27&&t<30)return 1u<<(8+table[id]-'0');
        return 0;
    };
    vector<int> f,ids(16);iota(ids.begin(),ids.end(),0);mt19937 order(seed+714);
    for(int t=0;t<200;t++)c.step(s,0,true,f);
    for(int r=0;r<120;r++){
        shuffle(ids.begin(),ids.end(),order);
        for(int id:ids){
            int length=57+order()%60;
            for(int t=0;t<length;t++)c.step(s,sig(id,t,true),true,f);
        }
    }
    for(int gap:{100,60,250}){
        if(seed<385000&&gap!=100)continue;
        State u=s;
#ifdef RBRANCH
        u.g.seed(seed+991);auto &ad=u.ad;
#else
        u.rng.seed(seed+991);auto &ad=u.adapt;
#endif
        mt19937 g(seed+1414);iota(ids.begin(),ids.end(),0);
        for(int r=1;r<=40;r++){
            shuffle(ids.begin(),ids.end(),g);string ans;int outside=0,inside=0;
            for(int id:ids){
                int ct[2]={};
                for(int t=0;t<gap;t++){
                    c.step(u,sig(id,t,false),false,f);
                    for(int i:f)if(i>=384&&i<480){
                        if(t>=23&&t<33){ct[i/48-8]++;inside++;}else outside++;
                    }
                }
                int y=table[id]-'0';
                ans+=ct[y]>ct[1-y]?'1':ct[y]<ct[1-y]?'0':ct[y]?'t':'s';
            }
            cout<<gap<<" "<<r<<" "<<ans<<" "<<outside<<" "<<inside<<" "<<setprecision(10)<<accumulate(ad.begin()+384,ad.begin()+480,0.)/96<<"\n";
        }
    }
}catch(Burst&){cout<<"burst\n";}

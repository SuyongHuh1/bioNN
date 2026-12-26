#pragma once
#include "model.hpp"
using namespace base1;
struct Episode {
    vector<int> channels;
    unsigned signal(int t,bool train)const{
        int k=0;
        for(int c:channels){
            int start=channels.size()==5?9*k:(k==0?0:k==1?7:16);
            if(!train&&k==(channels.size()==5?1:2))break;
            if(t>=start&&t<start+3)return 1u<<c;
            k++;
        }
        return 0;
    }
};
using Set=vector<Episode>;
Set pairs(string table,bool reverse){
    Set v;
    for(int a=0;a<4;a++)for(int b=0;b<4;b++){
        int y=8+((table[4*a+b]-'0')^reverse);
        v.push_back({{reverse?4+b:a,reverse?a:4+b,y}});
    }
    return v;
}
void train(const Circuit& c,State& s,int seed,const Set& w){
    mt19937 order(seed+714);
    vector<int> fired,ids(w.size());iota(ids.begin(),ids.end(),0);
    for(int j=0;j<200;j++)c.step(s,0,true,fired);
    for(int r=0;r<120;r++){
        shuffle(ids.begin(),ids.end(),order);
        for(int b:ids){
            int length=(w[b].channels.size()==5?36:16)+30+order()%60;
            for(int t=0;t<length;t++)c.step(s,w[b].signal(t,true),true,fired);
        }
    }
}

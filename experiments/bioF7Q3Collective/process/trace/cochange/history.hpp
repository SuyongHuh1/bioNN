#pragma once
#define EXTRA
#include "../selective/select.cpp"
using namespace bench;

// The itinerary belongs to the environment. Only one observed output is
// delivered per visit. No trajectory code or pair type goes to Model.
vector<int> history(int seed){
    mt19937 gen(seed+190721);
    vector<int> adj[8], stack{0}, path;
    int n[4]={11,1,1,3}, left[8][8]{};
    for(int v=0;v<8;v++){
        for(int mask=0;mask<8;mask++){
            int k=n[mask&3]*(mask&4?1:3);
            left[v][mask]=k;
            adj[v].insert(adj[v].end(),k,v^mask);
        }
        shuffle(adj[v].begin(),adj[v].end(),gen);
    }
    while(!stack.empty()){
        int v=stack.back();
        if(adj[v].empty()){path.push_back(v);stack.pop_back();}
        else{stack.push_back(adj[v].back());adj[v].pop_back();}
    }
    reverse(path.begin(),path.end());
    assert(path.size()==513 && path.front()==0 && path.back()==0);
    for(int i=1;i<=512;i++)assert(--left[path[i-1]][path[i-1]^path[i]]>=0);
    for(int b:{1,2}){
        int freq[4]{},changes[4]{},trans[2][4]{};
        auto paircode=[b](int v){return (v&1)+2*((v>>b)&1);};
        for(int i=1;i<=512;i++){
            int u=paircode(path[i-1]),v=paircode(path[i]);
            freq[v]++;changes[u^v]++;
            for(int j:{0,1})trans[j][2*((u>>j)&1)+((v>>j)&1)]++;
        }
        for(int a:freq)assert(a==128);
        for(auto& row:trans)for(int j=0;j<4;j++)assert(row[j]==(j==0||j==3?192:64));
        assert(changes[3]==(b==1?96:32));
    }
    return path;
}
bool controls(Model&m,const Task&t){
    auto q=pairAt(m,t,false);
    return common(m,t)&&check(m,t,q,0,t.out[0],FORK)&&check(m,t,q,1,t.out[1],FORK);
}
int symbol(const Task&t,int v,int bit){return t.out[((v>>bit)&1)?0:2];}


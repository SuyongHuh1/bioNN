#pragma once
#include "learning.hpp" // unchanged code extracted from ../cochange/rate.cpp

namespace study{
using Paths=array<Visit,3>;
using Triplet=array<double,3>;

// Environment only. The stimulus to the learner is one visit and one G observation.
bool related(bool chain,int i,int j){
    if(i>j)swap(i,j);
    return (i==0&&j==1)||(chain&&i==1&&j==2);
}
vector<int> itinerary(int seed,bool chain){
    mt19937 gen(seed+190721);
    int pathN[]={16,8,0,8,8,0,8,16},pairN[]={12,4,4,12,12,4,4,12};
    vector<int> adj[8],stack{0},path;
    int left[8][8]{};
    for(int i=0;i<8;i++){
        for(int j=0;j<8;j++){
            left[i][j]=chain?pathN[j]:pairN[j];
            adj[i].insert(adj[i].end(),left[i][j],i^j);
        }
        shuffle(adj[i].begin(),adj[i].end(),gen);
    }
    while(!stack.empty()){
        int i=stack.back();
        if(adj[i].empty()){path.push_back(i);stack.pop_back();}
        else{stack.push_back(adj[i].back());adj[i].pop_back();}
    }
    reverse(path.begin(),path.end());
    assert(path.size()==513&&path[0]==0&&path.back()==0);
    int arrival[8]{},both[3][3]{},match[3][3]{},trans[3][4]{};
    for(int k=1;k<=512;k++){
        int u=path[k-1],v=path[k],e=u^v;arrival[v]++;
        assert(--left[u][e]>=0);
        for(int i=0;i<3;i++){
            trans[i][((u>>i)&1)*2+((v>>i)&1)]++;
            for(int j=i+1;j<3;j++){
                both[i][j]+=(e>>i)&(e>>j)&1;
                match[i][j]+=!(((v>>i)^(v>>j))&1);
            }
        }
    }
    for(int a:arrival)assert(a==64);
    for(auto& row:trans)for(int c:row)assert(c==128);
    for(int i=0;i<3;i++)for(int j=i+1;j<3;j++)
        assert(match[i][j]==256&&both[i][j]==(related(chain,i,j)?192:128));
    return path;
}
Run start(const Task&t,bool distinct,bool&ctrl){
    Task base=t;
    // initial() uses out[0,1] for F and out[2] for G. Preserve the G default.
    if(!distinct)base.out[1]=base.out[0];
    auto r=initial(base);
    Task onlyF=base;
    // control3() now sees three identical F observations in the same arm.
    if(!distinct)onlyF.out[2]=onlyF.out[0];
    ctrl=control3(r,onlyF);
    assert(r.m.base.ask(t.target,t.g[CHANGE])==t.out[2]);
    return r;
}
int nPulse(const Paths&v){
    set<int> a;for(auto& vi:v)a.insert(vi.p);return a.size();
}
int nPatterns(const Paths&v,const Local&l){
    set<State> a;
    for(auto& vi:v)a.insert(l.input(vi.p,vi.f));
    return a.size();
}
int topology(const Paths&v,const Local&l){
    if(nPulse(v)!=3||l.mode==PLAIN)return -1;
    int mask=0;
    // low to high bit: 01,12,20
    for(int i=0;i<3;i++)if(l.open(v[i].p,v[(i+1)%3].p))mask|=1<<i;
    return mask;
}
double margin(Model&m,int g,const Visit&v,const Local&l,int y,int old){
    auto f=l.input(v.p,v.f);
    auto& h=m.h[g];auto a=h.b;a[m.base.ask(v.a.x,g)]++;
    for(int i=0;i<4;i++)a[i]+=inner_product(f.begin(),f.end(),h.R[i].begin(),0.f);
    return double(a[y])-a[old];
}
void learnFrames(Model&m,const Task&t,Local&l,const Paths&v,const vector<Frame>&frames){
    for(auto&frame:frames)for(int j:frame.order)
        update(m,t.g[CHANGE],v[j],l,symbol(t,frame.state^7,j));
}
}


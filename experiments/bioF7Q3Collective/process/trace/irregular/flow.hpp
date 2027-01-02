#pragma once
#include "context.hpp"
namespace flow{
using namespace audit;
const Indices lowMidHigh[]={{2,1,0},{1,0,2},{1,0,2},{1,0,2}};
constexpr double a[]={1./3,1./3,4./3,.25},b[]={3,3,4,.75};
using D3=array<double,3>;
using Streams=vector<int>;
enum Law{IDLE,IID,BURST,SKEW,MIX,FOUR,LESSL,LESSM,LESSH};
constexpr const char* laws[]={"idle","iid","burst","skew","mix","four","lessL","lessM","lessH"};
// Pseudorandom future environment only. No readout, source, label, or success
// is consulted. Three calibration distributions are not primary conditions.
Streams sample(int s,int n,Mix mix,Law law,int offset=0){
    mt19937 rng(s+310035+offset),assign(s+260717);
    D3 prob{1./3,1./3,1./3};
    if(law==SKEW||law==MIX){
        prob={.1,.3,.6};shuffle(prob.begin(),prob.end(),assign);
    }else if(law>=LESSL){
        prob.fill(.4);prob[lowMidHigh[mix][law-LESSL]]=.2;
    }
    Streams q;
    for(int i=0;i<n;i++){
        double u=rng()/4294967296.,v=rng()/4294967296.;
        int j=u<prob[0]?0:(u<prob[0]+prob[1]?1:2);
        if(law==IDLE)j=-1;
        if(law==FOUR)j=int(4*u);
        if(i&&(law==BURST||law==MIX)&&v<.85)j=q.back();
        q.push_back(j);
    }
    return q;
}
void visit(D3&w,int j){
    for(int k=0;k<3;k++)w[k]+=(double(k==j)-w[k])/32;
}
bool predicted(Mix mix,D3 w){
    auto i=lowMidHigh[mix];double h=w[i[2]],l=w[i[0]];
    return a[mix]*l<h&&h<b[mix]*l;
}
bool unique3(Indices p){return p[0]!=p[1]&&p[0]!=p[2]&&p[1]!=p[2];}
}


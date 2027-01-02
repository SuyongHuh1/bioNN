#pragma once
#include <bits/stdc++.h>
using namespace std;
inline vector<int> itinerary(int seed){
    mt19937 gen(seed+190721);int pathN[]={16,8,0,8,8,0,8,16};
    vector<int> adj[8],stack{0},path;
    for(int i=0;i<8;i++){for(int j=0;j<8;j++)adj[i].insert(adj[i].end(),pathN[j],i^j);shuffle(adj[i].begin(),adj[i].end(),gen);}
    while(!stack.empty()){int i=stack.back();if(adj[i].empty()){path.push_back(i);stack.pop_back();}else{stack.push_back(adj[i].back());adj[i].pop_back();}}
    reverse(path.begin(),path.end());return path;}
struct S{vector<int>x;vector<int>w;}; // path, latent word
inline const char* en[]={"grid","iid","both","skew","burst","mix","clock"};
inline S make(int s,int env){
      auto st=itinerary(500000+s);mt19937 g(900000+s);auto U=[&]{return g()/4294967296.;};
      vector<int>h(513);for(int i=0;i<513;i++){h[i]=i;if((env==2||env==6)&&i%2)h[i]=i-1+2*(g()%2);}
      S o;o.x.resize(1635);o.w.assign(1635,7);int pm[3]={0,1,2};shuffle(pm,pm+3,g);double pr[3]={1/3.,1/3.,1/3.};
      if(env==3||env==5){pr[pm[0]]=.1;pr[pm[1]]=.3;pr[pm[2]]=.6;}
      for(int k=0;k<1635;k++){ if(k<1539)o.w[k]=st[h[k/3]]; if(env==0||env==6){if(k%3==0)shuffle(pm,pm+3,g);o.x[k]=pm[k%3];continue;}
        if(env>=4&&env<6&&k&&U()<.85){o.x[k]=o.x[k-1];continue;} double u=U();o.x[k]=u<pr[0]?0:u<pr[0]+pr[1]?1:2;}
      return o;}
inline int E(int a,int b){return a+b-1;}

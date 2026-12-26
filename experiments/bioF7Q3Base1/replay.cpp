#include "probe.hpp"
int main(){
    int seed=374000;
    Circuit c(seed);State n=c.initial;auto w=pairs("0101101001011010",false);
    train(c,n,seed,w);
    mt19937 test(seed+991);vector<int> f;string bits;
    int hits[96][16]={};
    for(int r=0;r<5;r++)for(int j=0;j<16;j++){
        State s=n;s.rng.seed(test());
        for(int t=0;t<50;t++)c.step(s,0,false,f);
        int out[2]={};
        for(int t=0;t<36;t++){
            Probe p;c.step(s,w[j].signal(t,false),false,f,p);
            for(int i:f)if(i>=384&&i<480&&t<22){
                hits[i-384][j]++;
                if(t>=12)out[i/48-8]++;
            }
        }
        int a=w[j].channels.back()-8;
        bits+=out[a]>out[1-a]?'1':out[a]<out[1-a]?'0':out[a]?'t':'s';
    }
    int own=0,wrong=0,active=0;
    for(int i=0;i<96;i++){
        bool hit=false;for(int j=0;j<16;j++)if(hits[i][j]>=5){
            hit=true;(w[j].channels.back()==8+i/48?own:wrong)++;
        }
        active+=hit;
    }
    cout<<bits<<" "<<active<<" "<<own<<" "<<wrong<<endl;
}

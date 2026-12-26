#pragma once
#include <bits/stdc++.h>
namespace base1 {
using namespace std;
constexpr int N=580, I=120, width=48, ring=64;
constexpr float threshold=1.351f;
struct Burst{};
struct Off{bool adapt=0,fatigue=0,slow=0,fast=0,pay=0,noise=0,leak=0,sparse=0,spare=0,direct=0;}; inline Off off;
struct State {
    vector<float> w,v,fatigue,adapt,buf,iv,ib;
    vector<uint64_t> history;
    mt19937 rng;
    int tick=0;
    float slow=0;
    double ema=0;
    State():w(N*N),v(N),fatigue(N),adapt(N),buf(ring*N),iv(I),ib(ring*I),history(N){}
};
// 기준 회로의 기본 경로에는 외부 관찰이나 개입이 없다.
struct Passive {
    void input(int,float&,float&) {}
    void before(int,float,float,float,float,float,float) {}
};
struct Circuit {
    vector<unsigned char> delay,connected;
    vector<float> leak,inh;
    float trace[64];
    State initial;
    explicit Circuit(int seed,int stride=37):delay(N*N),connected(N*N,1),leak(N),inh(N*I){
        auto &g=initial.rng;
        g.seed(seed*977+5);
        for(int t=0;t<64;t++)trace[t]=exp(-t/1.815f);
        for(auto &w:initial.w)w=.03523f*2*uniform(g);
        for(auto &d:delay)d=1+g()%19;
        for(int i=0;i<N;i++){
            initial.w[i*N+i]=0;
            leak[i]=exp(-1/(6.*pow(6.68/6.,off.leak?(uniform(g),.5f):uniform(g))));
            if(stride)fill_n(delay.begin()+i*N,N,1+((stride*i)%N)%19);
        }
        for(float &w:inh)w=2*uniform(g);
        mt19937 mask(seed*31+7);
        for(int j=0;j<N*N;j++){int p=j/N,q=j%N;bool in=p<384||p>=480,out=q>=384&&q<480;if((uniform(mask)>=.7865f&&!off.sparse)||(off.direct&&!(in&&out))||(off.spare&&(p>=480||q>=480))){
            connected[j]=0;initial.w[j]=0;
        }}
    }
    static float uniform(mt19937& g){return g()/4294967296.f;}
    // 외부 입력은 비트별 채널의 발화 자극이다. 정답과 과제 정보는 받지 않는다.
    template<class Observer>
    void step(State& s,unsigned external,bool learn,vector<int>& fired,Observer& observer) const {
        int slot=s.tick%ring;
        float fast=0;
        for(int k=0;k<I;k++){
            float &arr=s.ib[slot*I+k];
            s.iv[k]=s.iv[k]*.6f+arr;arr=0;
            if(s.iv[k]>=6){s.iv[k]=0;fast+=off.fast?0:1.156f;}
        }
        fired.clear();
        s.slow*=float(exp(-1./65.49));
        for(int i=0;i<N;i++){
            s.history[i]<<=1;
            float exc=s.buf[slot*N+i],inhib=fast;
            s.buf[slot*N+i]=0;
            observer.input(i,exc,inhib);
            float prev=s.v[i]*leak[i];
            s.v[i]=prev+exc-inhib+(off.noise?0:.02f)*(2*uniform(s.rng)-1)*2;
            if(s.v[i]<-threshold)s.v[i]=-threshold;
            if((external>>(i/width))&1)s.v[i]+=threshold*.9f*(.5f+uniform(s.rng));
            s.fatigue[i]*=float(exp(-1/31.53f));
            if(!off.adapt)s.adapt[i]=max(.2f-threshold,s.adapt[i]-.02848f*.004726f);
            float limit=threshold+s.fatigue[i]+s.adapt[i]+s.slow;
            observer.before(i,prev,exc,inhib,s.v[i],limit,s.slow);
            if(s.v[i]>=limit)fired.push_back(i);
        }
        for(int i:fired){
            s.v[i]=0;if(!off.fatigue)s.fatigue[i]+=.2f;
            if(!off.adapt)s.adapt[i]=min(2.f,s.adapt[i]+.02848f);
            s.history[i]|=1;
        }
        s.slow+=(off.slow?0:.01503f)*fired.size()/N*10;
        if(learn)for(int i:fired)for(int p=0;p<N;p++){
            int j=p*N+i;
            if(i==p||!connected[j])continue;
            uint64_t m=s.history[p]>>delay[j];
            float x=m?trace[__builtin_ctzll(m)]:0;
            s.w[j]+=.09667f*(x-s.w[j]);
        }
        for(int i:fired){
            float *w=&s.w[i*N];
            for(int q=0;q<N;q++)s.buf[((s.tick+delay[i*N+q])%ring)*N+q]+=w[q]*.5f;
            for(int k=0;k<I;k++)s.ib[(s.tick+1)%ring*I+k]+=inh[i*I+k]*.5f;
            if(learn&&!off.pay)for(int q=0;q<N;q++)w[q]*=1-.02291f;
        }
        s.tick++;s.ema+=.002*(fired.size()-s.ema);
        if(s.ema>.12*N)throw Burst{};
    }
    void step(State& s,unsigned ext,bool learn,vector<int>& fired) const {
        Passive o;step(s,ext,learn,fired,o);
    }
};
}

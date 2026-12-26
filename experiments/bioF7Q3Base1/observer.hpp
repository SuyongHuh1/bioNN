#include "probe.hpp"
struct Summary{
    string bits,second;
    int close=0;
    double gap=0,peak=0,fast=0,ab=0;
};
char mark(int x,int y){return x>y?'1':x<y?'0':x?'t':'s';}
// 동결 시험이므로 발신 시점 가중치와 도착 시점 가중치가 같다.
array<double,3> sources(const Circuit& c,const State& s,int i,int t,int trial,ostream* edges){
    array<double,3> src{};
    for(int p=0;p<N;p++){
        int j=p*N+i,dt=c.delay[j];double w=.5*s.w[j];
        if(w&&((s.history[p]>>dt)&1)){
            src[min(2,p/192)]+=w;
            if(edges)*edges<<trial<<','<<t<<','<<i<<','<<p<<','<<t-dt<<','<<w<<'\n';
        }
    }
    return src;
}
Summary probe(const Circuit& c,const State& learned,const Set& w,int seed,string how,bool detail){
    Summary z;State state=learned;
    if(how=="quiet"||how=="weights"||how=="adapt"){
        state=c.initial;
        if(how!="adapt")state.w=learned.w;
        if(how!="weights")state.adapt=learned.adapt;
    }
    mt19937 test(seed+991);vector<int> f;
    bool chain=w.size()==2;
    ofstream trace,edges;
    int focus=getenv("TRIAL")?atoi(getenv("TRIAL")):-1;
    if(detail&&focus>=0){
        trace.open("trace.csv");edges.open("edges.csv");
        trace<<"trial,tick,channel,cell,prev,exc,fast,voltage,threshold,slow,margin,A,B,other,spikes\n";
        edges<<"trial,arrival,target,source,sent,signal\n";
    }
    for(int rep=0;rep<5;rep++)for(int j=0;j<int(w.size());j++){
        int id=rep*w.size()+j;
        State s=state;s.rng.seed(test());
        for(int t=0;t<50;t++)c.step(s,0,false,f);
        int counts[4][10]={};Point best;double both=0;
        for(int t=0;t<(chain?41:36);t++){
            Probe o;o.action=how=="half"?1:how=="gain"?2:0;
            c.step(s,w[j].signal(t,false),false,f,o);
            int spikes[10]={};
            for(int i:f)if(i<480){
                spikes[i/width]++;
                if(chain&&t>=5)counts[(t-5)/9][i/width]++;
                if(!chain&&t>=12&&t<=21)counts[0][i/width]++;
            }
            if(detail)for(int y=0;y<2;y++){
                auto &p=o.peak[y];
                bool emit=focus==id;
                bool update=t>=12&&t<=21&&p.margin()>best.margin();
                if(!emit&&!update)continue;
                auto a=sources(c,s,p.cell,t,id,emit?&edges:nullptr);
                assert(abs(a[0]+a[1]+a[2]-p.exc)<1e-4*(1+p.exc));
                if(update){best=p;both=min(a[0],a[1]);}
                if(emit)trace<<id<<','<<t<<','<<y+8<<','<<p.cell<<','<<p.prev<<','<<p.exc<<','<<p.fast<<','<<p.v<<','<<p.th<<','<<p.slow<<','<<p.margin()<<','<<a[0]<<','<<a[1]<<','<<a[2]<<','<<spikes[y+8]<<'\n';
            }
        }
        if(chain){
            string path;
            for(int k=0;k<4;k++){
                int goal=w[j].channels[k+1],rival=0;
                for(int i=0;i<10;i++)if(i!=goal)rival=max(rival,counts[k][i]);
                path+=mark(counts[k][goal],rival);
            }
            z.bits+=path[0];z.second+=path;
        }else{
            int y=w[j].channels[2];char code=mark(counts[0][y],counts[0][17-y]);z.bits+=code;
            if(detail&&code=='s'){
                z.close+=best.margin()>-.1*threshold;
                z.gap-=best.margin();z.peak+=best.exc;z.fast+=best.fast;z.ab+=both;
            }
        }
    }
    return z;
}

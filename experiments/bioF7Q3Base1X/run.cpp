#include "../bioF7Q3Base1/probe.hpp"
using namespace base1;
struct Stats{
    double first=0,second=0,a=0,b=0,overlap=0,margin=0,th=0,fast=0,other=0;
    string bits;
};
Stats test(const Circuit& c,const State& n,const Set& w,int seed){
    Stats z;mt19937 gen(seed+991);
    vector<int> fired;
    for(int rep=0;rep<5;rep++)for(const auto& e:w){
        State u=n;u.rng.seed(gen());
        for(int t=0;t<50;t++)c.step(u,0,false,fired);
        Point peak;int counts[2]={};
        for(int t=0;t<22;t++){
            Probe p;c.step(u,e.signal(t,false),false,fired,p);
            for(int i:fired){
                int g=i/48;
                if(t<3&&g==e.channels[0])z.first++;
                if(t>=7&&t<10&&g==e.channels[1])z.second++;
                if(t>=12&&g>=8&&g<10)counts[g-8]++;
            }
            if(t<12)continue;
            for(auto& h:p.peak)if(h.margin()>peak.margin())peak=h;
            double src[3][96]={};
            for(int j=0;j<N;j++){
                int dt=c.delay[j*N];
                if(!((u.history[j]>>dt)&1))continue;
                auto w0=&u.w[j*N+384];
                auto &v=src[min(2,j/192)];
                for(int k=0;k<96;k++)v[k]+=w0[k]*.5;
            }
            for(auto& h:p.peak){
                int k=h.cell-384;
                assert(abs(h.exc-src[0][k]-src[1][k]-src[2][k])<1e-4*(1+h.exc));
            }
            for(int k=0;k<96;k++){
                z.a+=src[0][k];z.b+=src[1][k];
                z.overlap+=min(src[0][k],src[1][k]);z.other+=src[2][k];
            }
        }
        z.margin+=peak.margin();z.th+=peak.th;z.fast+=peak.fast;
        int y=e.channels.back()-8,x=counts[y],r=counts[1-y];
        z.bits+=x>r?'1':x<r?'0':x?'t':'s';
    }
    return z;
}
int main(int argc,char**argv){
    int seed=stoi(argv[1]);string table=argv[2];
    auto f=pairs(table,false),b=pairs(table,true),both=f;
    both.insert(both.end(),b.begin(),b.end());
    Circuit c(seed);State src[]={c.initial,c.initial};
    train(c,src[0],seed,f);train(c,src[1],seed,both);
    auto run=[&](string name,const State& u){
        double sum=0;
        for(int j=0;j<384;j++)for(int i=384;i<480;i++)sum+=u.w[j*N+i];
        for(int r=0;r<2;r++){
            cout<<seed<<','<<table<<','<<name<<','<<r<<','<<sum<<',';
            try{
                auto z=test(c,u,r?b:f,seed);
                cout<<z.bits<<','<<z.first/80<<','<<z.second/80<<','<<z.a/7680<<','<<z.b/7680<<','<<z.overlap/7680<<','<<z.other/7680<<','<<z.margin/80<<','<<z.th/80<<','<<z.fast/80<<",0\n";
            }catch(Burst&){cout<<",,,,,,,,,,1\n";}
        }
    };
    for(int mask=0;mask<16;mask++){
        State u=c.initial;u.w=src[mask>>3].w;
        for(int i=0;i<N;i++)u.adapt[i]=src[!!(mask&(i<384?4:i<480?2:1))].adapt[i];
        run(bitset<4>(mask).to_string(),u);
    }
    for(int m=0;m<2;m++)for(string k:{"direct","rest","ii","into","out"}){
        State u=c.initial;u.w=src[m].w;u.adapt=src[m].adapt;
        for(int j=0;j<N;j++)for(int i=0;i<N;i++){
            bool y=i>=384&&i<480,d=j<384&&y;
            if(k=="direct"?d:k=="rest"?!d:k=="ii"?j<384&&i<384:k=="into"?y:j>=384&&j<480)
                u.w[j*N+i]=src[1-m].w[j*N+i];
        }
        run((m?"O":"F")+k,u);
    }
}
